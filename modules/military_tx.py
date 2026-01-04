"""
Eagle Lab - Military TX Module
===============================
Oscilloscope-style transmitter monitor.
"""

import numpy as np
from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QFrame

from .military_base import MilitaryBaseModule
from ui.military_style import PLOT_COLORS_MILITARY
from simulation_core import get_simulation
import config as cfg


class MilitaryTXPopup(MilitaryBaseModule):
    """Military-standard TX oscilloscope."""
    
    def __init__(self, parent=None):
        super().__init__(
            "TX Monitor",
            "High Power Amplifier - Oscilloscope View",
            parent
        )
    
    def setup_content(self):
        # Info panel
        info_frame = QFrame()
        info_frame.setObjectName("panel")
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(15, 10, 15, 10)
        info_layout.setSpacing(30)
        
        params = [
            ("POWER", f"{cfg.TX_POWER/1000:.0f} kW"),
            ("FREQ", f"{cfg.FC/1e9:.1f} GHz"),
            ("MODE", self.sim.radar.mode.upper()),
            ("PRF", f"{self.sim.radar.prf:.0f} Hz"),
        ]
        
        self.param_labels = {}
        
        for label, value in params:
            col = QVBoxLayout()
            
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #707070; font-size: 9px; font-weight: 600;")
            
            val = QLabel(value)
            val.setObjectName("data_value")
            val.setStyleSheet("color: #ffa500; font-size: 12px; font-family: 'Consolas', monospace; font-weight: 700;")
            
            col.addWidget(lbl)
            col.addWidget(val)
            
            self.param_labels[label] = val
            info_layout.addLayout(col)
        
        info_layout.addStretch()
        
        self.content_layout.addWidget(info_frame)
        
        # Oscilloscope display
        scope_title = QLabel("OSCILLOSCOPE: HIGH POWER RF SIGNAL")
        scope_title.setStyleSheet("""
            color: #b0b0b0;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin: 10px 0;
        """)
        self.content_layout.addWidget(scope_title)
        
        self.figure, self.canvas = self.create_oscilloscope_canvas(figsize=(14, 9))
        self.content_layout.addWidget(self.canvas, 1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update oscilloscope display with carrier waves."""
        self.figure.clear()
        
        gs = self.figure.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.25,
                                       left=0.08, right=0.96, top=0.92, bottom=0.08)
        ax_main = self.figure.add_subplot(gs[0])
        ax_zoom = self.figure.add_subplot(gs[1])
        
        # Generate pulses
        pri = self.sim.radar.pri
        n_pulses = 3
        t_total = n_pulses * pri
        
        # High sampling for carrier visibility
        f_carrier = cfg.VISUAL_CARRIER_FREQ
        samples_per_cycle = 20
        fs = f_carrier * samples_per_cycle
        n_samples = min(int(t_total * fs), 300000)
        
        t = np.linspace(0, t_total, n_samples)
        
        amplitude = np.sqrt(cfg.TX_POWER)
        tx_signal = np.zeros_like(t)
        envelope = np.zeros_like(t)
        
        for i in range(n_pulses):
            t_start = i * pri
            tau = cfg.TAU_LONG if (self.sim.radar.mode == "Fixed" or i % 2 == 0) else cfg.TAU_SHORT
            
            mask = (t >= t_start) & (t < t_start + tau)
            t_local = t[mask] - t_start
            
            # Carrier with chirp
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
        
        # Main view
        t_ms = t * 1000
        
        # Yellow trace (military oscilloscope standard)
        ax_main.plot(t_ms, tx_signal, color='#ffff00', linewidth=0.4, alpha=0.9)
        ax_main.plot(t_ms, envelope, color='#ff3030', linewidth=2, label='ENVELOPE')
        ax_main.plot(t_ms, -envelope, color='#ff3030', linewidth=2)
        
        # Green grid (oscilloscope)
        ax_main.grid(True, linestyle='-', linewidth=0.5, alpha=0.4, color='#003300')
        ax_main.set_facecolor('#000000')
        
        ax_main.set_xlabel('TIME (ms)', color='#00ff00', fontsize=10, family='Consolas', weight='bold')
        ax_main.set_ylabel('AMPLITUDE (V)', color='#00ff00', fontsize=10, family='Consolas', weight='bold')
        ax_main.set_title(f'TX OSCILLOSCOPE: {cfg.TX_POWER/1000:.0f} kW PEAK | {self.sim.radar.waveform}',
                         color='#00bfff', fontsize=12, weight='bold', family='Consolas', pad=10)
        
        leg = ax_main.legend(loc='upper right', fontsize=9, framealpha=0.9)
        leg.get_frame().set_facecolor('#1a1a1a')
        leg.get_frame().set_edgecolor('#00ff00')
        
        ax_main.tick_params(colors='#00ff00', labelsize=9)
        for spine in ax_main.spines.values():
            spine.set_color('#00ff00')
        
        ax_main.set_xlim(0, t_total * 1000)
        ax_main.set_ylim(-amplitude * 1.3, amplitude * 1.3)
        
        # Zoomed carrier detail
        zoom_duration = min(cfg.TAU_LONG * 0.05, 5e-6)
        mask_zoom = (t >= 0) & (t < zoom_duration)
        t_zoom_us = t[mask_zoom] * 1e6
        
        if len(t_zoom_us) > 10:
            ax_zoom.plot(t_zoom_us, tx_signal[mask_zoom], color='#ffff00', linewidth=1.2)
            ax_zoom.axhline(y=0, color='#003300', linestyle='-', linewidth=0.8)
            
            ax_zoom.grid(True, linestyle='-', linewidth=0.5, alpha=0.4, color='#003300')
            ax_zoom.set_facecolor('#000000')
            
            ax_zoom.set_xlabel('TIME (µs)', color='#00ff00', fontsize=9, family='Consolas')
            ax_zoom.set_ylabel('AMPL (V)', color='#00ff00', fontsize=9, family='Consolas')
            ax_zoom.set_title(f'CARRIER DETAIL: {f_carrier/1e6:.0f} MHz',
                             color='#00bfff', fontsize=10, family='Consolas')
            
            ax_zoom.tick_params(colors='#00ff00', labelsize=8)
            for spine in ax_zoom.spines.values():
                spine.set_color('#00ff00')
        
        # Update info
        self.param_labels["MODE"].setText(self.sim.radar.mode.upper())
        self.param_labels["PRF"].setText(f"{self.sim.radar.prf:.0f} Hz")
        
        self.canvas.draw()

