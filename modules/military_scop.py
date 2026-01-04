"""
Eagle Lab - Military SCOP Module
=================================
Professional PPI display with phosphor persistence.
"""

import numpy as np
from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QFrame
from matplotlib.patches import Circle

from .military_base import MilitaryBaseModule
from ui.military_style import PLOT_COLORS_MILITARY
from simulation_core import get_simulation
import config as cfg


class MilitarySCOPPopup(MilitaryBaseModule):
    """Military-standard PPI display with phosphor math."""
    
    def __init__(self, parent=None):
        super().__init__(
            "PPI Display",
            "Plan Position Indicator - Surveillance Mode",
            parent
        )
    
    def setup_content(self):
        # Info panel
        info_frame = QFrame()
        info_frame.setObjectName("panel")
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(15, 10, 15, 10)
        info_layout.setSpacing(30)
        
        # Display parameters
        params = [
            ("RNG", f"{self.sim.radar.r_max:.0f} km"),
            ("SCAN", f"{cfg.ANTENNA_RPM} RPM"),
            ("MODE", "SURVEILLANCE"),
            ("PERSIST", f"{cfg.PHOSPHOR_TOTAL_TIME:.0f}s"),
        ]
        
        self.param_labels = {}
        
        for label, value in params:
            col = QVBoxLayout()
            
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #707070; font-size: 9px; font-weight: 600;")
            
            val = QLabel(value)
            val.setObjectName("data_value")
            val.setStyleSheet("color: #00bfff; font-size: 12px; font-family: 'Consolas', monospace;")
            
            col.addWidget(lbl)
            col.addWidget(val)
            
            self.param_labels[label] = val
            info_layout.addLayout(col)
        
        info_layout.addStretch()
        
        self.content_layout.addWidget(info_frame)
        
        # PPI Display
        display_title = QLabel("PPI DISPLAY (PLAN POSITION INDICATOR)")
        display_title.setStyleSheet("""
            color: #b0b0b0;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin: 10px 0;
        """)
        self.content_layout.addWidget(display_title)
        
        self.figure, self.canvas = self.create_oscilloscope_canvas(figsize=(11, 11))
        self.content_layout.addWidget(self.canvas, 1)
        
        self.update_plots()
    
    def update_plots(self):
        """Update PPI with professional phosphor persistence."""
        self.figure.clear()
        
        ax = self.figure.add_subplot(111, projection='polar')
        self.figure.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
        
        r_max = min(cfg.MAX_DISPLAY_RANGE, self.sim.radar.r_max)
        
        # Configure military PPI
        ax.set_facecolor('#000000')
        ax.set_theta_zero_location('N')
        ax.set_theta_direction(-1)
        ax.set_rlim(0, r_max)
        
        # Faint gray range rings
        for r in [100, 200, 300, 400]:
            if r <= r_max:
                circle_theta = np.linspace(0, 2*np.pi, 360)
                ax.plot(circle_theta, np.ones_like(circle_theta) * r,
                       color='#303030', linewidth=0.8, alpha=0.6)
        
        # Azimuth spokes (every 30°)
        for az in range(0, 360, 30):
            theta = np.radians(az)
            ax.plot([theta, theta], [0, r_max],
                   color='#303030', linewidth=0.6, alpha=0.5)
        
        # Range labels (corner overlays)
        for i, r in enumerate([100, 200, 300]):
            if r <= r_max:
                ax.text(np.radians(45), r + 10, f'{r}',
                       color='#505050', fontsize=8, ha='center',
                       family='Consolas')
        
        # Scan line with alpha gradient fade
        scan_theta = np.radians(self.sim.antenna.azimuth)
        
        # Main scan line (bright)
        ax.plot([scan_theta, scan_theta], [0, r_max],
               color='#00ff00', linewidth=2.5, alpha=0.9, zorder=100)
        
        # Fading trail (30 steps)
        n_trail = 30
        for i in range(n_trail):
            trail_az = self.sim.antenna.azimuth - i * 1.2
            trail_theta = np.radians(trail_az)
            alpha = 0.6 * (1 - i / n_trail) ** 1.5  # Non-linear fade
            ax.plot([trail_theta, trail_theta], [0, r_max],
                   color='#00ff00', linewidth=2, alpha=alpha, zorder=99 - i)
        
        # === PHOSPHOR PERSISTENCE BLIPS ===
        active_blips = self.sim.get_active_blips()
        
        for blip, brightness in active_blips:
            blip_theta = np.radians(blip.azimuth)
            blip_r = blip.range_km
            
            if blip_r <= r_max and brightness > 0.01:
                # Phosphor color: Green with brightness-based alpha
                # alpha = max(0, 1.0 - (current_time - time_detected) / decay_time)
                green_alpha = brightness * 0.9
                
                # Blip size based on RCS
                blip_size = 40 + 40 * (blip.rcs / 5.0)
                
                # Draw blip
                ax.scatter(blip_theta, blip_r,
                          c='#00ff00', s=blip_size,
                          marker='o', alpha=green_alpha, zorder=80)
                
                # Glow for fresh blips (first second)
                if brightness > 0.85:
                    ax.scatter(blip_theta, blip_r,
                              c='#88ff88', s=blip_size * 2.5,
                              marker='o', alpha=0.4, zorder=79)
        
        # Current target trail (dim)
        if len(self.sim.target_history) > 1:
            trail = list(self.sim.target_history)
            n_points = min(len(trail), 100)
            
            for i in range(max(0, len(trail) - n_points), len(trail)):
                tx, ty = trail[i]
                tr = np.sqrt(tx**2 + ty**2)
                ttheta = np.arctan2(tx, ty)
                
                if tr <= r_max:
                    age_factor = (i - (len(trail) - n_points)) / n_points
                    alpha = 0.05 + 0.15 * age_factor
                    ax.scatter(ttheta, tr, c='#00ff00', s=2, alpha=alpha, zorder=10)
        
        # Style axes (military standard)
        ax.set_rticks([])
        ax.set_thetagrids(range(0, 360, 30), 
                         labels=[f'{x}°' for x in range(0, 360, 30)],
                         color='#00ff00', fontsize=9, family='Consolas')
        
        ax.spines['polar'].set_color('#00ff00')
        ax.spines['polar'].set_linewidth(1.5)
        ax.tick_params(colors='#00ff00')
        
        # Corner text overlays (military symbology)
        self.figure.text(0.02, 0.98, f'RNG: {r_max:.0f}km',
                        color='#00bfff', fontsize=10, va='top',
                        family='Consolas', weight='bold')
        
        self.figure.text(0.02, 0.94, 'MODE: SURVEILLANCE',
                        color='#ffa500', fontsize=9, va='top',
                        family='Consolas')
        
        self.figure.text(0.98, 0.98, f'AZ: {self.sim.antenna.azimuth:06.2f}°',
                        color='#00ff00', fontsize=10, va='top', ha='right',
                        family='Consolas', weight='bold')
        
        # Update info panel
        self.param_labels["RNG"].setText(f"{r_max:.0f} km")
        
        self.canvas.draw()
