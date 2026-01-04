#!/usr/bin/env python3
"""
Eagle Lab - Interactive Educational Radar Simulator
====================================================
A comprehensive radar simulation tool with block-diagram GUI.
Clicking blocks opens detailed "Analyzer Popups" showing the full radar chain.

Author: Eagle Lab Development Team
Version: 1.0
"""

import sys
import numpy as np
from typing import Optional, List, Tuple
from dataclasses import dataclass, field
from collections import deque

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QDialog, QSlider, QComboBox, QCheckBox,
    QGroupBox, QGridLayout, QFrame, QSplitter, QSpinBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QPalette, QColor, QIcon

import matplotlib
matplotlib.use('QtAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.patches import Wedge, Circle, FancyArrow, RegularPolygon
from matplotlib.collections import LineCollection
import matplotlib.colors as mcolors
from scipy import signal
from scipy.ndimage import uniform_filter1d

# =============================================================================
# GLOBAL CONSTANTS & PHYSICS
# =============================================================================
C = 3e8  # Speed of light (m/s)
FC = 9.4e9  # Carrier frequency (X-band, 9.4 GHz)
TX_POWER = 32000  # Peak power in Watts (32 kW)

# Default pulse parameters
TAU_LONG = 245e-6   # Long pulse width (245 µs)
TAU_SHORT = 15e-6   # Short pulse width (15 µs)
BANDWIDTH = 2e6     # Chirp bandwidth (2 MHz)

# =============================================================================
# RADAR STATE - Shared across all modules
# =============================================================================
@dataclass
class RadarState:
    """Central state container for the radar simulation."""
    # Time
    sim_time: float = 0.0
    dt: float = 0.05  # 50ms update interval
    
    # Clock & Sync
    prf: float = 500.0  # Pulse Repetition Frequency (Hz)
    mode: str = "Fixed"  # "Fixed" or "Interleaved"
    
    # WFG
    waveform: str = "Chirp-Up"  # "Chirp-Up", "Chirp-Down", "Rectangular"
    
    # Antenna
    antenna_azimuth: float = 0.0  # Current beam azimuth (degrees)
    scan_rate: float = 15.0  # Degrees per second
    beam_width: float = 3.5  # Degrees
    
    # Target (Figure-8 pattern)
    target_x: float = 150.0  # km
    target_y: float = 0.0   # km
    target_rcs: float = 5.0  # m²
    target_velocity: float = 250.0  # m/s
    target_phase: float = 0.0  # For figure-8 motion
    
    # Rx
    noise_figure: float = 3.0  # dB
    
    # DSP
    mti_enabled: bool = False
    cfar_threshold: float = 12.0  # dB
    
    # Tracker
    track_initialized: bool = False
    kalman_x: float = 0.0
    kalman_y: float = 0.0
    kalman_vx: float = 0.0
    kalman_vy: float = 0.0
    gate_radius: float = 5.0  # km
    
    # History for trails
    target_history: deque = field(default_factory=lambda: deque(maxlen=500))
    rcs_history: deque = field(default_factory=lambda: deque(maxlen=200))
    
    @property
    def pri(self) -> float:
        """Pulse Repetition Interval in seconds."""
        return 1.0 / self.prf
    
    @property
    def r_max(self) -> float:
        """Maximum unambiguous range in km."""
        return (C / (2 * self.prf)) / 1000.0
    
    @property
    def target_range(self) -> float:
        """Current target range in km."""
        return np.sqrt(self.target_x**2 + self.target_y**2)
    
    @property
    def target_azimuth(self) -> float:
        """Current target azimuth in degrees."""
        return np.degrees(np.arctan2(self.target_x, self.target_y))
    
    @property
    def is_target_illuminated(self) -> bool:
        """Check if target is within beam."""
        az_diff = abs(self.target_azimuth - self.antenna_azimuth)
        if az_diff > 180:
            az_diff = 360 - az_diff
        return az_diff < self.beam_width / 2


# Global radar state instance
radar_state = RadarState()

# =============================================================================
# STYLE CONFIGURATION
# =============================================================================
DARK_STYLE = """
QMainWindow, QDialog, QWidget {
    background-color: #1a1a2e;
    color: #00ff88;
    font-family: 'Consolas', 'Monaco', monospace;
}
QPushButton {
    background-color: #16213e;
    color: #00ff88;
    border: 2px solid #0f3460;
    border-radius: 8px;
    padding: 15px 25px;
    font-size: 14px;
    font-weight: bold;
    min-width: 100px;
}
QPushButton:hover {
    background-color: #0f3460;
    border-color: #00ff88;
}
QPushButton:pressed {
    background-color: #00ff88;
    color: #1a1a2e;
}
QLabel {
    color: #e94560;
    font-size: 12px;
}
QSlider::groove:horizontal {
    border: 1px solid #0f3460;
    height: 8px;
    background: #16213e;
    border-radius: 4px;
}
QSlider::handle:horizontal {
    background: #00ff88;
    border: 1px solid #00ff88;
    width: 18px;
    margin: -5px 0;
    border-radius: 9px;
}
QComboBox {
    background-color: #16213e;
    color: #00ff88;
    border: 2px solid #0f3460;
    border-radius: 5px;
    padding: 5px;
    min-width: 120px;
}
QComboBox::drop-down {
    border: none;
}
QComboBox QAbstractItemView {
    background-color: #16213e;
    color: #00ff88;
    selection-background-color: #0f3460;
}
QCheckBox {
    color: #00ff88;
    spacing: 10px;
}
QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #0f3460;
    border-radius: 4px;
    background: #16213e;
}
QCheckBox::indicator:checked {
    background: #00ff88;
    border-color: #00ff88;
}
QGroupBox {
    color: #e94560;
    border: 2px solid #0f3460;
    border-radius: 8px;
    margin-top: 15px;
    padding-top: 10px;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 15px;
    padding: 0 5px;
}
"""

def configure_matplotlib_style():
    """Configure matplotlib for MATLAB-style professional plots."""
    plt.rcParams.update({
        'figure.facecolor': '#1a1a2e',
        'axes.facecolor': '#16213e',
        'axes.edgecolor': '#0f3460',
        'axes.labelcolor': '#00ff88',
        'axes.titlecolor': '#e94560',
        'axes.grid': True,
        'grid.color': '#0f3460',
        'grid.linestyle': '--',
        'grid.alpha': 0.7,
        'xtick.color': '#00ff88',
        'ytick.color': '#00ff88',
        'text.color': '#00ff88',
        'legend.facecolor': '#16213e',
        'legend.edgecolor': '#0f3460',
        'legend.labelcolor': '#00ff88',
        'font.family': 'sans-serif',
        'font.size': 10,
        'axes.titlesize': 12,
        'axes.labelsize': 10,
        'lines.linewidth': 1.5,
    })

configure_matplotlib_style()


# =============================================================================
# BASE POPUP CLASS
# =============================================================================
class BasePopup(QDialog):
    """Base class for all analyzer popup windows."""
    
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Eagle Lab - {title}")
        self.setMinimumSize(900, 700)
        self.setStyleSheet(DARK_STYLE)
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Create figure and canvas
        self.figure = Figure(figsize=(10, 8), dpi=100)
        self.figure.patch.set_facecolor('#1a1a2e')
        self.canvas = FigureCanvas(self.figure)
        
        # Controls frame
        self.controls_frame = QFrame()
        self.controls_layout = QHBoxLayout(self.controls_frame)
        
        self.setup_controls()
        self.setup_plots()
        
        self.main_layout.addWidget(self.controls_frame)
        self.main_layout.addWidget(self.canvas, stretch=1)
    
    def setup_controls(self):
        """Override in subclasses to add specific controls."""
        pass
    
    def setup_plots(self):
        """Override in subclasses to set up specific plots."""
        pass
    
    def update_plots(self):
        """Override in subclasses to update plots with current state."""
        pass


# =============================================================================
# MODULE 1: CLOCK & SYNC
# =============================================================================
class ClockPopup(BasePopup):
    """Clock & Sync Analyzer - The heartbeat of the radar."""
    
    def __init__(self, parent=None):
        super().__init__("Clock & Sync Analyzer", parent)
    
    def setup_controls(self):
        # PRF Slider
        prf_group = QGroupBox("PRF Control")
        prf_layout = QVBoxLayout(prf_group)
        
        self.prf_label = QLabel(f"PRF: {radar_state.prf:.0f} Hz")
        self.prf_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        
        self.prf_slider = QSlider(Qt.Orientation.Horizontal)
        self.prf_slider.setRange(200, 800)
        self.prf_slider.setValue(int(radar_state.prf))
        self.prf_slider.valueChanged.connect(self.on_prf_changed)
        
        prf_layout.addWidget(self.prf_label)
        prf_layout.addWidget(self.prf_slider)
        
        # Mode Switch
        mode_group = QGroupBox("Mode")
        mode_layout = QVBoxLayout(mode_group)
        
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Fixed", "Interleaved"])
        self.mode_combo.setCurrentText(radar_state.mode)
        self.mode_combo.currentTextChanged.connect(self.on_mode_changed)
        mode_layout.addWidget(self.mode_combo)
        
        # Calculations Display
        calc_group = QGroupBox("Calculations")
        calc_layout = QVBoxLayout(calc_group)
        
        self.rmax_label = QLabel()
        self.pri_label = QLabel()
        self.update_calculations()
        
        calc_layout.addWidget(self.rmax_label)
        calc_layout.addWidget(self.pri_label)
        
        self.controls_layout.addWidget(prf_group)
        self.controls_layout.addWidget(mode_group)
        self.controls_layout.addWidget(calc_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        
        # Create 3 subplots sharing X-axis
        self.ax_trigger = self.figure.add_subplot(311)
        self.ax_tx = self.figure.add_subplot(312, sharex=self.ax_trigger)
        self.ax_rx = self.figure.add_subplot(313, sharex=self.ax_trigger)
        
        self.figure.subplots_adjust(hspace=0.3, left=0.1, right=0.95, top=0.92, bottom=0.08)
        
        self.update_plots()
    
    def update_plots(self):
        for ax in [self.ax_trigger, self.ax_tx, self.ax_rx]:
            ax.clear()
        
        pri = radar_state.pri * 1000  # Convert to ms
        n_pulses = 4
        t_max = n_pulses * pri
        t = np.linspace(0, t_max, 10000)
        
        # Row 1: Triggers
        trigger_times = np.arange(0, t_max, pri)
        trigger_signal = np.zeros_like(t)
        for tt in trigger_times:
            idx = np.argmin(np.abs(t - tt))
            if idx < len(trigger_signal) - 5:
                trigger_signal[idx:idx+5] = 1
        
        self.ax_trigger.step(t, trigger_signal, where='post', color='#00ff88', linewidth=2)
        self.ax_trigger.set_ylabel('TRIGGER', fontweight='bold', fontsize=11)
        self.ax_trigger.set_ylim(-0.2, 1.4)
        self.ax_trigger.set_yticks([0, 1])
        self.ax_trigger.set_yticklabels(['OFF', 'ON'])
        self.ax_trigger.set_title('Timing Diagram: Radar Pulse Sequencing', fontweight='bold', fontsize=12, color='#e94560')
        
        # Add PRI annotation
        if len(trigger_times) >= 2:
            self.ax_trigger.annotate('', xy=(trigger_times[1], 1.2), xytext=(trigger_times[0], 1.2),
                                     arrowprops=dict(arrowstyle='<->', color='#ffaa00', lw=2))
            self.ax_trigger.text((trigger_times[0] + trigger_times[1])/2, 1.3, f'PRI = {pri:.2f} ms',
                                 ha='center', color='#ffaa00', fontsize=10, fontweight='bold')
        
        # Row 2: Tx Gate
        tx_signal = np.zeros_like(t)
        tau_long_ms = TAU_LONG * 1000
        tau_short_ms = TAU_SHORT * 1000
        
        for i, tt in enumerate(trigger_times):
            if radar_state.mode == "Interleaved":
                tau = tau_long_ms if i % 2 == 0 else tau_short_ms
            else:
                tau = tau_long_ms
            
            mask = (t >= tt) & (t < tt + tau)
            tx_signal[mask] = 1
            
            # Annotate pulse width
            if i < 2:
                label = f'τ_{"long" if i % 2 == 0 or radar_state.mode == "Fixed" else "short"}'
                self.ax_tx.text(tt + tau/2, 1.15, label, ha='center', color='#00ffff', fontsize=9)
        
        self.ax_tx.step(t, tx_signal, where='post', color='#ff6b6b', linewidth=2)
        self.ax_tx.fill_between(t, 0, tx_signal, alpha=0.3, color='#ff6b6b', step='post')
        self.ax_tx.set_ylabel('Tx GATE', fontweight='bold', fontsize=11)
        self.ax_tx.set_ylim(-0.2, 1.5)
        self.ax_tx.set_yticks([0, 1])
        self.ax_tx.set_yticklabels(['OFF', 'ON'])
        
        # Row 3: Rx Strobe (inverse of Tx)
        rx_signal = 1 - tx_signal
        
        self.ax_rx.step(t, rx_signal, where='post', color='#00ff88', linewidth=2)
        self.ax_rx.fill_between(t, 0, rx_signal, alpha=0.2, color='#00ff88', step='post')
        
        # Shade blind zones (when Tx is ON)
        blind_zones = tx_signal > 0.5
        self.ax_rx.fill_between(t, 0, 1, where=blind_zones, alpha=0.4, color='#ff0000', step='post')
        
        # Add "BLIND ZONE" labels
        for tt in trigger_times[:2]:
            self.ax_rx.text(tt + tau_long_ms/2, 0.5, 'BLIND\nZONE', ha='center', va='center',
                           color='#ff0000', fontsize=8, fontweight='bold')
        
        self.ax_rx.set_ylabel('Rx STROBE', fontweight='bold', fontsize=11)
        self.ax_rx.set_ylim(-0.2, 1.3)
        self.ax_rx.set_yticks([0, 1])
        self.ax_rx.set_yticklabels(['OFF', 'ON'])
        self.ax_rx.set_xlabel('Time (ms)', fontweight='bold', fontsize=11)
        
        # Style all axes
        for ax in [self.ax_trigger, self.ax_tx, self.ax_rx]:
            ax.grid(True, which='both', linestyle='--', alpha=0.5, color='#0f3460')
            ax.set_facecolor('#16213e')
        
        self.canvas.draw()
    
    def on_prf_changed(self, value):
        radar_state.prf = float(value)
        self.prf_label.setText(f"PRF: {value} Hz")
        self.update_calculations()
        self.update_plots()
    
    def on_mode_changed(self, mode):
        radar_state.mode = mode
        self.update_plots()
    
    def update_calculations(self):
        self.rmax_label.setText(f"R_max = c/(2·PRF) = {radar_state.r_max:.1f} km")
        self.pri_label.setText(f"PRI = 1/PRF = {radar_state.pri*1000:.3f} ms")


# =============================================================================
# MODULE 2: WFG ANALYZER
# =============================================================================
class WFGPopup(BasePopup):
    """Waveform Generator Analyzer."""
    
    def __init__(self, parent=None):
        super().__init__("WFG Analyzer - Waveform Generator", parent)
    
    def setup_controls(self):
        wf_group = QGroupBox("Waveform Type")
        wf_layout = QVBoxLayout(wf_group)
        
        self.wf_combo = QComboBox()
        self.wf_combo.addItems(["Chirp-Up", "Chirp-Down", "Rectangular"])
        self.wf_combo.setCurrentText(radar_state.waveform)
        self.wf_combo.currentTextChanged.connect(self.on_waveform_changed)
        wf_layout.addWidget(self.wf_combo)
        
        # Parameters display
        param_group = QGroupBox("Parameters")
        param_layout = QVBoxLayout(param_group)
        
        self.bw_label = QLabel(f"Bandwidth: {BANDWIDTH/1e6:.1f} MHz")
        self.tau_label = QLabel(f"Pulse Width: {TAU_LONG*1e6:.0f} µs")
        self.tbp_label = QLabel(f"Time-Bandwidth Product: {BANDWIDTH * TAU_LONG:.0f}")
        
        param_layout.addWidget(self.bw_label)
        param_layout.addWidget(self.tau_label)
        param_layout.addWidget(self.tbp_label)
        
        self.controls_layout.addWidget(wf_group)
        self.controls_layout.addWidget(param_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        
        self.ax_time = self.figure.add_subplot(211)
        self.ax_spec = self.figure.add_subplot(212)
        
        self.figure.subplots_adjust(hspace=0.35, left=0.1, right=0.95, top=0.92, bottom=0.1)
        
        self.update_plots()
    
    def update_plots(self):
        self.ax_time.clear()
        self.ax_spec.clear()
        
        # Time domain parameters
        tau = TAU_LONG
        fs = 20e6  # Sampling frequency
        t = np.linspace(0, tau, int(tau * fs))
        
        # Generate waveform
        f0 = 1e6  # Center frequency for visualization
        
        if radar_state.waveform == "Chirp-Up":
            k = BANDWIDTH / tau  # Chirp rate
            phase = 2 * np.pi * (f0 * t + 0.5 * k * t**2)
            freq_inst = f0 + k * t
            title_suffix = f"LFM Up-Chirp: B={BANDWIDTH/1e6:.0f}MHz, τ={tau*1e6:.0f}µs"
        elif radar_state.waveform == "Chirp-Down":
            k = -BANDWIDTH / tau
            phase = 2 * np.pi * ((f0 + BANDWIDTH) * t + 0.5 * k * t**2)
            freq_inst = f0 + BANDWIDTH + k * t
            title_suffix = f"LFM Down-Chirp: B={BANDWIDTH/1e6:.0f}MHz, τ={tau*1e6:.0f}µs"
        else:  # Rectangular
            phase = 2 * np.pi * f0 * t
            freq_inst = np.ones_like(t) * f0
            title_suffix = f"Rectangular Pulse: f={f0/1e6:.0f}MHz, τ={tau*1e6:.0f}µs"
        
        # Envelope (rectangular)
        envelope = np.ones_like(t)
        signal_wf = envelope * np.cos(phase)
        
        # Plot time domain (show subset for visibility)
        n_show = min(2000, len(t))
        t_us = t[:n_show] * 1e6
        
        self.ax_time.plot(t_us, signal_wf[:n_show], color='#00ff88', linewidth=1.2, label='Carrier')
        self.ax_time.fill_between(t_us, -envelope[:n_show], envelope[:n_show], 
                                  alpha=0.2, color='#ff6b6b', label='Envelope')
        
        self.ax_time.set_xlabel('Time (µs)', fontweight='bold')
        self.ax_time.set_ylabel('Amplitude (V)', fontweight='bold')
        self.ax_time.set_title(f'Time Domain: {title_suffix}', fontweight='bold', color='#e94560')
        self.ax_time.legend(loc='upper right', fontsize=9)
        self.ax_time.set_xlim(0, t_us[-1])
        self.ax_time.grid(True, linestyle='--', alpha=0.5)
        
        # Spectrogram
        if radar_state.waveform != "Rectangular":
            # Create spectrogram
            nperseg = 256
            f_spec, t_spec, Sxx = signal.spectrogram(signal_wf, fs, nperseg=nperseg, 
                                                      noverlap=nperseg-10)
            
            # Plot spectrogram
            extent = [t_spec[0]*1e6, t_spec[-1]*1e6, f_spec[0]/1e6, f_spec[-1]/1e6]
            im = self.ax_spec.imshow(10*np.log10(Sxx + 1e-10), aspect='auto', 
                                     origin='lower', extent=extent,
                                     cmap='turbo', vmin=-40, vmax=0)
            
            # Add frequency slope line
            t_line = np.linspace(0, tau*1e6, 100)
            if radar_state.waveform == "Chirp-Up":
                f_line = f0/1e6 + (BANDWIDTH/1e6) * (t_line / (tau*1e6))
            else:
                f_line = (f0 + BANDWIDTH)/1e6 - (BANDWIDTH/1e6) * (t_line / (tau*1e6))
            
            self.ax_spec.plot(t_line, f_line, 'w--', linewidth=2, label='Freq. Slope')
            
            # Annotations
            self.ax_spec.text(tau*1e6*0.1, f0/1e6 + BANDWIDTH/1e6*0.1, f'f_start', 
                             color='white', fontsize=10, fontweight='bold')
            self.ax_spec.text(tau*1e6*0.8, f0/1e6 + BANDWIDTH/1e6*0.9, f'f_stop', 
                             color='white', fontsize=10, fontweight='bold')
        else:
            # For rectangular, show frequency spectrum
            freq = np.fft.fftfreq(len(signal_wf), 1/fs)
            spectrum = np.abs(np.fft.fft(signal_wf))
            
            pos_mask = freq >= 0
            self.ax_spec.plot(freq[pos_mask]/1e6, 20*np.log10(spectrum[pos_mask]/np.max(spectrum) + 1e-10),
                             color='#00ff88', linewidth=1.5)
            self.ax_spec.set_ylabel('Magnitude (dB)', fontweight='bold')
        
        self.ax_spec.set_xlabel('Time (µs)', fontweight='bold')
        self.ax_spec.set_ylabel('Frequency (MHz)', fontweight='bold')
        self.ax_spec.set_title('Spectrogram: Instantaneous Frequency vs Time', 
                               fontweight='bold', color='#e94560')
        self.ax_spec.grid(True, linestyle='--', alpha=0.3)
        
        self.canvas.draw()
    
    def on_waveform_changed(self, waveform):
        radar_state.waveform = waveform
        self.update_plots()


# =============================================================================
# MODULE 3: TX MONITOR
# =============================================================================
class TxPopup(BasePopup):
    """Tx Monitor - High Power Signal Oscilloscope."""
    
    def __init__(self, parent=None):
        super().__init__("Tx Monitor - High Power Amplifier (32 kW)", parent)
    
    def setup_controls(self):
        info_group = QGroupBox("Transmitter Status")
        info_layout = QVBoxLayout(info_group)
        
        self.power_label = QLabel(f"Peak Power: {TX_POWER/1000:.0f} kW")
        self.power_label.setStyleSheet("color: #ff6b6b; font-size: 14px; font-weight: bold;")
        
        self.mode_label = QLabel(f"Mode: {radar_state.mode}")
        self.prf_label = QLabel(f"PRF: {radar_state.prf:.0f} Hz")
        
        info_layout.addWidget(self.power_label)
        info_layout.addWidget(self.mode_label)
        info_layout.addWidget(self.prf_label)
        
        self.controls_layout.addWidget(info_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        self.ax = self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.12)
        self.update_plots()
    
    def update_plots(self):
        self.ax.clear()
        
        # Generate multiple pulses based on PRF
        pri = radar_state.pri
        n_pulses = 3
        t_total = n_pulses * pri
        
        # High resolution for carrier visualization
        fs = 100e6  # 100 MHz sampling
        t = np.linspace(0, t_total, int(t_total * fs))
        
        signal_tx = np.zeros_like(t)
        envelope = np.zeros_like(t)
        
        tau_long = TAU_LONG
        tau_short = TAU_SHORT
        
        for i in range(n_pulses):
            t_start = i * pri
            tau = tau_long if (radar_state.mode == "Fixed" or i % 2 == 0) else tau_short
            
            mask = (t >= t_start) & (t < t_start + tau)
            
            # Generate carrier with chirp
            t_local = t[mask] - t_start
            if radar_state.waveform == "Chirp-Up":
                k = BANDWIDTH / tau
                phase = 2 * np.pi * (FC * t_local + 0.5 * k * t_local**2)
            elif radar_state.waveform == "Chirp-Down":
                k = -BANDWIDTH / tau
                phase = 2 * np.pi * ((FC + BANDWIDTH) * t_local + 0.5 * k * t_local**2)
            else:
                phase = 2 * np.pi * FC * t_local
            
            # Scale to peak power (sqrt for voltage)
            amplitude = np.sqrt(TX_POWER)
            signal_tx[mask] = amplitude * np.cos(phase)
            envelope[mask] = amplitude
        
        # Downsample for plotting (keep it manageable)
        downsample = max(1, len(t) // 50000)
        t_plot = t[::downsample] * 1000  # Convert to ms
        signal_plot = signal_tx[::downsample]
        envelope_plot = envelope[::downsample]
        
        # Plot
        self.ax.plot(t_plot, signal_plot, color='#00ff88', linewidth=0.5, alpha=0.8)
        self.ax.plot(t_plot, envelope_plot, color='#ff6b6b', linewidth=2, label='Envelope')
        self.ax.plot(t_plot, -envelope_plot, color='#ff6b6b', linewidth=2)
        
        self.ax.set_xlabel('Time (ms)', fontweight='bold')
        self.ax.set_ylabel('Amplitude (V)', fontweight='bold')
        self.ax.set_title(f'Tx Oscilloscope: High Power RF Signal ({TX_POWER/1000:.0f} kW Peak)',
                         fontweight='bold', color='#e94560', fontsize=12)
        
        # Add pulse labels
        for i in range(n_pulses):
            t_center = (i * pri + (tau_long if i % 2 == 0 else tau_short)/2) * 1000
            pulse_type = "LONG" if (radar_state.mode == "Fixed" or i % 2 == 0) else "SHORT"
            self.ax.text(t_center, np.sqrt(TX_POWER) * 1.1, pulse_type,
                        ha='center', color='#ffaa00', fontsize=10, fontweight='bold')
        
        self.ax.legend(loc='upper right')
        self.ax.grid(True, linestyle='--', alpha=0.5)
        self.ax.set_xlim(0, t_total * 1000)
        
        # Update labels
        self.mode_label.setText(f"Mode: {radar_state.mode}")
        self.prf_label.setText(f"PRF: {radar_state.prf:.0f} Hz")
        
        self.canvas.draw()


# =============================================================================
# MODULE 4: ANTENNA & ENVIRONMENT
# =============================================================================
class EnvPopup(BasePopup):
    """Antenna & Environment - Tactical Map with rotating beam."""
    
    def __init__(self, parent=None):
        super().__init__("Antenna & Environment - Tactical Map", parent)
    
    def setup_controls(self):
        info_group = QGroupBox("Antenna Status")
        info_layout = QVBoxLayout(info_group)
        
        self.az_label = QLabel(f"Azimuth: {radar_state.antenna_azimuth:.1f}°")
        self.scan_label = QLabel(f"Scan Rate: {radar_state.scan_rate:.1f}°/s")
        self.beam_label = QLabel(f"Beam Width: {radar_state.beam_width:.1f}°")
        
        info_layout.addWidget(self.az_label)
        info_layout.addWidget(self.scan_label)
        info_layout.addWidget(self.beam_label)
        
        target_group = QGroupBox("Target Info")
        target_layout = QVBoxLayout(target_group)
        
        self.target_range_label = QLabel()
        self.target_az_label = QLabel()
        self.target_rcs_label = QLabel()
        self.illuminated_label = QLabel()
        
        target_layout.addWidget(self.target_range_label)
        target_layout.addWidget(self.target_az_label)
        target_layout.addWidget(self.target_rcs_label)
        target_layout.addWidget(self.illuminated_label)
        
        self.controls_layout.addWidget(info_group)
        self.controls_layout.addWidget(target_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        
        # Create grid: map on top, RCS plot below
        gs = self.figure.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.3)
        self.ax_map = self.figure.add_subplot(gs[0])
        self.ax_rcs = self.figure.add_subplot(gs[1])
        
        self.figure.subplots_adjust(left=0.1, right=0.95, top=0.95, bottom=0.08)
        
        self.update_plots()
    
    def update_plots(self):
        self.ax_map.clear()
        self.ax_rcs.clear()
        
        # Draw tactical map
        self.ax_map.set_xlim(-300, 300)
        self.ax_map.set_ylim(-50, 350)
        self.ax_map.set_aspect('equal')
        self.ax_map.set_facecolor('#0a0a1a')
        
        # Draw range rings
        for r in [100, 200, 300]:
            circle = Circle((0, 0), r, fill=False, color='#0f3460', linestyle='--', linewidth=1)
            self.ax_map.add_patch(circle)
            self.ax_map.text(r * 0.7, r * 0.7, f'{r}km', color='#0f3460', fontsize=8)
        
        # Draw radar (triangle at origin)
        radar = RegularPolygon((0, 0), numVertices=3, radius=10, 
                               orientation=np.pi/2, facecolor='#00ff88', edgecolor='white')
        self.ax_map.add_patch(radar)
        self.ax_map.text(0, -25, 'RADAR', ha='center', color='#00ff88', fontsize=10, fontweight='bold')
        
        # Draw beam wedge
        az = radar_state.antenna_azimuth
        # Convert to matplotlib angle convention (0 = right, counter-clockwise)
        theta1 = 90 - az - radar_state.beam_width/2
        theta2 = 90 - az + radar_state.beam_width/2
        
        beam = Wedge((0, 0), radar_state.r_max, theta1, theta2, 
                     facecolor='#ffff00', alpha=0.3, edgecolor='#ffff00', linewidth=2)
        self.ax_map.add_patch(beam)
        
        # Draw mountains (static clutter)
        mountain_x = [-200, -180, -160, -140, -150, -170, -190, -200]
        mountain_y = [0, 80, 40, 90, 120, 100, 60, 0]
        self.ax_map.fill(mountain_x, mountain_y, color='#4a4a4a', alpha=0.7)
        self.ax_map.text(-170, 50, 'MOUNTAINS', color='#888888', fontsize=8, ha='center')
        
        # Draw target (Figure-8 pattern)
        target_color = '#ff0000' if radar_state.is_target_illuminated else '#ff6b6b'
        target_size = 150 if radar_state.is_target_illuminated else 80
        
        # Draw target with arrow showing direction
        dx = np.cos(radar_state.target_phase) * 10
        dy = np.sin(2 * radar_state.target_phase) * 5
        
        self.ax_map.scatter(radar_state.target_x, radar_state.target_y, 
                           s=target_size, c=target_color, marker='o', zorder=5)
        self.ax_map.arrow(radar_state.target_x, radar_state.target_y, dx, dy,
                         head_width=5, head_length=3, fc=target_color, ec=target_color, zorder=6)
        
        # Draw target history trail
        if len(radar_state.target_history) > 1:
            trail = np.array(radar_state.target_history)
            self.ax_map.plot(trail[:, 0], trail[:, 1], 'c-', alpha=0.4, linewidth=1)
        
        self.ax_map.set_xlabel('East-West (km)', fontweight='bold')
        self.ax_map.set_ylabel('North-South (km)', fontweight='bold')
        self.ax_map.set_title('Tactical Map: Rotating Beam & Target', fontweight='bold', color='#e94560')
        self.ax_map.grid(True, linestyle='--', alpha=0.3)
        
        # RCS plot
        if len(radar_state.rcs_history) > 0:
            rcs_data = np.array(radar_state.rcs_history)
            t_rcs = np.arange(len(rcs_data)) * radar_state.dt
            self.ax_rcs.plot(t_rcs, rcs_data, color='#00ff88', linewidth=1.5)
            self.ax_rcs.fill_between(t_rcs, 0, rcs_data, alpha=0.3, color='#00ff88')
        
        self.ax_rcs.set_xlabel('Time (s)', fontweight='bold')
        self.ax_rcs.set_ylabel('RCS (m²)', fontweight='bold')
        self.ax_rcs.set_title('Target RCS Fluctuation (Swerling Model)', fontweight='bold', color='#e94560')
        self.ax_rcs.grid(True, linestyle='--', alpha=0.5)
        self.ax_rcs.set_ylim(0, 15)
        
        # Update labels
        self.az_label.setText(f"Azimuth: {radar_state.antenna_azimuth:.1f}°")
        self.target_range_label.setText(f"Range: {radar_state.target_range:.1f} km")
        self.target_az_label.setText(f"Azimuth: {radar_state.target_azimuth:.1f}°")
        self.target_rcs_label.setText(f"RCS: {radar_state.target_rcs:.2f} m²")
        
        if radar_state.is_target_illuminated:
            self.illuminated_label.setText("Status: ILLUMINATED")
            self.illuminated_label.setStyleSheet("color: #ff0000; font-weight: bold;")
        else:
            self.illuminated_label.setText("Status: Not Visible")
            self.illuminated_label.setStyleSheet("color: #888888;")
        
        self.canvas.draw()


# =============================================================================
# MODULE 5: RX CHAIN
# =============================================================================
class RxPopup(BasePopup):
    """Rx Chain - Echo Signal with Thermal Noise."""
    
    def __init__(self, parent=None):
        super().__init__("Rx Chain - Echo Signal in Thermal Noise", parent)
    
    def setup_controls(self):
        noise_group = QGroupBox("Noise Control")
        noise_layout = QVBoxLayout(noise_group)
        
        self.nf_label = QLabel(f"Noise Figure: {radar_state.noise_figure:.1f} dB")
        self.nf_slider = QSlider(Qt.Orientation.Horizontal)
        self.nf_slider.setRange(10, 150)  # 1.0 to 15.0 dB
        self.nf_slider.setValue(int(radar_state.noise_figure * 10))
        self.nf_slider.valueChanged.connect(self.on_nf_changed)
        
        noise_layout.addWidget(self.nf_label)
        noise_layout.addWidget(self.nf_slider)
        
        info_group = QGroupBox("Signal Info")
        info_layout = QVBoxLayout(info_group)
        
        self.snr_label = QLabel("SNR: -- dB")
        self.echo_label = QLabel("Echo Level: -- dBm")
        
        info_layout.addWidget(self.snr_label)
        info_layout.addWidget(self.echo_label)
        
        self.controls_layout.addWidget(noise_group)
        self.controls_layout.addWidget(info_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        self.ax = self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=0.12, right=0.95, top=0.9, bottom=0.12)
        self.update_plots()
    
    def update_plots(self):
        self.ax.clear()
        
        # Simulate received signal over range
        n_samples = 2000
        r_max = radar_state.r_max
        ranges = np.linspace(0, r_max, n_samples)
        
        # Target range
        target_range = radar_state.target_range
        
        # Generate noise
        noise_power = 10 ** (radar_state.noise_figure / 10) * 1e-12
        noise = np.sqrt(noise_power) * np.random.randn(n_samples)
        
        # Generate echo signal (Gaussian pulse at target range)
        echo_width = r_max / 100  # Width of echo pulse
        if target_range < r_max:
            echo_amplitude = np.sqrt(radar_state.target_rcs) * 1e-5 / (target_range**2 + 1)
            echo = echo_amplitude * np.exp(-((ranges - target_range) / echo_width)**2)
        else:
            echo = np.zeros_like(ranges)
        
        # Combined signal
        received = echo + noise
        
        # Calculate SNR
        signal_power = np.max(echo**2)
        snr_db = 10 * np.log10(signal_power / noise_power + 1e-10)
        
        # Plot
        self.ax.plot(ranges, noise, color='#444444', linewidth=0.5, alpha=0.5, label='Thermal Noise')
        self.ax.plot(ranges, received, color='#00aaff', linewidth=1, alpha=0.8, label='Received Signal')
        self.ax.plot(ranges, echo, color='#ff6b6b', linewidth=2, label='Echo (Clean)')
        
        # Mark target
        if target_range < r_max:
            self.ax.axvline(x=target_range, color='#ffaa00', linestyle='--', linewidth=1, alpha=0.7)
            self.ax.text(target_range + 5, np.max(received) * 0.9, 'TARGET',
                        color='#ffaa00', fontsize=10, fontweight='bold')
        
        self.ax.set_xlabel('Range (km)', fontweight='bold')
        self.ax.set_ylabel('Amplitude (V)', fontweight='bold')
        self.ax.set_title(f'Rx Signal: Echo Embedded in Thermal Noise (NF = {radar_state.noise_figure:.1f} dB)',
                         fontweight='bold', color='#e94560')
        self.ax.legend(loc='upper right')
        self.ax.grid(True, linestyle='--', alpha=0.5)
        
        # Update labels
        self.snr_label.setText(f"SNR: {snr_db:.1f} dB")
        echo_dbm = 10 * np.log10(signal_power * 1000 + 1e-20)
        self.echo_label.setText(f"Echo Level: {echo_dbm:.1f} dBm")
        
        self.canvas.draw()
    
    def on_nf_changed(self, value):
        radar_state.noise_figure = value / 10.0
        self.nf_label.setText(f"Noise Figure: {radar_state.noise_figure:.1f} dB")
        self.update_plots()


# =============================================================================
# MODULE 6: TSR PROCESSOR (DSP)
# =============================================================================
class DSPPopup(BasePopup):
    """TSR Processor - MTI and CFAR Detection."""
    
    def __init__(self, parent=None):
        super().__init__("TSR Processor - MTI & CFAR Detection", parent)
    
    def setup_controls(self):
        mti_group = QGroupBox("MTI Filter")
        mti_layout = QVBoxLayout(mti_group)
        
        self.mti_check = QCheckBox("MTI Enabled")
        self.mti_check.setChecked(radar_state.mti_enabled)
        self.mti_check.stateChanged.connect(self.on_mti_changed)
        mti_layout.addWidget(self.mti_check)
        
        cfar_group = QGroupBox("CFAR Detector")
        cfar_layout = QVBoxLayout(cfar_group)
        
        self.cfar_label = QLabel(f"Threshold: {radar_state.cfar_threshold:.1f} dB")
        self.cfar_slider = QSlider(Qt.Orientation.Horizontal)
        self.cfar_slider.setRange(50, 200)  # 5.0 to 20.0 dB
        self.cfar_slider.setValue(int(radar_state.cfar_threshold * 10))
        self.cfar_slider.valueChanged.connect(self.on_cfar_changed)
        
        cfar_layout.addWidget(self.cfar_label)
        cfar_layout.addWidget(self.cfar_slider)
        
        self.controls_layout.addWidget(mti_group)
        self.controls_layout.addWidget(cfar_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        
        self.ax_raw = self.figure.add_subplot(211)
        self.ax_proc = self.figure.add_subplot(212)
        
        self.figure.subplots_adjust(hspace=0.35, left=0.1, right=0.95, top=0.92, bottom=0.1)
        
        self.update_plots()
    
    def update_plots(self):
        self.ax_raw.clear()
        self.ax_proc.clear()
        
        # Simulate range profile
        n_samples = 1000
        r_max = radar_state.r_max
        ranges = np.linspace(0, r_max, n_samples)
        
        # Generate components
        noise = np.random.randn(n_samples) * 0.3
        
        # Main bang (at t=0, range=0)
        main_bang = 5 * np.exp(-(ranges / 10)**2)
        
        # Clutter (stationary targets - mountains at ~170km)
        clutter = 2 * np.exp(-((ranges - 170) / 30)**2)
        clutter += 1.5 * np.exp(-((ranges - 50) / 20)**2)
        
        # Moving target
        target_range = radar_state.target_range
        target_signal = 1.5 * np.exp(-((ranges - target_range) / 5)**2)
        
        # Raw signal
        raw_signal = main_bang + clutter + target_signal + noise
        
        # Matched filter (pulse compression simulation)
        compressed = signal.correlate(raw_signal, np.ones(20)/20, mode='same')
        compressed = compressed / np.max(compressed) * np.max(raw_signal)
        
        # MTI filter (simple 2-pulse canceller simulation)
        if radar_state.mti_enabled:
            # MTI suppresses stationary targets (clutter)
            mti_output = compressed.copy()
            # Reduce clutter and main bang
            mti_output = mti_output - 0.9 * (main_bang + clutter)
            mti_output = np.maximum(mti_output, noise)
        else:
            mti_output = compressed
        
        # CFAR threshold
        guard_cells = 5
        ref_cells = 20
        cfar_threshold = uniform_filter1d(np.abs(mti_output), size=ref_cells*2)
        cfar_threshold = cfar_threshold * (10 ** (radar_state.cfar_threshold / 20))
        
        # Detections
        detections = np.abs(mti_output) > cfar_threshold
        detection_ranges = ranges[detections]
        detection_values = mti_output[detections]
        
        # Plot raw signal
        self.ax_raw.plot(ranges, raw_signal, color='#88ccff', linewidth=1, alpha=0.6, label='Raw Noisy Signal')
        self.ax_raw.plot(ranges, compressed, color='#0066cc', linewidth=2, label='Matched Filter Output')
        
        # Annotations
        self.ax_raw.annotate('MAIN\nBANG', xy=(5, main_bang[10]), xytext=(30, 4),
                            arrowprops=dict(arrowstyle='->', color='#ff6b6b'),
                            color='#ff6b6b', fontsize=9, fontweight='bold')
        
        self.ax_raw.annotate('CLUTTER', xy=(170, 1.5), xytext=(200, 2.5),
                            arrowprops=dict(arrowstyle='->', color='#ffaa00'),
                            color='#ffaa00', fontsize=9, fontweight='bold')
        
        if target_range < r_max:
            snr = 10 * np.log10(np.max(target_signal)**2 / 0.3**2)
            self.ax_raw.annotate(f'TARGET\nSNR: {snr:.0f} dB', 
                                xy=(target_range, np.max(target_signal)), 
                                xytext=(target_range + 30, 2),
                                arrowprops=dict(arrowstyle='->', color='#00ff88'),
                                color='#00ff88', fontsize=9, fontweight='bold')
        
        self.ax_raw.set_ylabel('Amplitude (V)', fontweight='bold')
        self.ax_raw.set_title('Raw Signal: Before MTI Processing', fontweight='bold', color='#e94560')
        self.ax_raw.legend(loc='upper right', fontsize=9)
        self.ax_raw.grid(True, linestyle='--', alpha=0.5)
        self.ax_raw.set_xlim(0, r_max)
        
        # Plot processed signal
        self.ax_proc.plot(ranges, mti_output, color='#0066cc', linewidth=2, label='MTI Output' if radar_state.mti_enabled else 'Signal')
        self.ax_proc.plot(ranges, cfar_threshold, 'r--', linewidth=2, label='CFAR Threshold')
        
        if len(detection_ranges) > 0:
            self.ax_proc.scatter(detection_ranges, detection_values, 
                                c='#ff0000', marker='x', s=100, linewidths=2, 
                                label='Detections', zorder=5)
        
        self.ax_proc.set_xlabel('Range (km)', fontweight='bold')
        self.ax_proc.set_ylabel('Amplitude (V)', fontweight='bold')
        mti_status = "MTI ON - Clutter Suppressed" if radar_state.mti_enabled else "MTI OFF"
        self.ax_proc.set_title(f'Processed Signal: {mti_status}', fontweight='bold', color='#e94560')
        self.ax_proc.legend(loc='upper right', fontsize=9)
        self.ax_proc.grid(True, linestyle='--', alpha=0.5)
        self.ax_proc.set_xlim(0, r_max)
        
        self.canvas.draw()
    
    def on_mti_changed(self, state):
        radar_state.mti_enabled = state == Qt.CheckState.Checked.value
        self.update_plots()
    
    def on_cfar_changed(self, value):
        radar_state.cfar_threshold = value / 10.0
        self.cfar_label.setText(f"Threshold: {radar_state.cfar_threshold:.1f} dB")
        self.update_plots()


# =============================================================================
# MODULE 7: TDR TRACKER
# =============================================================================
class TDRPopup(BasePopup):
    """TDR Tracker - Kalman Filter Tracking."""
    
    def __init__(self, parent=None):
        super().__init__("TDR Tracker - Kalman Filter", parent)
    
    def setup_controls(self):
        info_group = QGroupBox("Track Status")
        info_layout = QVBoxLayout(info_group)
        
        self.track_label = QLabel("Track: INITIALIZED")
        self.pos_label = QLabel("Position: (0, 0) km")
        self.vel_label = QLabel("Velocity: 0 m/s")
        self.gate_label = QLabel(f"Gate Radius: {radar_state.gate_radius:.1f} km")
        
        info_layout.addWidget(self.track_label)
        info_layout.addWidget(self.pos_label)
        info_layout.addWidget(self.vel_label)
        info_layout.addWidget(self.gate_label)
        
        gate_group = QGroupBox("Gate Control")
        gate_layout = QVBoxLayout(gate_group)
        
        self.gate_slider = QSlider(Qt.Orientation.Horizontal)
        self.gate_slider.setRange(10, 100)  # 1.0 to 10.0 km
        self.gate_slider.setValue(int(radar_state.gate_radius * 10))
        self.gate_slider.valueChanged.connect(self.on_gate_changed)
        gate_layout.addWidget(self.gate_slider)
        
        self.controls_layout.addWidget(info_group)
        self.controls_layout.addWidget(gate_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        self.ax = self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.1)
        self.update_plots()
    
    def update_plots(self):
        self.ax.clear()
        
        # Center view on predicted position
        pred_x = radar_state.kalman_x
        pred_y = radar_state.kalman_y
        view_size = 30  # km
        
        self.ax.set_xlim(pred_x - view_size, pred_x + view_size)
        self.ax.set_ylim(pred_y - view_size, pred_y + view_size)
        self.ax.set_aspect('equal')
        
        # Draw prediction (Blue X)
        self.ax.scatter(pred_x, pred_y, marker='x', s=300, c='#0088ff', 
                       linewidths=4, label='Prediction', zorder=5)
        
        # Draw validation gate (Yellow Circle)
        gate = Circle((pred_x, pred_y), radar_state.gate_radius, 
                      fill=False, color='#ffff00', linewidth=2, linestyle='--',
                      label='Validation Gate')
        self.ax.add_patch(gate)
        
        # Generate measurements (true target + noise + false alarms)
        true_x = radar_state.target_x
        true_y = radar_state.target_y
        
        # True measurement with noise
        meas_x = true_x + np.random.randn() * 2
        meas_y = true_y + np.random.randn() * 2
        
        # False alarms
        n_false = np.random.randint(2, 5)
        false_x = pred_x + (np.random.rand(n_false) - 0.5) * view_size * 1.5
        false_y = pred_y + (np.random.rand(n_false) - 0.5) * view_size * 1.5
        
        # All measurements
        all_meas_x = np.concatenate([[meas_x], false_x])
        all_meas_y = np.concatenate([[meas_y], false_y])
        
        # Plot all measurements
        self.ax.scatter(all_meas_x, all_meas_y, marker='o', s=100, c='#ff4444',
                       label='Measurements', zorder=4)
        
        # Check which measurements are inside gate
        for i, (mx, my) in enumerate(zip(all_meas_x, all_meas_y)):
            dist = np.sqrt((mx - pred_x)**2 + (my - pred_y)**2)
            
            if dist <= radar_state.gate_radius:
                # Valid measurement - draw association line
                self.ax.plot([pred_x, mx], [pred_y, my], 'g-', linewidth=2, alpha=0.7)
                self.ax.scatter(mx, my, marker='o', s=150, facecolors='none',
                               edgecolors='#00ff00', linewidths=2, zorder=6)
        
        # Draw velocity vector
        vel_scale = 0.05
        self.ax.arrow(pred_x, pred_y, 
                     radar_state.kalman_vx * vel_scale, 
                     radar_state.kalman_vy * vel_scale,
                     head_width=1, head_length=0.5, fc='#00ffff', ec='#00ffff',
                     linewidth=2, zorder=7)
        
        self.ax.set_xlabel('East-West (km)', fontweight='bold')
        self.ax.set_ylabel('North-South (km)', fontweight='bold')
        self.ax.set_title('TDR: Kalman Track Association (Zoomed View)', 
                         fontweight='bold', color='#e94560')
        self.ax.legend(loc='upper right')
        self.ax.grid(True, linestyle='--', alpha=0.5)
        
        # Update labels
        self.pos_label.setText(f"Position: ({pred_x:.1f}, {pred_y:.1f}) km")
        vel = np.sqrt(radar_state.kalman_vx**2 + radar_state.kalman_vy**2)
        self.vel_label.setText(f"Velocity: {vel:.0f} m/s")
        
        self.canvas.draw()
    
    def on_gate_changed(self, value):
        radar_state.gate_radius = value / 10.0
        self.gate_label.setText(f"Gate Radius: {radar_state.gate_radius:.1f} km")
        self.update_plots()


# =============================================================================
# MODULE 8: SCOP DISPLAY (PPI)
# =============================================================================
class PPIPopup(BasePopup):
    """SCOP Display - PPI Radar Display."""
    
    def __init__(self, parent=None):
        super().__init__("SCOP Display - Plan Position Indicator (PPI)", parent)
    
    def setup_controls(self):
        info_group = QGroupBox("Track Information")
        info_layout = QVBoxLayout(info_group)
        
        self.range_label = QLabel("Range: -- km")
        self.azimuth_label = QLabel("Azimuth: --°")
        self.velocity_label = QLabel("Velocity: -- m/s")
        self.rcs_label = QLabel("RCS: -- m²")
        
        info_layout.addWidget(self.range_label)
        info_layout.addWidget(self.azimuth_label)
        info_layout.addWidget(self.velocity_label)
        info_layout.addWidget(self.rcs_label)
        
        self.controls_layout.addWidget(info_group)
        self.controls_layout.addStretch()
    
    def setup_plots(self):
        self.figure.clear()
        self.ax = self.figure.add_subplot(111, projection='polar')
        self.figure.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
        self.update_plots()
    
    def update_plots(self):
        self.ax.clear()
        
        # Configure polar plot for PPI
        self.ax.set_facecolor('#000000')
        self.ax.set_theta_zero_location('N')
        self.ax.set_theta_direction(-1)
        
        r_max = radar_state.r_max
        self.ax.set_rlim(0, r_max)
        
        # Draw range rings
        for r in np.linspace(0, r_max, 5)[1:]:
            circle_theta = np.linspace(0, 2*np.pi, 100)
            self.ax.plot(circle_theta, np.ones_like(circle_theta) * r, 
                        color='#00aa00', linewidth=0.5, alpha=0.5)
            self.ax.text(np.pi/4, r, f'{r:.0f}km', color='#00aa00', fontsize=8)
        
        # Draw azimuth lines
        for az in range(0, 360, 30):
            theta = np.radians(az)
            self.ax.plot([theta, theta], [0, r_max], color='#00aa00', 
                        linewidth=0.5, alpha=0.5)
        
        # Draw scan line
        scan_theta = np.radians(radar_state.antenna_azimuth)
        self.ax.plot([scan_theta, scan_theta], [0, r_max], 
                    color='#00ff00', linewidth=3, alpha=0.8)
        
        # Draw scan sweep (fading trail)
        n_trail = 30
        for i in range(n_trail):
            trail_az = radar_state.antenna_azimuth - i * 2
            trail_theta = np.radians(trail_az)
            alpha = 0.3 * (1 - i/n_trail)
            self.ax.plot([trail_theta, trail_theta], [0, r_max], 
                        color='#00ff00', linewidth=2, alpha=alpha)
        
        # Draw target history trail (phosphor persistence)
        if len(radar_state.target_history) > 0:
            trail = np.array(radar_state.target_history)
            # Convert to polar
            trail_r = np.sqrt(trail[:, 0]**2 + trail[:, 1]**2)
            trail_theta = np.arctan2(trail[:, 0], trail[:, 1])
            
            # Draw with fading
            n_points = len(trail_r)
            for i in range(max(0, n_points - 100), n_points):
                alpha = 0.3 * (i - (n_points - 100)) / 100
                if alpha > 0:
                    self.ax.scatter(trail_theta[i], trail_r[i], 
                                   c='#00ff00', s=5, alpha=alpha)
        
        # Draw current target
        target_r = radar_state.target_range
        target_theta = np.radians(radar_state.target_azimuth)
        
        if target_r < r_max:
            # Bright blip for target
            self.ax.scatter(target_theta, target_r, c='#00ff00', s=100, 
                           marker='o', zorder=5)
            
            # Draw synthetic video (range extent)
            self.ax.scatter(target_theta, target_r, c='#88ff88', s=30, 
                           marker='o', alpha=0.5, zorder=4)
        
        # Style
        self.ax.set_rticks([])
        self.ax.set_thetagrids(range(0, 360, 30), color='#00aa00', fontsize=9)
        self.ax.tick_params(colors='#00aa00')
        self.ax.spines['polar'].set_color('#00aa00')
        
        # Update info panel
        self.range_label.setText(f"Range: {radar_state.target_range:.1f} km")
        self.azimuth_label.setText(f"Azimuth: {radar_state.target_azimuth:.1f}°")
        self.velocity_label.setText(f"Velocity: {radar_state.target_velocity:.0f} m/s")
        self.rcs_label.setText(f"RCS: {radar_state.target_rcs:.2f} m²")
        
        self.canvas.draw()


# =============================================================================
# MAIN WINDOW - BLOCK DIAGRAM
# =============================================================================
class EagleLabMainWindow(QMainWindow):
    """Main window with block diagram flowchart."""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Eagle Lab - Interactive Radar Simulator")
        self.setMinimumSize(1200, 400)
        self.setStyleSheet(DARK_STYLE)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        
        # Title
        title = QLabel("🦅 EAGLE LAB - Interactive Radar Simulator")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #e94560;
            padding: 20px;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Click any block to open its detailed analyzer")
        subtitle.setStyleSheet("color: #00ff88; font-size: 14px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle)
        
        # Block diagram container
        diagram_widget = QWidget()
        diagram_layout = QHBoxLayout(diagram_widget)
        diagram_layout.setSpacing(10)
        
        # Create blocks
        blocks = [
            ("⏱️ CLOCK", "Timing & Sync\nPRF Control", self.open_clock),
            ("📊 WFG", "Waveform Gen\nChirp/Pulse", self.open_wfg),
            ("📡 TX", "Transmitter\n32 kW", self.open_tx),
            ("📻 ANTENNA", "Rotating Beam\nEnvironment", self.open_env),
            ("📥 RX", "Receiver\nLNA/Mixer", self.open_rx),
            ("🔬 TSR", "DSP Processor\nMTI/CFAR", self.open_dsp),
            ("🎯 TDR", "Tracker\nKalman Filter", self.open_tdr),
            ("🖥️ SCOP", "PPI Display\nOperator View", self.open_ppi),
        ]
        
        for i, (name, desc, callback) in enumerate(blocks):
            block_frame = QFrame()
            block_layout = QVBoxLayout(block_frame)
            
            btn = QPushButton(name)
            btn.setMinimumSize(120, 80)
            btn.clicked.connect(callback)
            btn.setStyleSheet("""
                QPushButton {
                    font-size: 16px;
                    font-weight: bold;
                }
            """)
            
            desc_label = QLabel(desc)
            desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            desc_label.setStyleSheet("color: #888888; font-size: 10px;")
            
            block_layout.addWidget(btn)
            block_layout.addWidget(desc_label)
            
            diagram_layout.addWidget(block_frame)
            
            # Add arrow between blocks (except last)
            if i < len(blocks) - 1:
                arrow = QLabel("→")
                arrow.setStyleSheet("color: #00ff88; font-size: 30px; font-weight: bold;")
                arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
                diagram_layout.addWidget(arrow)
        
        main_layout.addWidget(diagram_widget)
        
        # Status bar
        self.status_label = QLabel("Simulation Running | Time: 0.00s")
        self.status_label.setStyleSheet("""
            color: #00ff88;
            font-size: 12px;
            padding: 10px;
            background-color: #16213e;
            border-radius: 5px;
        """)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.status_label)
        
        # Store popup references
        self.popups = {}
        
        # Simulation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_simulation)
        self.timer.start(50)  # 50ms = 20 FPS
    
    def update_simulation(self):
        """Advance simulation and update all open windows."""
        dt = radar_state.dt
        radar_state.sim_time += dt
        
        # Update antenna azimuth
        radar_state.antenna_azimuth += radar_state.scan_rate * dt
        if radar_state.antenna_azimuth >= 360:
            radar_state.antenna_azimuth -= 360
        
        # Update target (Figure-8 pattern)
        radar_state.target_phase += 0.02
        center_x, center_y = 150, 100
        scale = 50
        radar_state.target_x = center_x + scale * np.sin(radar_state.target_phase)
        radar_state.target_y = center_y + scale * np.sin(2 * radar_state.target_phase)
        
        # Record history
        radar_state.target_history.append([radar_state.target_x, radar_state.target_y])
        
        # Fluctuate RCS (Swerling I model simulation)
        radar_state.target_rcs = np.abs(np.random.exponential(5) * 
                                        (1 + 0.3 * np.sin(radar_state.target_phase * 3)))
        radar_state.rcs_history.append(radar_state.target_rcs)
        
        # Update Kalman prediction (simplified)
        alpha = 0.1
        radar_state.kalman_x = (1-alpha) * radar_state.kalman_x + alpha * radar_state.target_x
        radar_state.kalman_y = (1-alpha) * radar_state.kalman_y + alpha * radar_state.target_y
        radar_state.kalman_vx = (radar_state.target_x - radar_state.kalman_x) / dt * 0.01
        radar_state.kalman_vy = (radar_state.target_y - radar_state.kalman_y) / dt * 0.01
        
        # Update status
        self.status_label.setText(
            f"Simulation Running | Time: {radar_state.sim_time:.2f}s | "
            f"PRF: {radar_state.prf:.0f} Hz | "
            f"Antenna: {radar_state.antenna_azimuth:.1f}°"
        )
        
        # Update all open popups
        for popup in self.popups.values():
            if popup.isVisible():
                popup.update_plots()
    
    def open_popup(self, name, popup_class):
        """Open or focus a popup window."""
        if name not in self.popups or not self.popups[name].isVisible():
            self.popups[name] = popup_class(self)
        self.popups[name].show()
        self.popups[name].raise_()
        self.popups[name].activateWindow()
    
    def open_clock(self):
        self.open_popup("clock", ClockPopup)
    
    def open_wfg(self):
        self.open_popup("wfg", WFGPopup)
    
    def open_tx(self):
        self.open_popup("tx", TxPopup)
    
    def open_env(self):
        self.open_popup("env", EnvPopup)
    
    def open_rx(self):
        self.open_popup("rx", RxPopup)
    
    def open_dsp(self):
        self.open_popup("dsp", DSPPopup)
    
    def open_tdr(self):
        self.open_popup("tdr", TDRPopup)
    
    def open_ppi(self):
        self.open_popup("ppi", PPIPopup)


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================
def main():
    """Launch Eagle Lab application."""
    app = QApplication(sys.argv)
    
    # Set application-wide dark palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor('#1a1a2e'))
    palette.setColor(QPalette.ColorRole.WindowText, QColor('#00ff88'))
    palette.setColor(QPalette.ColorRole.Base, QColor('#16213e'))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor('#0f3460'))
    palette.setColor(QPalette.ColorRole.Text, QColor('#00ff88'))
    palette.setColor(QPalette.ColorRole.Button, QColor('#16213e'))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor('#00ff88'))
    palette.setColor(QPalette.ColorRole.Highlight, QColor('#e94560'))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor('#ffffff'))
    app.setPalette(palette)
    
    window = EagleLabMainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

