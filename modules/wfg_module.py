"""
Eagle Lab - WFG Module (Modern)
================================
Professional waveform generator with advanced spectrogram.
"""

import numpy as np
from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QComboBox, QLabel
from PyQt6.QtCore import Qt
from scipy import signal

from .base_module import ModernBaseModule
from ui.plotting_utils import setup_axis_style, PLOT_COLORS_MODERN
import config as cfg


class WFGPopup(ModernBaseModule):
    """Modern Waveform Generator Analyzer."""
    
    def __init__(self, parent=None):
        super().__init__(
            "Waveform Generator",
            "LFM Chirp Design & Spectral Analysis",
            parent
        )
    
    def setup_content(self):
        # Control Panel
        controls_row = QHBoxLayout()
        
        # Waveform selector
        wf_col = QVBoxLayout()
        wf_title = QLabel("WAVEFORM TYPE")
        wf_title.setStyleSheet("color: #64748b; font-weight: 700; font-size: 11px; margin-bottom: 8px;")
        
        self.wf_combo = QComboBox()
        self.wf_combo.addItems(["Chirp-Up", "Chirp-Down", "Rectangular"])
        self.wf_combo.setCurrentText(self.sim.radar.waveform)
        self.wf_combo.currentTextChanged.connect(self._on_waveform_changed)
        self.wf_combo.setFixedWidth(180)
        
        wf_col.addWidget(wf_title)
        wf_col.addWidget(self.wf_combo)
        
        # Parameters display
        params_col = QVBoxLayout()
        params_title = QLabel("PARAMETERS")
        params_title.setStyleSheet("color: #64748b; font-weight: 700; font-size: 11px; margin-bottom: 8px;")
        
        self.bw_label = self.create_metric_label(f"B = {cfg.BANDWIDTH/1e6:.1f} MHz", is_value=True)
        self.tau_label = self.create_metric_label(f"τ = {cfg.TAU_LONG*1e6:.0f} µs", is_value=True)
        self.tbp_label = self.create_metric_label(f"TBP = {cfg.BANDWIDTH * cfg.TAU_LONG:.0f}", is_value=True)
        
        params_col.addWidget(params_title)
        params_col.addWidget(self.bw_label)
        params_col.addWidget(self.tau_label)
        params_col.addWidget(self.tbp_label)
        
        controls_row.addLayout(wf_col)
        controls_row.addSpacing(30)
        controls_row.addLayout(params_col)
        controls_row.addStretch()
        
        self.content_layout.addLayout(controls_row)
        
        # Plot
        plot_title = QLabel("SPECTRAL ANALYSIS")
        plot_title.setStyleSheet("color: #64748b; font-weight: 700; font-size: 11px; margin: 20px 0 10px 0;")
        self.content_layout.addWidget(plot_title)
        
        self.figure, self.canvas = self.create_plot_canvas(figsize=(14, 10))
        self.content_layout.addWidget(self.canvas, stretch=1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update waveform plots."""
        self.figure.clear()
        
        gs = self.figure.add_gridspec(2, 1, height_ratios=[1, 2], hspace=0.3,
                                       left=0.08, right=0.96, top=0.94, bottom=0.08)
        ax_time = self.figure.add_subplot(gs[0])
        ax_spec = self.figure.add_subplot(gs[1])
        
        tau = cfg.TAU_LONG
        fs = 50e6
        n_samples = int(tau * fs)
        t = np.linspace(0, tau, n_samples)
        f_visual = cfg.VISUAL_CARRIER_FREQ
        
        waveform = self.sim.radar.waveform
        
        if waveform == "Chirp-Up":
            k = cfg.BANDWIDTH / tau
            phase = 2 * np.pi * (0 * t + 0.5 * k * t**2)
            title = f"LFM Up-Chirp | B = {cfg.BANDWIDTH/1e6:.0f} MHz, τ = {tau*1e6:.0f} µs"
        elif waveform == "Chirp-Down":
            k = -cfg.BANDWIDTH / tau
            phase = 2 * np.pi * (cfg.BANDWIDTH * t + 0.5 * k * t**2)
            title = f"LFM Down-Chirp | B = {cfg.BANDWIDTH/1e6:.0f} MHz, τ = {tau*1e6:.0f} µs"
        else:
            phase = 2 * np.pi * f_visual * t
            title = f"Rectangular Pulse | f = {f_visual/1e6:.0f} MHz, τ = {tau*1e6:.0f} µs"
        
        waveform_signal = np.cos(phase)
        
        # Time domain
        n_show = min(int(tau * f_visual * 15), len(t))
        t_us = t[:n_show] * 1e6
        
        ax_time.plot(t_us, waveform_signal[:n_show], color=PLOT_COLORS_MODERN['primary'], linewidth=1.5, alpha=0.9)
        ax_time.fill_between(t_us, -1.1, 1.1, alpha=0.08, color=PLOT_COLORS_MODERN['primary'])
        
        setup_axis_style(ax_time, f'Time Domain: {title}', 'Time (µs)', 'Amplitude (V)')
        ax_time.set_ylim(-1.4, 1.4)
        ax_time.axhline(y=0, color='#cbd5e1', linestyle='-', linewidth=0.8, alpha=0.5)
        
        # Spectrogram
        if waveform != "Rectangular":
            nperseg = 128
            noverlap = 120
            f_spec, t_spec, Sxx = signal.spectrogram(waveform_signal, fs, 
                                                      nperseg=nperseg, noverlap=noverlap)
            
            Sxx_db = 10 * np.log10(Sxx + 1e-10)
            Sxx_db = np.clip(Sxx_db, Sxx_db.max() - 45, Sxx_db.max())
            
            extent = [t_spec[0]*1e6, t_spec[-1]*1e6, f_spec[0]/1e6, f_spec[-1]/1e6]
            
            im = ax_spec.imshow(Sxx_db, aspect='auto', origin='lower', extent=extent,
                               cmap='turbo', interpolation='bilinear')
            
            # Frequency line
            t_line = np.linspace(0, tau, 100) * 1e6
            if waveform == "Chirp-Up":
                f_line = (cfg.BANDWIDTH * (t_line / (tau*1e6))) / 1e6
            else:
                f_line = (cfg.BANDWIDTH - cfg.BANDWIDTH * (t_line / (tau*1e6))) / 1e6
            
            ax_spec.plot(t_line, f_line, 'w-', linewidth=3.5, label='Inst. Frequency', alpha=0.9)
            
            # Annotations
            ax_spec.text(tau*1e6*0.05, f_line[0] + 0.15, f'f₀ = {f_line[0]:.1f} MHz',
                        color='white', fontsize=11, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='black', alpha=0.7))
            ax_spec.text(tau*1e6*0.85, f_line[-1] - 0.15, f'f₁ = {f_line[-1]:.1f} MHz',
                        color='white', fontsize=11, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='black', alpha=0.7))
            
            cbar = self.figure.colorbar(im, ax=ax_spec, shrink=0.85, pad=0.02)
            cbar.set_label('Power (dB)', fontsize=11, fontweight='600')
            
            setup_axis_style(ax_spec, 'Spectrogram: Frequency Evolution', 
                            'Time (µs)', 'Frequency (MHz)', legend=True)
        else:
            freq = np.fft.fftfreq(len(waveform_signal), 1/fs)
            spectrum = np.abs(np.fft.fft(waveform_signal))
            spectrum_db = 20 * np.log10(spectrum / np.max(spectrum) + 1e-10)
            
            pos_mask = (freq >= 0) & (freq <= fs/4)
            ax_spec.plot(freq[pos_mask]/1e6, spectrum_db[pos_mask],
                        color=PLOT_COLORS_MODERN['primary'], linewidth=2)
            ax_spec.fill_between(freq[pos_mask]/1e6, -80, spectrum_db[pos_mask], 
                                alpha=0.15, color=PLOT_COLORS_MODERN['primary'])
            ax_spec.set_ylim(-70, 5)
            
            setup_axis_style(ax_spec, 'Power Spectrum', 'Frequency (MHz)', 'Magnitude (dB)')
        
        self.canvas.draw()
    
    def _on_waveform_changed(self, waveform):
        """Handle waveform type change."""
        self.sim.radar.waveform = waveform
        self.update_plots()
