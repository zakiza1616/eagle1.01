"""
Eagle Lab - Simulation Core (Physics Engine)
=============================================
Handles target movement, antenna rotation, and state management.
All physics calculations use real-time or accelerated time.
"""

import time
import numpy as np
from dataclasses import dataclass, field
from collections import deque
from typing import Tuple, List, Optional
from PyQt6.QtCore import QObject, pyqtSignal

import config as cfg


@dataclass
class BlipRecord:
    """Record of a radar blip for phosphor persistence."""
    x: float  # km
    y: float  # km
    azimuth: float  # degrees
    range_km: float  # km
    timestamp: float  # simulation time when detected
    rcs: float  # m²


@dataclass
class TargetState:
    """Current state of the target aircraft."""
    x: float = cfg.FIGURE8_CENTER_X  # km (East-West)
    y: float = cfg.FIGURE8_CENTER_Y  # km (North-South)
    vx: float = 0.0  # km/s
    vy: float = 0.0  # km/s
    rcs: float = 5.0  # m² (Radar Cross Section)
    phase: float = 0.0  # Phase in figure-8 pattern (radians)
    
    @property
    def range_km(self) -> float:
        """Distance from radar to target in km."""
        return np.sqrt(self.x**2 + self.y**2)
    
    @property
    def azimuth_deg(self) -> float:
        """Azimuth angle from radar to target in degrees (0=North, clockwise)."""
        return np.degrees(np.arctan2(self.x, self.y)) % 360
    
    @property
    def velocity_ms(self) -> float:
        """Total velocity in m/s."""
        return np.sqrt(self.vx**2 + self.vy**2) * 1000


@dataclass
class AntennaState:
    """Current state of the radar antenna."""
    azimuth: float = 0.0  # Current pointing direction (degrees, 0=North)
    
    @property
    def azimuth_rad(self) -> float:
        return np.radians(self.azimuth)


@dataclass
class RadarState:
    """Complete radar system state."""
    # Timing
    sim_time: float = 0.0
    real_start_time: float = field(default_factory=time.time)
    
    # Clock & Sync settings
    prf: float = cfg.DEFAULT_PRF
    mode: str = "Fixed"  # "Fixed" or "Interleaved"
    
    # WFG settings
    waveform: str = "Chirp-Up"  # "Chirp-Up", "Chirp-Down", "Rectangular"
    
    # Rx settings
    noise_figure: float = cfg.DEFAULT_NOISE_FIGURE
    
    # DSP settings
    mti_enabled: bool = False
    cfar_threshold: float = cfg.DEFAULT_CFAR_THRESHOLD
    
    # Tracker settings
    gate_radius: float = cfg.DEFAULT_GATE_RADIUS
    
    # Kalman filter state
    kalman_x: float = cfg.FIGURE8_CENTER_X
    kalman_y: float = cfg.FIGURE8_CENTER_Y
    kalman_vx: float = 0.0
    kalman_vy: float = 0.0
    
    @property
    def pri(self) -> float:
        """Pulse Repetition Interval in seconds."""
        return 1.0 / self.prf
    
    @property
    def r_max(self) -> float:
        """Maximum unambiguous range in km."""
        return (cfg.C / (2 * self.prf)) / 1000.0


