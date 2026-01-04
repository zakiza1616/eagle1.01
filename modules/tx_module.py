"""
Eagle Lab - Tx Monitor Module
==============================
High power signal oscilloscope showing carrier wave oscillations.
"""

import time
import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QFrame
)

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from ui.styling import DARK_STYLE, PLOT_COLORS, configure_matplotlib_style
from ui.plotting_utils import setup_axis_style
from simulation_core import get_simulation
import config as cfg

configure_matplotlib_style()


class TxPopup(QDialog):
    """Tx Monitor - High Power Amplifier oscilloscope with visible carrier."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Eagle Lab - Tx Monitor (32 kW High Power Amplifier)")
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(DARK_STYLE)
        
        self.sim = get_simulation()
        self.last_draw = 0.0
        self.min_interval = 0.15  # seconds between redraws for performance
        
        main_layout = QVBoxLayout(self)
        
        # Controls/Info
        controls_frame = QFrame()
        controls_frame.setObjectName("top_bar")
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setContentsMargins(20, 10, 20, 10)
        
        # Transmitter Status
        status_group = QGroupBox("Transmitter Status")
        status_layout = QVBoxLayout(status_group)
        
        self.power_label = QLabel(f"Peak Power: {cfg.TX_POWER/1000:.0f} kW")
        self.power_label.setStyleSheet("color: #ff4444; font-size: 16px; font-weight: bold;")
        
        self.freq_label = QLabel(f"Carrier Frequency: {cfg.FC/1e9:.1f} GHz (X-band)")
        self.freq_label.setStyleSheet("color: #00ff88;")
        
        self.visual_label = QLabel(f"Display Freq: {cfg.VISUAL_CARRIER_FREQ/1e6:.0f} MHz (for visibility)")
        self.visual_label.setStyleSheet("color: #888888; font-style: italic;")
        
        status_layout.addWidget(self.power_label)
        status_layout.addWidget(self.freq_label)
        status_layout.addWidget(self.visual_label)
        
        # Current Mode
        mode_group = QGroupBox("Current Settings")
        mode_layout = QVBoxLayout(mode_group)
        
        self.mode_label = QLabel()
        self.prf_label = QLabel()
        self.wf_label = QLabel()
        
        for lbl in [self.mode_label, self.prf_label, self.wf_label]:
            lbl.setStyleSheet("color: #00ff88;")
            mode_layout.addWidget(lbl)
        
        self._update_labels()
        
        controls_layout.addWidget(status_group)
        controls_layout.addWidget(mode_group)
        controls_layout.addStretch()
        
        main_layout.addWidget(controls_frame)
        
        # Plot
        self.figure = Figure(figsize=(14, 7), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, stretch=1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update oscilloscope display with visible carrier wave."""
        if time.time() - self.last_draw < self.min_interval:
            return
        self.figure.clear()
        self._update_labels()
        
        gs = self.figure.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.3,
                                       left=0.08, right=0.95, top=0.92, bottom=0.1)
        ax_main = self.figure.add_subplot(gs[0])
        ax_zoom = self.figure.add_subplot(gs[1])
        
        # Generate multiple pulses
        pri = self.sim.radar.pri
        n_pulses = 3
        t_total = n_pulses * pri
        
        # Use visual frequency for carrier (5 MHz for visible oscillations)
        f_carrier = cfg.VISUAL_CARRIER_FREQ
        
        # Sampling for visible oscillations: need ~20 samples per cycle
        samples_per_cycle = 20
        fs = f_carrier * samples_per_cycle
        n_samples = int(t_total * fs)
        n_samples = min(n_samples, 500000)  # Cap for performance
        
        t = np.linspace(0, t_total, n_samples)
        
        # Generate signal
        amplitude = np.sqrt(cfg.TX_POWER)  # Voltage amplitude
        tx_signal = np.zeros_like(t)
        envelope = np.zeros_like(t)
        
        tau_long = cfg.TAU_LONG
        tau_short = cfg.TAU_SHORT
        
        pulse_info = []
        
        for i in range(n_pulses):
            t_start = i * pri
            tau = tau_long if (self.sim.radar.mode == "Fixed" or i % 2 == 0) else tau_short
            
            mask = (t >= t_start) & (t < t_start + tau)
            t_local = t[mask] - t_start
            
            # Generate carrier with chirp modulation
            if self.sim.radar.waveform == "Chirp-Up":
                k = cfg.BANDWIDTH / tau
                phase = 2 * np.pi * (f_carrier * t_local + 0.5 * k * t_local**2)
            elif self.sim.radar.waveform == "Chirp-Down":
                k = -cfg.BANDWIDTH / tau
                phase = 2 * np.pi * ((f_carrier + cfg.BANDWIDTH) * t_local + 0.5 * k * t_local**2)
            else:
                phase = 2 * np.pi * f_carrier * t_local
            
            tx_signal[mask] = amplitude * np.cos(phase)
            envelope[mask] = amplitude
            
            pulse_info.append((t_start, tau, "LONG" if tau == tau_long else "SHORT"))
        
        # Main plot - full view
        t_ms = t * 1000
        
        ax_main.plot(t_ms, tx_signal, color=PLOT_COLORS['blue'], linewidth=0.3, alpha=0.8)
        ax_main.plot(t_ms, envelope, color=PLOT_COLORS['red'], linewidth=2, label='Envelope')
        ax_main.plot(t_ms, -envelope, color=PLOT_COLORS['red'], linewidth=2)
        
        # Pulse labels
        for t_start, tau, pulse_type in pulse_info:
            ax_main.text((t_start + tau/2) * 1000, amplitude * 1.15, pulse_type,
                        ha='center', color=PLOT_COLORS['orange'], fontsize=11, fontweight='bold')
        
        setup_axis_style(ax_main,
                        f'Tx Oscilloscope: High Power RF Signal ({cfg.TX_POWER/1000:.0f} kW Peak, {self.sim.radar.waveform})',
                        'Time (ms)', 'Amplitude (V)')
        ax_main.legend(loc='upper right')
        ax_main.set_xlim(0, t_total * 1000)
        ax_main.set_ylim(-amplitude * 1.4, amplitude * 1.4)
        
        # Zoom plot - show carrier detail
        zoom_start = 0
        zoom_duration = min(tau_long * 0.1, 10e-6)  # Show first 10% or 10µs
        
        mask_zoom = (t >= zoom_start) & (t < zoom_start + zoom_duration)
        t_zoom_us = (t[mask_zoom] - zoom_start) * 1e6
        
        if len(t_zoom_us) > 0:
            ax_zoom.plot(t_zoom_us, tx_signal[mask_zoom], color=PLOT_COLORS['blue'], linewidth=1.5)
            ax_zoom.axhline(y=amplitude, color=PLOT_COLORS['red'], linestyle='--', linewidth=1.5, label='Peak')
            ax_zoom.axhline(y=-amplitude, color=PLOT_COLORS['red'], linestyle='--', linewidth=1.5)
            
            setup_axis_style(ax_zoom,
                            f'Carrier Detail (Zoomed): {f_carrier/1e6:.0f} MHz Oscillations',
                            'Time (µs)', 'Amplitude (V)')
            ax_zoom.legend(loc='upper right')
        
        self.canvas.draw()
        self.last_draw = time.time()
    
    def _update_labels(self):
        self.mode_label.setText(f"Mode: {self.sim.radar.mode}")
        self.prf_label.setText(f"PRF: {self.sim.radar.prf:.0f} Hz")
        self.wf_label.setText(f"Waveform: {self.sim.radar.waveform}")

