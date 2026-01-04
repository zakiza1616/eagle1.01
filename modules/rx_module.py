"""
Eagle Lab - Rx Chain Module
============================
Echo signal with thermal noise visualization.
"""

import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QSlider, QFrame
)
from PyQt6.QtCore import Qt

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from ui.styling import DARK_STYLE, PLOT_COLORS, configure_matplotlib_style
from ui.plotting_utils import setup_axis_style, add_arrow_annotation
from simulation_core import get_simulation
import config as cfg

configure_matplotlib_style()


class RxPopup(QDialog):
    """Rx Chain - Echo signal buried in thermal noise."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Eagle Lab - Rx Chain (Echo in Thermal Noise)")
        self.setMinimumSize(1000, 700)
        self.setStyleSheet(DARK_STYLE)
        
        self.sim = get_simulation()
        
        main_layout = QVBoxLayout(self)
        
        # Controls
        controls_frame = QFrame()
        controls_frame.setObjectName("top_bar")
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setContentsMargins(20, 10, 20, 10)
        
        # Noise Control
        noise_group = QGroupBox("Noise Control")
        noise_layout = QVBoxLayout(noise_group)
        
        self.nf_label = QLabel(f"Noise Figure: {self.sim.radar.noise_figure:.1f} dB")
        self.nf_label.setStyleSheet("color: #00ff88; font-size: 14px;")
        
        self.nf_slider = QSlider(Qt.Orientation.Horizontal)
        self.nf_slider.setRange(10, 150)  # 1.0 to 15.0 dB
        self.nf_slider.setValue(int(self.sim.radar.noise_figure * 10))
        self.nf_slider.valueChanged.connect(self._on_nf_changed)
        
        noise_layout.addWidget(self.nf_label)
        noise_layout.addWidget(self.nf_slider)
        
        # Signal Info
        info_group = QGroupBox("Signal Analysis")
        info_layout = QVBoxLayout(info_group)
        
        self.snr_label = QLabel("SNR: -- dB")
        self.echo_label = QLabel("Echo Power: -- dBm")
        self.noise_power_label = QLabel("Noise Power: -- dBm")
        
        for lbl in [self.snr_label, self.echo_label, self.noise_power_label]:
            lbl.setStyleSheet("color: #00ff88;")
            info_layout.addWidget(lbl)
        
        controls_layout.addWidget(noise_group)
        controls_layout.addWidget(info_group)
        controls_layout.addStretch()
        
        main_layout.addWidget(controls_frame)
        
        # Plot
        self.figure = Figure(figsize=(12, 7), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, stretch=1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update received signal plot."""
        self.figure.clear()
        
        gs = self.figure.add_gridspec(2, 1, height_ratios=[2, 1], hspace=0.35,
                                      left=0.1, right=0.95, top=0.9, bottom=0.1)
        ax = self.figure.add_subplot(gs[0])
        ax_snr = self.figure.add_subplot(gs[1])
        
        # Range axis
        n_samples = 2000
        r_max = self.sim.radar.r_max
        ranges = np.linspace(0, r_max, n_samples)
        
        # Target range
        target_range = self.sim.target.range_km
        
        # Noise generation
        noise_figure_linear = 10 ** (self.sim.radar.noise_figure / 10)
        noise_power = cfg.BOLTZMANN * cfg.TEMP_REF * cfg.BANDWIDTH * noise_figure_linear
        noise_voltage = np.sqrt(noise_power) * 1e6  # Scale for visualization
        noise = noise_voltage * np.random.randn(n_samples)
        
        # Echo signal (point target response)
        echo_width = r_max / 150  # Compressed pulse width
        echo = np.zeros_like(ranges)
        
        if target_range < r_max and target_range > 0:
            # Radar equation: received power decreases with R^4
            # Simplified model for visualization
            rcs = self.sim.target.rcs
            range_factor = (100 / (target_range + 10)) ** 2  # Normalized, avoid div by zero
            echo_amplitude = np.sqrt(rcs) * range_factor * noise_voltage * 5
            
            # Gaussian pulse shape (matched filter output)
            echo = echo_amplitude * np.exp(-((ranges - target_range) / echo_width)**2)
        
        # Combined received signal
        received = echo + noise
        
        # Calculate SNR
        signal_power = np.max(echo**2) if np.max(echo) > 0 else 1e-20
        noise_power_actual = np.var(noise)
        snr_db = 10 * np.log10(signal_power / noise_power_actual)
        
        # Plot
        ax.plot(ranges, noise, color='#cccccc', linewidth=0.5, alpha=0.6, label='Thermal Noise Floor')
        ax.plot(ranges, received, color=PLOT_COLORS['blue'], linewidth=0.8, alpha=0.9, label='Received Signal')
        
        if target_range < r_max:
            ax.plot(ranges, echo, color=PLOT_COLORS['red'], linewidth=2, label='Echo (True)')
            
            # Target marker
            ax.axvline(x=target_range, color=PLOT_COLORS['orange'], linestyle='--', 
                      linewidth=1.5, alpha=0.7)
            
            # SNR annotation
            peak_idx = np.argmax(echo)
            add_arrow_annotation(ax, 
                               (ranges[peak_idx], echo[peak_idx]),
                               (ranges[peak_idx] + r_max*0.1, echo[peak_idx] * 1.3),
                               f'TARGET\nSNR: {snr_db:.1f} dB',
                               'green')
        
        # Noise floor indicator
        noise_rms = np.sqrt(noise_power_actual)
        ax.axhline(y=noise_rms, color=PLOT_COLORS['gray'], linestyle=':', linewidth=1.5)
        ax.axhline(y=-noise_rms, color=PLOT_COLORS['gray'], linestyle=':', linewidth=1.5)
        ax.text(r_max * 0.02, noise_rms * 1.2, f'Noise RMS', color=PLOT_COLORS['gray'], fontsize=9)
        
        setup_axis_style(ax,
                        f'Rx Signal: Echo Embedded in Thermal Noise (NF = {self.sim.radar.noise_figure:.1f} dB)',
                        'Range (km)', 'Amplitude (µV)', legend=True)
        
        ax.set_xlim(0, r_max)

        # === SNR HISTORY ===
        if len(self.sim.snr_history) > 0:
            hist = np.array(self.sim.snr_history)
            t_hist = hist[:, 0]
            snr_vals = hist[:, 1]
            # Show last 120s
            mask = t_hist > t_hist[-1] - 120
            ax_snr.plot(t_hist[mask], snr_vals[mask], color=PLOT_COLORS['green'], linewidth=1.5, label='SNR (est)')
            setup_axis_style(ax_snr, 'SNR temporel (estimé)', 'Time (s)', 'SNR (dB)', legend=True)
            ax_snr.set_ylim(min(-10, snr_vals[mask].min() - 3), snr_vals[mask].max() + 3)
        else:
            setup_axis_style(ax_snr, 'SNR temporel (estimé)', 'Time (s)', 'SNR (dB)')
        
        # Update info labels
        self.snr_label.setText(f"SNR: {snr_db:.1f} dB")
        echo_power_dbm = 10 * np.log10(signal_power * 1e-3 + 1e-20)
        noise_power_dbm = 10 * np.log10(noise_power_actual * 1e-3 + 1e-20)
        self.echo_label.setText(f"Echo Power: {echo_power_dbm:.1f} dBm")
        self.noise_power_label.setText(f"Noise Power: {noise_power_dbm:.1f} dBm")
        
        self.canvas.draw()
    
    def _on_nf_changed(self, value):
        self.sim.radar.noise_figure = value / 10.0
        self.nf_label.setText(f"Noise Figure: {self.sim.radar.noise_figure:.1f} dB")
        self.update_plots()

