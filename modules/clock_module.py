"""
Eagle Lab - Clock & Sync Module (Modern)
=========================================
Professional timing diagram analyzer.
"""

import numpy as np
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QSlider, QComboBox, QFrame
)
from PyQt6.QtCore import Qt

from .base_module import ModernBaseModule
from ui.plotting_utils import setup_axis_style, annotate_region, PLOT_COLORS_MODERN
import config as cfg


class ClockPopup(ModernBaseModule):
    """Modern Clock & Sync Analyzer."""
    
    def __init__(self, parent=None):
        super().__init__(
            "Clock & Sync",
            "Pulse Repetition Frequency & Timing Control",
            parent
        )
    
    def setup_content(self):
        # Controls Section
        controls_container = QFrame()
        controls_container.setObjectName("card")
        controls_layout = QGridLayout(controls_container)
        controls_layout.setContentsMargins(20, 20, 20, 20)
        controls_layout.setSpacing(20)
        
        # PRF Control
        prf_section = QVBoxLayout()
        prf_title = QLabel("PULSE REPETITION FREQUENCY")
        prf_title.setStyleSheet("color: #64748b; font-weight: 700; font-size: 11px; margin-bottom: 8px;")
        
        self.prf_value = self.create_metric_label(f"{self.sim.radar.prf:.0f} Hz", is_value=True)
        self.prf_value.setMinimumWidth(120)
        
        self.prf_slider = QSlider(Qt.Orientation.Horizontal)
        self.prf_slider.setRange(int(cfg.PRF_MIN), int(cfg.PRF_MAX))
        self.prf_slider.setValue(int(self.sim.radar.prf))
        self.prf_slider.valueChanged.connect(self._on_prf_changed)
        self.prf_slider.setMinimumWidth(250)
        
        prf_section.addWidget(prf_title)
        prf_section.addWidget(self.prf_value)
        prf_section.addWidget(self.prf_slider)
        
        # Mode Control
        mode_section = QVBoxLayout()
        mode_title = QLabel("PULSE MODE")
        mode_title.setStyleSheet("color: #64748b; font-weight: 700; font-size: 11px; margin-bottom: 8px;")
        
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Fixed", "Interleaved"])
        self.mode_combo.setCurrentText(self.sim.radar.mode)
        self.mode_combo.currentTextChanged.connect(self._on_mode_changed)
        self.mode_combo.setMinimumWidth(150)
        
        mode_section.addWidget(mode_title)
        mode_section.addWidget(self.mode_combo)
        mode_section.addStretch()
        
        # Calculations Display
        calc_section = QVBoxLayout()
        calc_title = QLabel("CALCULATED PARAMETERS")
        calc_title.setStyleSheet("color: #64748b; font-weight: 700; font-size: 11px; margin-bottom: 8px;")
        
        self.rmax_label = self.create_metric_label("", is_value=True)
        self.pri_label = self.create_metric_label("", is_value=True)
        self._update_calculations()
        
        calc_section.addWidget(calc_title)
        calc_section.addWidget(self.rmax_label)
        calc_section.addWidget(self.pri_label)
        calc_section.addStretch()
        
        controls_layout.addLayout(prf_section, 0, 0)
        controls_layout.addLayout(mode_section, 0, 1)
        controls_layout.addLayout(calc_section, 0, 2)
        
        self.content_layout.addWidget(controls_container)
        
        # Plot Section
        plot_title = QLabel("TIMING DIAGRAM")
        plot_title.setStyleSheet("color: #64748b; font-weight: 700; font-size: 11px; margin: 10px 0;")
        self.content_layout.addWidget(plot_title)
        
        self.figure, self.canvas = self.create_plot_canvas(figsize=(14, 9))
        self.content_layout.addWidget(self.canvas, stretch=1)
        
        self._setup_plots()
        self.update_plots()
    
    def _setup_plots(self):
        """Setup timing diagram axes."""
        self.figure.clear()
        
        gs = self.figure.add_gridspec(3, 1, hspace=0.35, left=0.08, right=0.96, top=0.94, bottom=0.08)
        self.ax_trigger = self.figure.add_subplot(gs[0])
        self.ax_tx = self.figure.add_subplot(gs[1], sharex=self.ax_trigger)
        self.ax_rx = self.figure.add_subplot(gs[2], sharex=self.ax_trigger)
    
    def update_plots(self):
        """Update timing diagrams."""
        for ax in [self.ax_trigger, self.ax_tx, self.ax_rx]:
            ax.clear()
        
        pri_ms = self.sim.radar.pri * 1000
        n_pulses = 4
        t_max = n_pulses * pri_ms
        t = np.linspace(0, t_max, 10000)
        
        tau_long_ms = cfg.TAU_LONG * 1000
        tau_short_ms = cfg.TAU_SHORT * 1000
        
        trigger_times = np.arange(0, t_max, pri_ms)
        
        # Trigger signal
        trigger = np.zeros_like(t)
        for tt in trigger_times:
            idx = np.argmin(np.abs(t - tt))
            if idx < len(trigger) - 10:
                trigger[idx:idx+10] = 1
        
        # Tx Gate
        tx_gate = np.zeros_like(t)
        for i, tt in enumerate(trigger_times):
            tau = tau_long_ms if (self.sim.radar.mode == "Fixed" or i % 2 == 0) else tau_short_ms
            mask = (t >= tt) & (t < tt + tau)
            tx_gate[mask] = 1
        
        # Rx Strobe
        rx_strobe = 1 - tx_gate
        
        # Plot with modern colors
        self.ax_trigger.step(t, trigger, where='post', color=PLOT_COLORS_MODERN['primary'], linewidth=2.5)
        setup_axis_style(self.ax_trigger, 'Trigger Pulses (CPI Start)', '', 'TRIGGER')
        self.ax_trigger.set_ylim(-0.2, 1.6)
        self.ax_trigger.set_yticks([0, 1])
        self.ax_trigger.set_yticklabels(['LOW', 'HIGH'])
        
        # PRI annotation
        if len(trigger_times) >= 2:
            annotate_region(self.ax_trigger, trigger_times[0], trigger_times[1], 1.35, 
                          f'PRI = {pri_ms:.2f} ms', 'accent')
        
        # Tx Gate
        self.ax_tx.step(t, tx_gate, where='post', color=PLOT_COLORS_MODERN['danger'], linewidth=2.5)
        self.ax_tx.fill_between(t, 0, tx_gate, alpha=0.15, color=PLOT_COLORS_MODERN['danger'], step='post')
        setup_axis_style(self.ax_tx, 'Transmit Gate (High Power Active)', '', 'Tx GATE')
        self.ax_tx.set_ylim(-0.2, 1.7)
        self.ax_tx.set_yticks([0, 1])
        self.ax_tx.set_yticklabels(['OFF', 'ON'])
        
        # Pulse annotations
        for i, tt in enumerate(trigger_times[:2]):
            tau = tau_long_ms if (self.sim.radar.mode == "Fixed" or i % 2 == 0) else tau_short_ms
            label = 'τ_long' if i % 2 == 0 or self.sim.radar.mode == "Fixed" else 'τ_short'
            self.ax_tx.text(tt + tau/2, 1.3, label, ha='center', 
                          color=PLOT_COLORS_MODERN['cyan'], fontsize=11, fontweight='bold',
                          bbox=dict(boxstyle='round,pad=0.4', facecolor='white', 
                                   edgecolor=PLOT_COLORS_MODERN['cyan'], alpha=0.9))
        
        # Rx Strobe
        self.ax_rx.step(t, rx_strobe, where='post', color=PLOT_COLORS_MODERN['success'], linewidth=2.5)
        self.ax_rx.fill_between(t, 0, rx_strobe, alpha=0.15, color=PLOT_COLORS_MODERN['success'], step='post')
        
        # Blind zones
        blind = tx_gate > 0.5
        self.ax_rx.fill_between(t, 0, 1, where=blind, alpha=0.25, 
                               color=PLOT_COLORS_MODERN['danger'], step='post', label='Blind Zone')
        
        # Labels
        for tt in trigger_times[:2]:
            self.ax_rx.text(tt + tau_long_ms/2, 0.5, 'BLIND\nZONE', 
                          ha='center', va='center', color=PLOT_COLORS_MODERN['danger'],
                          fontsize=10, fontweight='bold')
        
        setup_axis_style(self.ax_rx, 'Receive Strobe (Listening Window)', 
                        'Time (ms)', 'Rx STROBE', legend=True)
        self.ax_rx.set_ylim(-0.2, 1.3)
        self.ax_rx.set_yticks([0, 1])
        self.ax_rx.set_yticklabels(['OFF', 'ON'])
        
        self.canvas.draw()
    
    def _on_prf_changed(self, value):
        """Handle PRF slider change."""
        self.sim.radar.prf = float(value)
        self.prf_value.setText(f"{value} Hz")
        self._update_calculations()
        self.update_plots()
    
    def _on_mode_changed(self, mode):
        """Handle mode change."""
        self.sim.radar.mode = mode
        self.update_plots()
    
    def _update_calculations(self):
        """Update calculated parameters."""
        self.rmax_label.setText(f"R_max = {self.sim.radar.r_max:.1f} km")
        self.pri_label.setText(f"PRI = {self.sim.radar.pri*1000:.3f} ms")
