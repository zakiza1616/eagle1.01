"""
Eagle Lab - TSR Processor Module
=================================
Signal processing with MTI and CFAR detection.
"""

import time
import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QSlider, QCheckBox, QFrame
)
from PyQt6.QtCore import Qt
from scipy.ndimage import uniform_filter1d

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from ui.styling import DARK_STYLE, PLOT_COLORS, configure_matplotlib_style
from ui.plotting_utils import setup_axis_style, add_arrow_annotation
from simulation_core import get_simulation
import config as cfg

configure_matplotlib_style()


class TSRPopup(QDialog):
    """TSR Processor - MTI filtering and CFAR detection."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Eagle Lab - TSR Processor (MTI & CFAR)")
        self.setMinimumSize(1100, 800)
        self.setStyleSheet(DARK_STYLE)
        
        self.sim = get_simulation()
        self.n_samples = 800
        self.heat_depth = 60
        self.heat_buffer = np.zeros((self.heat_depth, self.n_samples))
        self.last_draw = 0.0
        self.min_interval = 0.15  # seconds between redraws
        
        main_layout = QVBoxLayout(self)
        
        # Controls
        controls_frame = QFrame()
        controls_frame.setObjectName("top_bar")
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setContentsMargins(20, 10, 20, 10)
        
        # MTI Control
        mti_group = QGroupBox("MTI Filter")
        mti_layout = QVBoxLayout(mti_group)
        
        self.mti_check = QCheckBox("MTI Enabled (Suppress Clutter)")
        self.mti_check.setChecked(self.sim.radar.mti_enabled)
        self.mti_check.stateChanged.connect(self._on_mti_changed)
        
        self.mti_info = QLabel("2-Pulse Canceller:\nRemoves stationary targets")
        self.mti_info.setStyleSheet("color: #888888; font-size: 10px;")
        
        mti_layout.addWidget(self.mti_check)
        mti_layout.addWidget(self.mti_info)
        
        # CFAR Control
        cfar_group = QGroupBox("CFAR Detector")
        cfar_layout = QVBoxLayout(cfar_group)
        
        self.cfar_label = QLabel(f"Threshold: {self.sim.radar.cfar_threshold:.1f} dB")
        self.cfar_label.setStyleSheet("color: #00ff88; font-size: 12px;")
        
        self.cfar_slider = QSlider(Qt.Orientation.Horizontal)
        self.cfar_slider.setRange(0, 100)  # Log-like mapping 0..100 -> 5..20 dB
        init_cfar_pos = self._cfar_to_slider(self.sim.radar.cfar_threshold)
        self.cfar_slider.setValue(init_cfar_pos)
        self.cfar_slider.valueChanged.connect(self._on_cfar_changed)
        
        self.cfar_info = QLabel(f"Guard: {cfg.CFAR_GUARD_CELLS} | Ref: {cfg.CFAR_REF_CELLS} cells")
        self.cfar_info.setStyleSheet("color: #888888; font-size: 10px;")
        
        cfar_layout.addWidget(self.cfar_label)
        cfar_layout.addWidget(self.cfar_slider)
        cfar_layout.addWidget(self.cfar_info)
        
        # Detection Info
        det_group = QGroupBox("Detections")
        det_layout = QVBoxLayout(det_group)
        
        self.det_count_label = QLabel("Detections: 0")
        self.det_count_label.setStyleSheet("color: #00ff88; font-size: 14px;")
        
        det_layout.addWidget(self.det_count_label)
        
        controls_layout.addWidget(mti_group)
        controls_layout.addWidget(cfar_group)
        controls_layout.addWidget(det_group)
        controls_layout.addStretch()
        
        main_layout.addWidget(controls_frame)
        
        # Plot
        self.figure = Figure(figsize=(13, 9), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, stretch=1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update signal processing visualization."""
        if time.time() - self.last_draw < self.min_interval:
            return
        self.figure.clear()
        
        gs = self.figure.add_gridspec(3, 1, hspace=0.3,
                                       left=0.08, right=0.95, top=0.93, bottom=0.08,
                                       height_ratios=[1, 1, 1])
        ax_raw = self.figure.add_subplot(gs[0])
        ax_proc = self.figure.add_subplot(gs[1])
        ax_heat = self.figure.add_subplot(gs[2])
        
        # Generate range profile
        n_samples = self.n_samples
        r_max = self.sim.radar.r_max
        ranges = np.linspace(0, r_max, n_samples)
        
        # Generate components
        np.random.seed(42)  # Consistent noise pattern
        noise = np.random.randn(n_samples) * 0.3
        
        # Main bang (transmitter leakage at range 0)
        main_bang = 5 * np.exp(-(ranges / 8)**2)
        
        # Clutter (stationary targets - mountains around 150-180 km)
        clutter = 2.0 * np.exp(-((ranges - 160) / 25)**2)
        clutter += 1.2 * np.exp(-((ranges - 50) / 15)**2)
        clutter += 0.8 * np.exp(-((ranges - 220) / 20)**2)
        
        # Moving target (from simulation)
        target_range = self.sim.target.range_km
        target_amplitude = 1.8  # Moving target return
        target_signal = target_amplitude * np.exp(-((ranges - target_range) / 4)**2)
        
        # Raw signal (before processing)
        raw_signal = main_bang + clutter + target_signal + noise
        
        # Matched filter (pulse compression) - simple moving average as proxy
        matched_filter = uniform_filter1d(raw_signal, size=15)
        matched_filter = matched_filter / np.max(matched_filter) * np.max(raw_signal)
        
        # MTI processing
        if self.sim.radar.mti_enabled:
            # MTI cancels stationary targets (main bang + clutter)
            mti_output = matched_filter.copy()
            # Subtract the static component estimate
            static_estimate = uniform_filter1d(main_bang + clutter, size=30)
            mti_output = mti_output - 0.92 * static_estimate
            mti_output = np.maximum(mti_output, noise * 0.3)
        else:
            mti_output = matched_filter
        
        # CFAR threshold calculation
        # Cell-averaging CFAR
        threshold_linear = 10 ** (self.sim.radar.cfar_threshold / 20)
        
        cfar_threshold = np.zeros_like(mti_output)
        half_window = cfg.CFAR_REF_CELLS
        
        for i in range(half_window, len(mti_output) - half_window):
            # Leading and lagging reference cells (exclude guard cells)
            lead_start = max(0, i - half_window - cfg.CFAR_GUARD_CELLS)
            lead_end = i - cfg.CFAR_GUARD_CELLS
            lag_start = i + cfg.CFAR_GUARD_CELLS + 1
            lag_end = min(len(mti_output), i + half_window + cfg.CFAR_GUARD_CELLS + 1)
            
            ref_cells = np.concatenate([mti_output[lead_start:lead_end], 
                                       mti_output[lag_start:lag_end]])
            if len(ref_cells) > 0:
                cfar_threshold[i] = np.mean(np.abs(ref_cells)) * threshold_linear
        
        # Extend threshold to edges
        cfar_threshold[:half_window] = cfar_threshold[half_window]
        cfar_threshold[-half_window:] = cfar_threshold[-half_window-1]
        
        # Detect crossings
        detections = mti_output > cfar_threshold
        detection_ranges = ranges[detections]
        detection_values = mti_output[detections]
        
        # === Plot Raw Signal ===
        ax_raw.plot(ranges, raw_signal, color='#aaddff', linewidth=1, alpha=0.7, 
                   label='Raw Signal (Noisy)')
        ax_raw.plot(ranges, matched_filter, color=PLOT_COLORS['blue'], linewidth=2, 
                   label='Matched Filter Output')
        
        # Annotations
        add_arrow_annotation(ax_raw, (5, main_bang[5]), (40, 4.5),
                           'MAIN BANG\n(Tx Leakage)', 'red')
        
        add_arrow_annotation(ax_raw, (160, clutter[int(160/r_max*n_samples)]), (190, 2.5),
                           'CLUTTER\n(Mountains)', 'orange')
        
        if target_range < r_max:
            target_idx = int(target_range / r_max * n_samples)
            snr = 10 * np.log10(target_amplitude**2 / 0.3**2)
            add_arrow_annotation(ax_raw, 
                               (target_range, target_signal[target_idx]), 
                               (target_range + 40, 2.2),
                               f'MOVING TARGET\nSNR: {snr:.0f} dB', 'green')
        
        setup_axis_style(ax_raw, 'Raw Signal: Before MTI Processing',
                        '', 'Amplitude (V)', legend=True)
        ax_raw.set_xlim(0, r_max)
        ax_raw.set_ylim(-1, 6)
        
        # === Plot Processed Signal ===
        ax_proc.plot(ranges, mti_output, color=PLOT_COLORS['blue'], linewidth=2, 
                    label='MTI Output' if self.sim.radar.mti_enabled else 'Matched Filter')
        ax_proc.plot(ranges, cfar_threshold, color=PLOT_COLORS['red'], linewidth=2, 
                    linestyle='--', label='CFAR Threshold')
        
        # Plot detections
        if len(detection_ranges) > 0:
            ax_proc.scatter(detection_ranges, detection_values, 
                           c=PLOT_COLORS['red'], marker='x', s=150, linewidths=3,
                           label='Detections', zorder=10)
        
        mti_status = "MTI ON (Clutter Suppressed)" if self.sim.radar.mti_enabled else "MTI OFF"
        setup_axis_style(ax_proc, f'Processed Signal: {mti_status}',
                        'Range (km)', 'Amplitude (V)', legend=True)
        ax_proc.set_xlim(0, r_max)
        
        # === CFAR HEATMAP (time vs range) ===
        # Roll buffer and insert latest MTI output
        if self.heat_buffer.shape[1] != n_samples:
            self.heat_buffer = np.zeros((self.heat_depth, n_samples))
        self.heat_buffer = np.roll(self.heat_buffer, -1, axis=0)
        self.heat_buffer[-1, :] = mti_output

        extent = [0, r_max, 0, self.heat_depth * cfg.SIM_DT]
        im = ax_heat.imshow(self.heat_buffer, aspect='auto', origin='lower',
                           extent=extent, cmap='turbo')
        self.figure.colorbar(im, ax=ax_heat, shrink=0.85, label='MTI Power')
        setup_axis_style(ax_heat, 'CFAR Heatmap (Recent History)', 'Range (km)', 'Time History (s)')

        # Update detection count
        self.det_count_label.setText(f"Detections: {len(detection_ranges)}")
        
        self.canvas.draw()
        self.last_draw = time.time()
    
    def _on_mti_changed(self, state):
        self.sim.radar.mti_enabled = state == Qt.CheckState.Checked.value
        self.update_plots()
    
    def _on_cfar_changed(self, value):
        cfar = self._slider_to_cfar(value)
        self.sim.radar.cfar_threshold = cfar
        self.cfar_label.setText(f"Threshold: {cfar:.1f} dB")
        self.update_plots()

    def _slider_to_cfar(self, slider_val: int) -> float:
        """Map slider 0..100 to CFAR threshold 5..20 dB (log-like)."""
        ratio = slider_val / 100.0
        return 5.0 * (20.0 / 5.0) ** ratio

    def _cfar_to_slider(self, cfar_db: float) -> int:
        """Inverse mapping CFAR dB -> slider position."""
        cfar_db = min(max(cfar_db, 5.0), 20.0)
        return int(100 * (np.log(cfar_db / 5.0) / np.log(20.0 / 5.0)))

