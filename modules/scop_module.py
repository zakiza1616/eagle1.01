"""
Eagle Lab - SCOP Display Module
================================
PPI radar display with phosphor persistence effect.
"""

import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QFrame
)

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.patches import Wedge

from ui.styling import DARK_STYLE, configure_matplotlib_style
from simulation_core import get_simulation
import config as cfg


class SCOPPopup(QDialog):
    """SCOP Display - PPI with phosphor persistence."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Eagle Lab - SCOP Display (PPI)")
        self.setMinimumSize(900, 950)
        self.setStyleSheet(DARK_STYLE)
        
        self.sim = get_simulation()
        
        main_layout = QVBoxLayout(self)
        
        # Info Panel
        info_frame = QFrame()
        info_frame.setObjectName("top_bar")
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(20, 10, 20, 10)
        
        # Track Info
        track_group = QGroupBox("Tracked Target")
        track_layout = QVBoxLayout(track_group)
        
        self.range_label = QLabel()
        self.azimuth_label = QLabel()
        self.velocity_label = QLabel()
        self.rcs_label = QLabel()
        
        for lbl in [self.range_label, self.azimuth_label, self.velocity_label, self.rcs_label]:
            lbl.setStyleSheet("color: #00ff88; font-size: 12px;")
            track_layout.addWidget(lbl)
        
        # Display Info
        display_group = QGroupBox("Display Settings")
        display_layout = QVBoxLayout(display_group)
        
        self.scan_label = QLabel(f"Scan Rate: {cfg.ANTENNA_RPM} RPM")
        self.phosphor_label = QLabel(f"Persistence: {cfg.PHOSPHOR_TOTAL_TIME:.0f}s")
        self.range_scale_label = QLabel()
        
        for lbl in [self.scan_label, self.phosphor_label, self.range_scale_label]:
            lbl.setStyleSheet("color: #00ff88;")
            display_layout.addWidget(lbl)
        
        info_layout.addWidget(track_group)
        info_layout.addWidget(display_group)
        info_layout.addStretch()
        
        main_layout.addWidget(info_frame)
        
        # PPI Display (polar plot)
        self.figure = Figure(figsize=(10, 10), dpi=100)
        self.figure.patch.set_facecolor('#000000')  # Black background for CRT effect
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, stretch=1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update PPI display with phosphor effect."""
        self.figure.clear()
        self._update_labels()
        
        # Create polar subplot
        ax = self.figure.add_subplot(111, projection='polar')
        self.figure.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
        
        r_max = min(cfg.MAX_DISPLAY_RANGE, self.sim.radar.r_max)
        
        # Configure polar plot for PPI (CRT style)
        ax.set_facecolor('#000a00')  # Very dark green-black
        ax.set_theta_zero_location('N')  # 0° at top
        ax.set_theta_direction(-1)  # Clockwise
        ax.set_rlim(0, r_max)
        
        # Range rings (green phosphor color)
        ring_color = '#004400'
        ring_values = [100, 200, 300, 400]
        for r in ring_values:
            if r <= r_max:
                circle_theta = np.linspace(0, 2*np.pi, 360)
                ax.plot(circle_theta, np.ones_like(circle_theta) * r,
                       color=ring_color, linewidth=1, alpha=0.6)
        
        # Azimuth lines
        for az in range(0, 360, 30):
            theta = np.radians(az)
            ax.plot([theta, theta], [0, r_max], color=ring_color, 
                   linewidth=0.8, alpha=0.5)
        
        # Range labels
        for r in ring_values:
            if r <= r_max:
                ax.text(np.radians(45), r, f'{r}km', color='#00aa00',
                       fontsize=9, ha='left')
        
        # === SCAN LINE ===
        # Current antenna position
        scan_theta = np.radians(self.sim.antenna.azimuth)
        ax.plot([scan_theta, scan_theta], [0, r_max], 
               color='#00ff00', linewidth=3, alpha=0.9)
        
        # Scan sweep trail (fading effect behind scan line)
        n_trail = 40
        sweep_angle = 360 / (cfg.ANTENNA_ROTATION_PERIOD / cfg.SIM_DT)  # degrees per update
        
        for i in range(n_trail):
            trail_az = self.sim.antenna.azimuth - i * 1.5
            trail_theta = np.radians(trail_az)
            alpha = 0.4 * (1 - i / n_trail) ** 2
            ax.plot([trail_theta, trail_theta], [0, r_max],
                   color='#00ff00', linewidth=2, alpha=alpha)
        
        # === BLIPS WITH PHOSPHOR PERSISTENCE ===
        active_blips = self.sim.get_active_blips()
        
        for blip, brightness in active_blips:
            blip_theta = np.radians(blip.azimuth)
            blip_r = blip.range_km
            
            if blip_r <= r_max:
                # Phosphor color: bright green fading to dim
                green_intensity = int(255 * brightness)
                blip_color = f'#{0:02x}{green_intensity:02x}{0:02x}'
                
                # Blip size based on RCS and brightness
                blip_size = 50 + 50 * (blip.rcs / 5) * brightness
                
                ax.scatter(blip_theta, blip_r, c=blip_color, s=blip_size,
                          marker='o', alpha=brightness, zorder=10)
                
                # Add slight glow effect for fresh blips
                if brightness > 0.8:
                    ax.scatter(blip_theta, blip_r, c='#88ff88', s=blip_size * 2,
                              marker='o', alpha=0.3, zorder=9)
        
        # === CURRENT TARGET (if visible) ===
        target_range = self.sim.target.range_km
        target_theta = np.radians(self.sim.target.azimuth_deg)
        
        # Draw target track history (phosphor trail)
        if len(self.sim.target_history) > 1:
            trail = list(self.sim.target_history)
            n_points = min(len(trail), 200)
            
            for i in range(max(0, len(trail) - n_points), len(trail)):
                tx, ty = trail[i]
                tr = np.sqrt(tx**2 + ty**2)
                ttheta = np.arctan2(tx, ty)
                
                if tr <= r_max:
                    age_factor = (i - (len(trail) - n_points)) / n_points
                    alpha = 0.1 + 0.3 * age_factor
                    ax.scatter(ttheta, tr, c='#00aa00', s=3, alpha=alpha, zorder=5)
        
        # Style the polar axis
        ax.set_rticks([])  # Hide radial ticks
        ax.set_thetagrids(range(0, 360, 30), color='#00aa00', fontsize=10)
        
        # Make the outer spine green
        ax.spines['polar'].set_color('#00aa00')
        ax.spines['polar'].set_linewidth(2)
        
        # Tick colors
        ax.tick_params(colors='#00aa00')
        
        self.canvas.draw()
    
    def _update_labels(self):
        s = self.sim
        
        self.range_label.setText(f"Range: {s.target.range_km:.1f} km")
        self.azimuth_label.setText(f"Azimuth: {s.target.azimuth_deg:.1f}°")
        self.velocity_label.setText(f"Velocity: {s.target.velocity_ms:.0f} m/s")
        self.rcs_label.setText(f"RCS: {s.target.rcs:.2f} m²")
        self.range_scale_label.setText(f"Max Range: {self.sim.radar.r_max:.0f} km")

