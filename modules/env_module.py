"""
Eagle Lab - Antenna & Environment Module
=========================================
Tactical map with rotating beam, Figure-8 target, and RCS plot.
"""

import numpy as np
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QFrame
)

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.patches import Wedge, Circle, RegularPolygon, FancyArrowPatch

from ui.styling import DARK_STYLE, PLOT_COLORS, configure_matplotlib_style
from ui.plotting_utils import setup_axis_style
from simulation_core import get_simulation
import config as cfg

configure_matplotlib_style()


class EnvPopup(QDialog):
    """Antenna & Environment - Tactical map with rotating beam."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Eagle Lab - Antenna & Environment (Tactical Map)")
        self.setMinimumSize(1000, 850)
        self.setStyleSheet(DARK_STYLE)
        
        self.sim = get_simulation()
        
        main_layout = QVBoxLayout(self)
        
        # Controls/Info
        controls_frame = QFrame()
        controls_frame.setObjectName("top_bar")
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setContentsMargins(20, 10, 20, 10)
        
        # Antenna Status
        ant_group = QGroupBox("Antenna Status")
        ant_layout = QVBoxLayout(ant_group)
        
        self.az_label = QLabel()
        self.rpm_label = QLabel(f"Rotation: {cfg.ANTENNA_RPM:.0f} RPM ({cfg.ANTENNA_ROTATION_PERIOD:.0f}s/rev)")
        self.beam_label = QLabel(f"Beam Width: {cfg.BEAM_WIDTH:.1f}°")
        
        for lbl in [self.az_label, self.rpm_label, self.beam_label]:
            lbl.setStyleSheet("color: #00ff88;")
            ant_layout.addWidget(lbl)
        
        # Target Info
        target_group = QGroupBox("Target Information")
        target_layout = QVBoxLayout(target_group)
        
        self.range_label = QLabel()
        self.target_az_label = QLabel()
        self.velocity_label = QLabel()
        self.rcs_label = QLabel()
        self.illuminated_label = QLabel()
        
        for lbl in [self.range_label, self.target_az_label, self.velocity_label, 
                   self.rcs_label, self.illuminated_label]:
            lbl.setStyleSheet("color: #00ff88;")
            target_layout.addWidget(lbl)
        
        controls_layout.addWidget(ant_group)
        controls_layout.addWidget(target_group)
        controls_layout.addStretch()
        
        main_layout.addWidget(controls_frame)
        
        # Plot
        self.figure = Figure(figsize=(12, 10), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, stretch=1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update tactical map and RCS plot."""
        self.figure.clear()
        self._update_labels()
        
        gs = self.figure.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.25,
                                       left=0.08, right=0.95, top=0.95, bottom=0.08)
        ax_map = self.figure.add_subplot(gs[0])
        ax_rcs = self.figure.add_subplot(gs[1])
        
        # === TACTICAL MAP ===
        r_max = min(cfg.MAX_DISPLAY_RANGE, self.sim.radar.r_max)
        # Auto-zoom based on target distance (keep comfortable margins)
        dynamic_span = max(120, min(r_max, self.sim.target.range_km * 1.4 + 60))

        ax_map.set_xlim(-dynamic_span, dynamic_span)
        ax_map.set_ylim(-dynamic_span * 0.2, dynamic_span)
        ax_map.set_aspect('equal')
        ax_map.set_facecolor('#f5f5f5')
        
        # Range rings
        for r in [100, 200, 300, 400]:
            if r <= r_max:
                circle = Circle((0, 0), r, fill=False, color='#aaaaaa', 
                               linestyle='--', linewidth=1)
                ax_map.add_patch(circle)
                ax_map.text(r * 0.71, r * 0.71, f'{r}km', color='#666666', fontsize=9)
        
        # Radar symbol (triangle at origin)
        radar = RegularPolygon((0, 0), numVertices=3, radius=8,
                              orientation=np.pi/2, facecolor=PLOT_COLORS['green'],
                              edgecolor='black', linewidth=2)
        ax_map.add_patch(radar)
        ax_map.text(0, -20, 'RADAR', ha='center', color='black', fontsize=10, fontweight='bold')
        
        # Beam wedge
        az = self.sim.antenna.azimuth
        # Convert to matplotlib angle (0=East, counter-clockwise)
        theta_center = 90 - az
        theta1 = theta_center - cfg.BEAM_WIDTH / 2
        theta2 = theta_center + cfg.BEAM_WIDTH / 2
        
        beam = Wedge((0, 0), r_max * 0.95, theta1, theta2,
                    facecolor='#FFD700', alpha=0.4, edgecolor='#FFD700', linewidth=2)
        ax_map.add_patch(beam)
        
        # Draw beam center line
        beam_x = r_max * np.sin(np.radians(az))
        beam_y = r_max * np.cos(np.radians(az))
        ax_map.plot([0, beam_x], [0, beam_y], color='#FFD700', linewidth=2, linestyle='-')
        
        # Mountains (static clutter)
        mountain_x = [-180, -160, -140, -120, -130, -150, -170, -180]
        mountain_y = [0, 60, 30, 70, 95, 80, 45, 0]
        ax_map.fill(mountain_x, mountain_y, color='#8B7355', alpha=0.7, edgecolor='#5D4E37', linewidth=2)
        ax_map.text(-150, 40, 'MOUNTAINS', color='#5D4E37', fontsize=9, ha='center', fontweight='bold')
        
        # Target history trail
        if len(self.sim.target_history) > 1:
            trail = np.array(list(self.sim.target_history))
            # Fade trail
            n_trail = len(trail)
            for i in range(max(0, n_trail - 100), n_trail - 1):
                alpha = 0.1 + 0.4 * (i - (n_trail - 100)) / 100
                ax_map.plot(trail[i:i+2, 0], trail[i:i+2, 1], 
                           color=PLOT_COLORS['cyan'], alpha=alpha, linewidth=1)
        
        # Target
        is_illuminated = self.sim.is_target_illuminated()
        target_color = PLOT_COLORS['red'] if is_illuminated else PLOT_COLORS['blue']
        target_size = 200 if is_illuminated else 100
        
        ax_map.scatter(self.sim.target.x, self.sim.target.y,
                      s=target_size, c=target_color, marker='o', zorder=10,
                      edgecolors='black', linewidths=1)
        
        # Velocity vector
        vel_scale = 50  # Scale for visibility
        ax_map.arrow(self.sim.target.x, self.sim.target.y,
                    self.sim.target.vx * vel_scale, self.sim.target.vy * vel_scale,
                    head_width=5, head_length=3, fc=target_color, ec=target_color, zorder=11)
        
        ax_map.text(self.sim.target.x + 10, self.sim.target.y + 10, 'TARGET',
                   color=target_color, fontsize=10, fontweight='bold')
        
        setup_axis_style(ax_map, 
                        f'Tactical Map: Antenna @ {az:.1f}° | Target @ {self.sim.target.azimuth_deg:.1f}°',
                        'East-West (km)', 'North-South (km)')
        
        # === RCS PLOT ===
        if len(self.sim.rcs_history) > 0:
            # Generate RCS data from history
            n_rcs = min(len(self.sim.rcs_history), 200)
            t_rcs = np.arange(n_rcs) * cfg.SIM_DT
            
            # Simulate RCS values based on aspect angle
            rcs_values = []
            base_rcs = 5.0
            for i in range(n_rcs):
                phase = self.sim.target.phase - (n_rcs - i) * 0.02
                # RCS fluctuation with aspect angle
                rcs = base_rcs * (1 + 0.5 * np.sin(phase * 2) + 0.2 * np.random.randn())
                rcs = max(0.5, rcs)
                rcs_values.append(rcs)
            
            ax_rcs.plot(t_rcs, rcs_values, color=PLOT_COLORS['blue'], linewidth=1.5)
            ax_rcs.fill_between(t_rcs, 0, rcs_values, alpha=0.3, color=PLOT_COLORS['blue'])
            ax_rcs.axhline(y=base_rcs, color=PLOT_COLORS['red'], linestyle='--', 
                          linewidth=1.5, label=f'Mean RCS = {base_rcs} m²')
        
        setup_axis_style(ax_rcs, 'Target RCS Fluctuation (Swerling I Model)',
                        'Time (s)', 'RCS (m²)', legend=True)
        ax_rcs.set_ylim(0, 12)
        
        self.canvas.draw()
    
    def _update_labels(self):
        s = self.sim
        
        self.az_label.setText(f"Azimuth: {s.antenna.azimuth:.1f}°")
        self.range_label.setText(f"Range: {s.target.range_km:.1f} km")
        self.target_az_label.setText(f"Azimuth: {s.target.azimuth_deg:.1f}°")
        self.velocity_label.setText(f"Velocity: {s.target.velocity_ms:.0f} m/s")
        self.rcs_label.setText(f"RCS: {s.target.rcs:.2f} m²")
        
        if s.is_target_illuminated():
            self.illuminated_label.setText("Status: 🔴 ILLUMINATED")
            self.illuminated_label.setStyleSheet("color: #ff4444; font-weight: bold;")
        else:
            self.illuminated_label.setText("Status: Not in Beam")
            self.illuminated_label.setStyleSheet("color: #888888;")

