"""
Eagle Lab - Military WFG Module
================================
Oscilloscope-style waveform generator.
"""

import numpy as np
from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QFrame
from scipy import signal

from .military_base import MilitaryBaseModule
from ui.military_style import PLOT_COLORS_MILITARY
from simulation_core import get_simulation
import config as cfg


class MilitaryWFGPopup(MilitaryBaseModule):
    """Military-standard WFG with oscilloscope display."""
    
    def __init__(self, parent=None):
        super().__init__(
            "Waveform Generator",
            "LFM Chirp Synthesis - Spectral Analysis",
            parent
        )
    
    def setup_content(self):
        # Controls
        control_frame = QFrame()
        control_frame.setObjectName("panel")
        control_layout = QHBoxLayout(control_frame)
        control_layout.setContentsMargins(15, 10, 15, 10)
        control_layout.setSpacing(30)
        
        # Waveform selector
        wf_col = QVBoxLayout()
        wf_title = QLabel("WAVEFORM")
        wf_title.setStyleSheet("color: #707070; font-size: 9px; font-weight: 600;")
        
        self.wf_combo = QComboBox()
        self.wf_combo.addItems(["Chirp-Up", "Chirp-Down", "Rectangular"])
        self.wf_combo.setCurrentText(self.sim.radar.waveform)
        self.wf_combo.currentTextChanged.connect(self._on_waveform_changed)
        self.wf_combo.setMinimumWidth(150)
        
        wf_col.addWidget(wf_title)
        wf_col.addWidget(self.wf_combo)
        
        # Parameters
        params_col = QVBoxLayout()
        
        self.bw_label = QLabel(f"B={cfg.BANDWIDTH/1e6:.0f}MHz")
        self.tau_label = QLabel(f"τ={cfg.TAU_LONG*1e6:.0f}µs")
        self.tbp_label = QLabel(f"TBP={cfg.BANDWIDTH * cfg.TAU_LONG:.0f}")
        
        for lbl in [self.bw_label, self.tau_label, self.tbp_label]:
            lbl.setObjectName("data_value")
            lbl.setStyleSheet("color: #00bfff; font-size: 11px; font-family: 'Consolas', monospace;")
            params_col.addWidget(lbl)
        
        control_layout.addLayout(wf_col)
        control_layout.addLayout(params_col)
        control_layout.addStretch()
        
        self.content_layout.addWidget(control_frame)
        
        # Display
        display_title = QLabel("WAVEFORM ANALYSIS")
        display_title.setStyleSheet("""
            color: #b0b0b0;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin: 10px 0;
        """)
        self.content_layout.addWidget(display_title)
        
        self.figure, self.canvas = self.create_oscilloscope_canvas(figsize=(14, 10))
        self.content_layout.addWidget(self.canvas, 1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update waveform oscilloscope."""
        self.figure.clear()
        
        gs = self.figure.add_gridspec(2, 1, height_ratios=[1, 2], hspace=0.3,
                                       left=0.08, right=0.94, top=0.92, bottom=0.08)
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
        elif waveform == "Chirp-Down":
            k = -cfg.BANDWIDTH / tau
            phase = 2 * np.pi * (cfg.BANDWIDTH * t + 0.5 * k * t**2)
        else:
            phase = 2 * np.pi * f_visual * t
        
        waveform_signal = np.cos(phase)
        
        # Time domain - Yellow trace
        n_show = min(int(tau * f_visual * 12), len(t))
        t_us = t[:n_show] * 1e6
        
        ax_time.plot(t_us, waveform_signal[:n_show], color='#ffff00', linewidth=1.0)
        ax_time.axhline(y=0, color='#003300', linestyle='-', linewidth=0.8)
        
        ax_time.grid(True, linestyle='-', linewidth=0.5, alpha=0.4, color='#003300')
        ax_time.set_facecolor('#000000')
        
        ax_time.set_xlabel('TIME (µs)', color='#00ff00', fontsize=10, family='Consolas', weight='bold')
        ax_time.set_ylabel('AMPL (V)', color='#00ff00', fontsize=10, family='Consolas', weight='bold')
        ax_time.set_title(f'TIME DOMAIN: {waveform}',
                         color='#00bfff', fontsize=11, weight='bold', family='Consolas')
        
        ax_time.tick_params(colors='#00ff00', labelsize=9)
        for spine in ax_time.spines.values():
            spine.set_color('#00ff00')
        
        ax_time.set_ylim(-1.3, 1.3)
        
        # Spectrogram with green trace
        if waveform != "Rectangular":
            nperseg = 128
            f_spec, t_spec, Sxx = signal.spectrogram(waveform_signal, fs, 
                                                      nperseg=nperseg, noverlap=120)
            
            Sxx_db = 10 * np.log10(Sxx + 1e-10)
            Sxx_db = np.clip(Sxx_db, Sxx_db.max() - 40, Sxx_db.max())
            
            extent = [t_spec[0]*1e6, t_spec[-1]*1e6, f_spec[0]/1e6, f_spec[-1]/1e6]
            
            # Use green-yellow colormap for military look
            im = ax_spec.imshow(Sxx_db, aspect='auto', origin='lower', extent=extent,
                               cmap='hot', interpolation='bilinear')
            
            # Frequency line (green)
            t_line = np.linspace(0, tau, 100) * 1e6
            if waveform == "Chirp-Up":
                f_line = (cfg.BANDWIDTH * (t_line / (tau*1e6))) / 1e6
            else:
                f_line = (cfg.BANDWIDTH - cfg.BANDWIDTH * (t_line / (tau*1e6))) / 1e6
            
            ax_spec.plot(t_line, f_line, color='#00ff00', linewidth=3, 
                        label='INST FREQ', linestyle='-')
            
            cbar = self.figure.colorbar(im, ax=ax_spec, shrink=0.8)
            cbar.set_label('PWR (dB)', fontsize=10, color='#00ff00', family='Consolas')
            cbar.ax.tick_params(colors='#00ff00', labelsize=8)
            
            leg = ax_spec.legend(loc='upper left', fontsize=9, framealpha=0.9)
            leg.get_frame().set_facecolor('#000000')
            leg.get_frame().set_edgecolor('#00ff00')
        else:
            # Spectrum
            freq = np.fft.fftfreq(len(waveform_signal), 1/fs)
            spectrum = np.abs(np.fft.fft(waveform_signal))
            spectrum_db = 20 * np.log10(spectrum / np.max(spectrum) + 1e-10)
            
            pos_mask = (freq >= 0) & (freq <= fs/4)
            ax_spec.plot(freq[pos_mask]/1e6, spectrum_db[pos_mask],
                        color='#ffff00', linewidth=1.5)
            ax_spec.set_ylim(-70, 5)
        
        ax_spec.grid(True, linestyle='-', linewidth=0.5, alpha=0.4, color='#003300')
        ax_spec.set_facecolor('#000000')
        
        ax_spec.set_xlabel('TIME (µs)', color='#00ff00', fontsize=10, family='Consolas', weight='bold')
        ax_spec.set_ylabel('FREQ (MHz)', color='#00ff00', fontsize=10, family='Consolas', weight='bold')
        ax_spec.set_title('SPECTROGRAM',
                         color='#00bfff', fontsize=11, weight='bold', family='Consolas')
        
        ax_spec.tick_params(colors='#00ff00', labelsize=9)
        for spine in ax_spec.spines.values():
            spine.set_color('#00ff00')
        
        self.canvas.draw()
    
    def _on_waveform_changed(self, waveform):
        """Handle waveform change."""
        self.sim.radar.waveform = waveform
        self.update_plots()