class SimulationCore(QObject):
    """
    Central physics engine for the radar simulation.
    Manages time, target movement, antenna rotation, and detection logic.
    """
    
    # Signals for UI updates
    state_updated = pyqtSignal()
    target_detected = pyqtSignal(float, float, float)  # azimuth, range, rcs
    
    def __init__(self):
        super().__init__()
        
        # State containers
        self.target = TargetState()
        self.antenna = AntennaState()
        self.radar = RadarState()
        
        # History buffers
        self.target_history: deque = deque(maxlen=2000)
        self.rcs_history: deque = deque(maxlen=500)
        self.blip_history: List[BlipRecord] = []
        self.snr_history: deque = deque(maxlen=400)  # Keep recent SNR estimates
        
        # Detection state
        self._last_detection_time = -10.0
        self._target_was_in_beam = False
        
        # Metrics
        self.estimated_snr = 0.0
        self.recent_blip_count = 0
        
        # Time tracking
        self._last_update_time = time.time()
    
    def update(self, dt: Optional[float] = None) -> None:
        """
        Advance the simulation by dt seconds.
        If dt is None, calculate from real elapsed time.
        """
        current_time = time.time()
        
        if dt is None:
            dt = (current_time - self._last_update_time) * cfg.TIME_ACCELERATION
        
        self._last_update_time = current_time
        self.radar.sim_time += dt
        
        # Update antenna rotation (6 RPM = 36°/s)
        self._update_antenna(dt)
        
        # Update target position (Figure-8 pattern at realistic speed)
        self._update_target(dt)
        
        # Update RCS fluctuation (Swerling I model)
        self._update_rcs()
        
        # Estimate SNR (simple range/RCS-based model) and store history
        snr_db = self._estimate_snr_db()
        self.snr_history.append((self.radar.sim_time, snr_db))

        # Check for target detection
        self._check_detection()
        
        # Update Kalman filter prediction
        self._update_kalman(dt)
        
        # Record history
        self.target_history.append((self.target.x, self.target.y))
        self.rcs_history.append(self.radar.sim_time)
        
        # Clean old blips
        self._cleanup_blips()
        
        # Update metrics
        self._update_metrics()
        
        # Emit update signal
        self.state_updated.emit()
    
    def _update_antenna(self, dt: float) -> None:
        """Rotate antenna at 6 RPM."""
        self.antenna.azimuth += cfg.ANTENNA_SCAN_RATE * dt
        self.antenna.azimuth %= 360.0
    
    def _update_target(self, dt: float) -> None:
        """
        Move target along Figure-8 pattern at realistic speed.
        The figure-8 is parameterized to maintain ~300 m/s ground speed.
        """
        # Advance phase based on period
        # phase goes from 0 to 2*pi over FIGURE8_PERIOD seconds
        omega = 2 * np.pi / cfg.FIGURE8_PERIOD
        self.target.phase += omega * dt
        
        # Store old position for velocity calculation
        old_x, old_y = self.target.x, self.target.y
        
        # Figure-8 (Lissajous curve): x = A*sin(t), y = B*sin(2t)
        self.target.x = cfg.FIGURE8_CENTER_X + cfg.FIGURE8_SCALE_X * np.sin(self.target.phase)
        self.target.y = cfg.FIGURE8_CENTER_Y + cfg.FIGURE8_SCALE_Y * np.sin(2 * self.target.phase)
        
        # Calculate velocity (km/s)
        if dt > 0:
            self.target.vx = (self.target.x - old_x) / dt
            self.target.vy = (self.target.y - old_y) / dt
    
    def _update_rcs(self) -> None:
        """Simulate RCS fluctuation using Swerling I model."""
        # Swerling I: RCS is constant during a scan, changes scan-to-scan
        # For smooth visualization, we add small fluctuations
        base_rcs = 5.0  # m² average
        
        # Slow random walk with mean reversion
        rcs_noise = np.random.randn() * 0.1
        self.target.rcs += rcs_noise
        self.target.rcs = 0.95 * self.target.rcs + 0.05 * base_rcs  # Mean reversion
        self.target.rcs = np.clip(self.target.rcs, 1.0, 15.0)

    def _estimate_snr_db(self) -> float:
        """Rudimentary SNR estimate based on range, RCS, and noise figure."""
        r = max(self.target.range_km, 1.0)
        # Simple model: SNR ∝ RCS / R^4, converted to dB with scaling
        snr_linear = (self.target.rcs / (r**4 + 1e-6)) * 1e6
        snr_db = 10 * np.log10(snr_linear + 1e-12) - self.radar.noise_figure
        return float(snr_db)
    
    def _check_detection(self) -> None:
        """Check if target is within beam and create detection."""
        target_az = self.target.azimuth_deg
        antenna_az = self.antenna.azimuth
        
        # Calculate angular difference
        az_diff = abs(target_az - antenna_az)
        if az_diff > 180:
            az_diff = 360 - az_diff
        
        # Is target within beam?
        in_beam = az_diff < cfg.BEAM_WIDTH / 2
        
        # Detect on beam entry (rising edge detection)
        if in_beam and not self._target_was_in_beam:
            # Check if target is within max range
            if self.target.range_km < self.radar.r_max:
                # Create blip record
                blip = BlipRecord(
                    x=self.target.x,
                    y=self.target.y,
                    azimuth=target_az,
                    range_km=self.target.range_km,
                    timestamp=self.radar.sim_time,
                    rcs=self.target.rcs
                )
                self.blip_history.append(blip)
                self._last_detection_time = self.radar.sim_time
                
                # Emit detection signal
                self.target_detected.emit(target_az, self.target.range_km, self.target.rcs)
        
        self._target_was_in_beam = in_beam
    
    def _update_kalman(self, dt: float) -> None:
        """Simple Kalman-like prediction update."""
        # Alpha-beta filter (simplified Kalman)
        alpha = 0.3  # Position gain
        beta = 0.1   # Velocity gain
        
        # Prediction
        pred_x = self.radar.kalman_x + self.radar.kalman_vx * dt
        pred_y = self.radar.kalman_y + self.radar.kalman_vy * dt
        
        # Update with measurement (if recent detection)
        if self.radar.sim_time - self._last_detection_time < 1.0:
            # Innovation (measurement - prediction)
            innov_x = self.target.x - pred_x
            innov_y = self.target.y - pred_y
            
            # Correction
            self.radar.kalman_x = pred_x + alpha * innov_x
            self.radar.kalman_y = pred_y + alpha * innov_y
            self.radar.kalman_vx += beta * innov_x / max(dt, 0.01)
            self.radar.kalman_vy += beta * innov_y / max(dt, 0.01)
        else:
            # Coast (prediction only)
            self.radar.kalman_x = pred_x
            self.radar.kalman_y = pred_y
    
    def _cleanup_blips(self) -> None:
        """Remove blips older than phosphor persistence time."""
        cutoff = self.radar.sim_time - cfg.PHOSPHOR_TOTAL_TIME
        self.blip_history = [b for b in self.blip_history if b.timestamp > cutoff]
    
    def _update_metrics(self) -> None:
        """Update real-time metrics (SNR, blip count)."""
        # Estimate SNR based on target parameters
        if self.target.range_km > 0 and self.target.range_km < self.radar.r_max:
            # Simplified radar equation for SNR estimation
            # SNR ∝ (Power × RCS) / (Range^4 × Noise)
            range_factor = (100 / (self.target.range_km + 1)) ** 4
            rcs_factor = self.target.rcs / 5.0  # Normalized to 5 m²
            noise_factor = 10 ** (-self.radar.noise_figure / 10)
            
            snr_linear = range_factor * rcs_factor / noise_factor
            self.estimated_snr = 10 * np.log10(max(snr_linear, 1e-10))
            
            # Cap to realistic values
            self.estimated_snr = np.clip(self.estimated_snr, -20, 40)
        else:
            self.estimated_snr = -20.0
        
        # Count recent blips (last 10 seconds)
        cutoff_recent = self.radar.sim_time - 10.0
        self.recent_blip_count = len([b for b in self.blip_history if b.timestamp > cutoff_recent])

    def recent_blip_count(self, window: float = 10.0) -> int:
        """Number of blips detected in the last `window` seconds."""
        return sum(1 for b in self.blip_history if self.radar.sim_time - b.timestamp <= window)
    
    def is_target_illuminated(self) -> bool:
        """Check if target is currently in the beam."""
        target_az = self.target.azimuth_deg
        antenna_az = self.antenna.azimuth
        
        az_diff = abs(target_az - antenna_az)
        if az_diff > 180:
            az_diff = 360 - az_diff
        
        return az_diff < cfg.BEAM_WIDTH / 2
    
    def get_blip_brightness(self, blip: BlipRecord) -> float:
        """
        Calculate blip brightness based on phosphor persistence.
        Returns value from 0.0 (invisible) to 1.0 (full brightness).
        """
        age = self.radar.sim_time - blip.timestamp
        
        if age < cfg.PHOSPHOR_BRIGHT_TIME:
            return 1.0
        elif age < cfg.PHOSPHOR_TOTAL_TIME:
            # Linear fade
            fade_progress = (age - cfg.PHOSPHOR_BRIGHT_TIME) / cfg.PHOSPHOR_FADE_TIME
            return 1.0 - fade_progress
        else:
            return 0.0
    
    def get_active_blips(self) -> List[Tuple[BlipRecord, float]]:
        """Get all visible blips with their brightness values."""
        return [(blip, self.get_blip_brightness(blip)) 
                for blip in self.blip_history 
                if self.get_blip_brightness(blip) > 0.01]


# Global simulation instance (singleton pattern)
_simulation_instance: Optional[SimulationCore] = None


def get_simulation() -> SimulationCore:
    """Get or create the global simulation instance."""
    global _simulation_instance
    if _simulation_instance is None:
        _simulation_instance = SimulationCore()
    return _simulation_instance

