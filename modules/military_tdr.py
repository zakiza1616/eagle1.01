"""
Eagle Lab - Military TDR Module
================================
Tactical tracker with nearest-neighbor gating logic.
"""

import numpy as np
from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QSlider, QFrame
from PyQt6.QtCore import Qt
from matplotlib.patches import Circle

from .military_base import MilitaryBaseModule
from ui.military_style import PLOT_COLORS_MILITARY
from simulation_core import get_simulation
import config as cfg


class MilitaryTDRPopup(MilitaryBaseModule):
    """Military TDR with tactical gating visualization."""
    
    def __init__(self, parent=None):
        super().__init__(
            "TDR Tracker",
            "Kalman Filter - Nearest Neighbor Association",
            parent
        )
    
    def setup_content(self):
        # Control panel
        control_frame = QFrame()
        control_frame.setObjectName("panel")
        control_layout = QHBoxLayout(control_frame)
        control_layout.setContentsMargins(15, 10, 15, 10)
        control_layout.setSpacing(30)
        
        # Gate control
        gate_col = QVBoxLayout()
        gate_title = QLabel("VALIDATION GATE")
        gate_title.setStyleSheet("color: #707070; font-size: 9px; font-weight: 600;")
        
        self.gate_value = QLabel(f"{self.sim.radar.gate_radius:.1f} km")
        self.gate_value.setObjectName("data_value")
        
        self.gate_slider = QSlider(Qt.Orientation.Horizontal)
        self.gate_slider.setRange(10, 100)
        self.gate_slider.setValue(int(self.sim.radar.gate_radius * 10))
        self.gate_slider.valueChanged.connect(self._on_gate_changed)
        self.gate_slider.setMinimumWidth(200)
        
        gate_col.addWidget(gate_title)
        gate_col.addWidget(self.gate_value)
        gate_col.addWidget(self.gate_slider)
        
        # Track status
        status_col = QVBoxLayout()
        
        self.pos_label = QLabel("POS: -- --")
        self.vel_label = QLabel("VEL: --")
        self.error_label = QLabel("ERR: --")
        self.assoc_label = QLabel("ASSOC: --")
        
        for lbl in [self.pos_label, self.vel_label, self.error_label, self.assoc_label]:
            lbl.setObjectName("data_value")
            lbl.setStyleSheet("color: #00bfff; font-size: 11px; font-family: 'Consolas', monospace;")
            status_col.addWidget(lbl)
        
        control_layout.addLayout(gate_col)
        control_layout.addLayout(status_col)
        control_layout.addStretch()
        
        self.content_layout.addWidget(control_frame)
        
        # Tactical plot
        plot_title = QLabel("TACTICAL VIEW (ZOOMED)")
        plot_title.setStyleSheet("""
            color: #b0b0b0;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin: 10px 0;
        """)
        self.content_layout.addWidget(plot_title)
        
        self.figure, self.canvas = self.create_oscilloscope_canvas(figsize=(11, 10))
        self.content_layout.addWidget(self.canvas, 1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update tactical tracker view."""
        self.figure.clear()
        
        ax = self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=0.1, right=0.95, top=0.92, bottom=0.1)
        
        # Dark grid background (military tactical map)
        ax.set_facecolor('#000000')
        
        pred_x = self.sim.radar.kalman_x
        pred_y = self.sim.radar.kalman_y
        
        true_x = self.sim.target.x
        true_y = self.sim.target.y
        
        # Auto-zoom based on scenario
        view_size = max(self.sim.radar.gate_radius * 3.5, 20)
        
        ax.set_xlim(pred_x - view_size, pred_x + view_size)
        ax.set_ylim(pred_y - view_size, pred_y + view_size)
        ax.set_aspect('equal')
        
        # Grid (dark green military style)
        ax.grid(True, linestyle='-', linewidth=0.5, alpha=0.4, color='#003300')
        
        # Validation gate (dashed yellow circle)
        gate = Circle((pred_x, pred_y), self.sim.radar.gate_radius,
                      fill=False, color='#ffff00', linewidth=2.5,
                      linestyle='--', label='VALIDATION GATE', zorder=5)
        ax.add_patch(gate)
        
        # Prediction (Blue X with velocity vector)
        ax.scatter(pred_x, pred_y, marker='x', s=500, c='#00bfff',
                  linewidths=4, zorder=20, label='PREDICTION')
        
        # Velocity vector
        vel_scale = 40
        ax.arrow(pred_x, pred_y,
                self.sim.radar.kalman_vx * vel_scale,
                self.sim.radar.kalman_vy * vel_scale,
                head_width=2, head_length=1.5, fc='#00bfff', ec='#00bfff',
                linewidth=2, zorder=19, alpha=0.7)
        
        # Generate measurements
        np.random.seed(int(self.sim.radar.sim_time * 10) % 1000)
        
        # True measurement (with noise)
        meas_noise = 1.2
        meas_x = true_x + np.random.randn() * meas_noise
        meas_y = true_y + np.random.randn() * meas_noise
        
        # False alarms
        n_false = np.random.randint(3, 7)
        false_x = pred_x + (np.random.rand(n_false) - 0.5) * view_size * 2
        false_y = pred_y + (np.random.rand(n_false) - 0.5) * view_size * 2
        
        all_meas_x = np.concatenate([[meas_x], false_x])
        all_meas_y = np.concatenate([[meas_y], false_y])
        
        # Gating logic (Nearest Neighbor with rejection)
        associated_found = False
        nearest_dist = np.inf
        nearest_idx = -1
        
        for i, (mx, my) in enumerate(zip(all_meas_x, all_meas_y)):
            dist = np.sqrt((mx - pred_x)**2 + (my - pred_y)**2)
            
            if dist <= self.sim.radar.gate_radius:
                # Inside gate - candidate for association
                if dist < nearest_dist:
                    nearest_dist = dist
                    nearest_idx = i
                    associated_found = True
                
                # Draw as potential (small green circle)
                ax.scatter(mx, my, marker='o', s=80, facecolors='none',
                          edgecolors='#00ff00', linewidths=2, zorder=15, alpha=0.5)
            else:
                # Outside gate - REJECTED (grey X)
                ax.scatter(mx, my, marker='x', s=100, c='#505050',
                          linewidths=2, zorder=10, label='CLUTTER/REJECTED' if i == len(all_meas_x)-1 else '')
        
        # Draw association to nearest valid measurement
        if associated_found:
            mx = all_meas_x[nearest_idx]
            my = all_meas_y[nearest_idx]
            
            # ASSOCIATED - Solid red dot
            ax.scatter(mx, my, marker='o', s=200, c='#ff3030',
                      edgecolors='#ffffff', linewidths=2, zorder=25,
                      label='ASSOCIATED')
            
            # Association line (green)
            ax.plot([pred_x, mx], [pred_y, my],
                   color='#00ff00', linewidth=3, linestyle='-', zorder=18)
            
            # Distance label
            mid_x = (pred_x + mx) / 2
            mid_y = (pred_y + my) / 2
            ax.text(mid_x, mid_y + 1.5, f'DIST: {nearest_dist*1000:.0f}m',
                   ha='center', fontsize=10, color='#00ff00', weight='bold',
                   family='Consolas',
                   bbox=dict(boxstyle='round,pad=0.4', facecolor='#000000',
                            edgecolor='#00ff00', linewidth=1.5))
            
            assoc_text = f"VALID ({nearest_dist*1000:.0f}m)"
        else:
            assoc_text = "NO VALID HIT"
        
        # True target (reference - semi-transparent)
        ax.scatter(true_x, true_y, marker='*', s=250, c='#ffff00',
                  alpha=0.4, zorder=12, label='TRUE TARGET')
        
        # Labels and legend
        ax.set_xlabel('East-West (km)', color='#00ff00', fontsize=10, family='Consolas')
        ax.set_ylabel('North-South (km)', color='#00ff00', fontsize=10, family='Consolas')
        ax.set_title('TDR TRACKER: Kalman Prediction & Gated Association',
                    color='#00bfff', fontsize=12, weight='bold', family='Consolas', pad=15)
        
        leg = ax.legend(loc='upper right', fontsize=9, framealpha=0.85)
        leg.get_frame().set_facecolor('#1a1a1a')
        leg.get_frame().set_edgecolor('#404040')
        
        # Axis styling
        ax.tick_params(colors='#00ff00', labelsize=9)
        for spine in ax.spines.values():
            spine.set_color('#00ff00')
            spine.set_linewidth(1.0)
        
        # Update status labels
        self.pos_label.setText(f"POS: {pred_x:6.1f}, {pred_y:6.1f} km")
        vel = np.sqrt(self.sim.radar.kalman_vx**2 + self.sim.radar.kalman_vy**2) * 1000
        self.vel_label.setText(f"VEL: {vel:5.0f} m/s")
        
        pred_error = np.sqrt((pred_x - true_x)**2 + (pred_y - true_y)**2)
        self.error_label.setText(f"ERR: {pred_error*1000:6.0f} m")
        self.assoc_label.setText(f"ASSOC: {assoc_text}")
        
        self.canvas.draw()
    
    def _on_gate_changed(self, value):
        """Handle gate radius change."""
        self.sim.radar.gate_radius = value / 10.0
        self.gate_value.setText(f"{self.sim.radar.gate_radius:.1f} km")
        self.update_plots()
