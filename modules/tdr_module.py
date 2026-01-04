"""
Eagle Lab - TDR Tracker Module
===============================
Kalman filter tracking with gating visualization.
"""

import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QSlider, QFrame
)
from PyQt6.QtCore import Qt

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.patches import Circle

from ui.styling import DARK_STYLE, PLOT_COLORS, configure_matplotlib_style
from ui.plotting_utils import setup_axis_style
from simulation_core import get_simulation
import config as cfg

configure_matplotlib_style()


class TDRPopup(QDialog):
    """TDR Tracker - Kalman filter with gating visualization."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Eagle Lab - TDR Tracker (Kalman Filter)")
        self.setMinimumSize(1000, 800)
        self.setStyleSheet(DARK_STYLE)
        
        self.sim = get_simulation()
        
        main_layout = QVBoxLayout(self)
        
        # Controls
        controls_frame = QFrame()
        controls_frame.setObjectName("top_bar")
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setContentsMargins(20, 10, 20, 10)
        
        # Track Status
        status_group = QGroupBox("Track Status")
        status_layout = QVBoxLayout(status_group)
        
        self.track_label = QLabel("Track: ACTIVE")
        self.track_label.setStyleSheet("color: #00ff88; font-size: 14px; font-weight: bold;")
        
        self.pos_label = QLabel()
        self.vel_label = QLabel()
        self.pred_error_label = QLabel()
        
        for lbl in [self.track_label, self.pos_label, self.vel_label, self.pred_error_label]:
            status_layout.addWidget(lbl)
        
        # Gate Control
        gate_group = QGroupBox("Validation Gate")
        gate_layout = QVBoxLayout(gate_group)
        
        self.gate_label = QLabel(f"Gate Radius: {self.sim.radar.gate_radius:.1f} km")
        self.gate_label.setStyleSheet("color: #00ff88;")
        
        self.gate_slider = QSlider(Qt.Orientation.Horizontal)
        self.gate_slider.setRange(10, 100)  # 1.0 to 10.0 km
        self.gate_slider.setValue(int(self.sim.radar.gate_radius * 10))
        self.gate_slider.valueChanged.connect(self._on_gate_changed)
        
        self.gate_info = QLabel("Larger gate = more false alarms\nSmaller gate = may miss target")
        self.gate_info.setStyleSheet("color: #888888; font-size: 10px;")
        
        gate_layout.addWidget(self.gate_label)
        gate_layout.addWidget(self.gate_slider)
        gate_layout.addWidget(self.gate_info)
        
        # Association Info
        assoc_group = QGroupBox("Association")
        assoc_layout = QVBoxLayout(assoc_group)
        
        self.assoc_label = QLabel()
        self.assoc_label.setStyleSheet("color: #00ff88;")
        
        self.dist_label = QLabel()
        self.dist_label.setStyleSheet("color: #00ff88;")
        
        assoc_layout.addWidget(self.assoc_label)
        assoc_layout.addWidget(self.dist_label)
        
        controls_layout.addWidget(status_group)
        controls_layout.addWidget(gate_group)
        controls_layout.addWidget(assoc_group)
        controls_layout.addStretch()
        
        main_layout.addWidget(controls_frame)
        
        # Plot
        self.figure = Figure(figsize=(11, 9), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, stretch=1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update tracking visualization."""
        self.figure.clear()
        
        ax = self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=0.1, right=0.95, top=0.92, bottom=0.1)
        
        # Get prediction and measurement positions
        pred_x = self.sim.radar.kalman_x
        pred_y = self.sim.radar.kalman_y
        
        true_x = self.sim.target.x
        true_y = self.sim.target.y
        
        # View centered on prediction with buffer
        target_range = self.sim.target.range_km
        view_size = max(self.sim.radar.gate_radius * 4, 20, min(150, target_range * 0.5 + 30))
        
        ax.set_xlim(pred_x - view_size, pred_x + view_size)
        ax.set_ylim(pred_y - view_size, pred_y + view_size)
        ax.set_aspect('equal')
        
        # Draw grid
        ax.grid(True, linestyle='--', alpha=0.5, color='#cccccc')
        
        # Draw validation gate (Yellow dashed circle)
        gate = Circle((pred_x, pred_y), self.sim.radar.gate_radius,
                      fill=False, color='#FFD700', linewidth=3, linestyle='--',
                      label='Validation Gate')
        ax.add_patch(gate)
        
        # Draw prediction (Blue X)
        ax.scatter(pred_x, pred_y, marker='x', s=400, c=PLOT_COLORS['blue'],
                  linewidths=4, zorder=10, label='Prediction (Kalman)')
        
        # Draw velocity vector
        vel_scale = 30
        ax.arrow(pred_x, pred_y,
                self.sim.radar.kalman_vx * vel_scale,
                self.sim.radar.kalman_vy * vel_scale,
                head_width=1.5, head_length=1, fc=PLOT_COLORS['cyan'], 
                ec=PLOT_COLORS['cyan'], linewidth=2, zorder=9)
        
        # Generate measurements (true target with noise + false alarms)
        np.random.seed(int(self.sim.radar.sim_time * 10) % 1000)
        
        # True measurement (target + measurement noise)
        meas_noise = 1.5  # km measurement noise std
        meas_x = true_x + np.random.randn() * meas_noise
        meas_y = true_y + np.random.randn() * meas_noise
        
        # False alarms (random positions near the scene)
        n_false = np.random.randint(2, 5)
        false_x = pred_x + (np.random.rand(n_false) - 0.5) * view_size * 1.8
        false_y = pred_y + (np.random.rand(n_false) - 0.5) * view_size * 1.8
        
        # Combine all measurements
        all_meas_x = np.concatenate([[meas_x], false_x])
        all_meas_y = np.concatenate([[meas_y], false_y])
        
        # Plot all measurements as red dots
        ax.scatter(all_meas_x, all_meas_y, marker='o', s=120, c=PLOT_COLORS['red'],
                  zorder=8, label='Measurements')
        
        # Check which measurements are inside gate and find nearest
        valid_measurements = []
        for i, (mx, my) in enumerate(zip(all_meas_x, all_meas_y)):
            dist = np.sqrt((mx - pred_x)**2 + (my - pred_y)**2)
            if dist <= self.sim.radar.gate_radius:
                valid_measurements.append((mx, my, dist, i))
                # Highlight valid measurement with green circle
                ax.scatter(mx, my, marker='o', s=200, facecolors='none',
                          edgecolors=PLOT_COLORS['green'], linewidths=3, zorder=9)
        
        # Associate with nearest valid measurement
        if valid_measurements:
            # Sort by distance
            valid_measurements.sort(key=lambda x: x[2])
            nearest = valid_measurements[0]
            mx, my, dist, idx = nearest
            
            # Draw association line (yellow)
            ax.plot([pred_x, mx], [pred_y, my], color='#FFD700', linewidth=3,
                   linestyle='-', zorder=7, label='Association')
            
            # Annotation
            mid_x = (pred_x + mx) / 2
            mid_y = (pred_y + my) / 2
            ax.text(mid_x, mid_y + 1.5, f'Dist: {dist*1000:.0f}m',
                   ha='center', fontsize=11, fontweight='bold', color='#008800',
                   bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            
            self.assoc_label.setText("Association: ✓ VALID")
            self.assoc_label.setStyleSheet("color: #00aa00; font-weight: bold;")
            self.dist_label.setText(f"Distance: {dist*1000:.0f} m")
        else:
            self.assoc_label.setText("Association: ✗ NO VALID HIT")
            self.assoc_label.setStyleSheet("color: #ff4444; font-weight: bold;")
            self.dist_label.setText("Distance: N/A")
        
        # Draw true target position (for reference, semi-transparent)
        ax.scatter(true_x, true_y, marker='*', s=200, c=PLOT_COLORS['green'],
                  alpha=0.5, zorder=5, label='True Target')
        
        # Legend
        ax.legend(loc='upper right', fontsize=10)
        
        # Title and labels
        setup_axis_style(ax,
                        'TDR Tracker: Kalman Prediction & Gated Association (Zoomed View)',
                        'East-West (km)', 'North-South (km)')
        
        # Update info labels
        self.pos_label.setText(f"Predicted Pos: ({pred_x:.1f}, {pred_y:.1f}) km")
        self.pos_label.setStyleSheet("color: #00ff88;")
        
        vel = np.sqrt(self.sim.radar.kalman_vx**2 + self.sim.radar.kalman_vy**2) * 1000
        self.vel_label.setText(f"Est. Velocity: {vel:.0f} m/s")
        self.vel_label.setStyleSheet("color: #00ff88;")
        
        pred_error = np.sqrt((pred_x - true_x)**2 + (pred_y - true_y)**2)
        self.pred_error_label.setText(f"Prediction Error: {pred_error*1000:.0f} m")
        self.pred_error_label.setStyleSheet("color: #00ff88;")
        
        self.canvas.draw()
    
    def _on_gate_changed(self, value):
        self.sim.radar.gate_radius = value / 10.0
        self.gate_label.setText(f"Gate Radius: {self.sim.radar.gate_radius:.1f} km")
        self.update_plots()

