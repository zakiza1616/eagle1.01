"""
Eagle Lab - Modern Main Window (Redesigned)
============================================
Clean, professional, adaptive dashboard.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QFrame, QDockWidget, QComboBox, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QFont

from .modern_style import MODERN_STYLE, COLORS
from simulation_core import get_simulation
import config as cfg


class ModernMainWindow(QMainWindow):
    """Modern main window with clean professional design."""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Eagle Lab - Professional Radar Simulator")
        self.setMinimumSize(1000, 600)
        self.resize(1400, 800)
        self.setStyleSheet(MODERN_STYLE)
        
        self.sim = get_simulation()
        self.popups = {}
        
        self._setup_ui()
        self._setup_timer()
    
    def _setup_ui(self):
        """Setup the main UI."""
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === HEADER ===
        header = self._create_header()
        main_layout.addWidget(header)
        
        # === CONTENT ===
        content = QWidget()
        content.setStyleSheet("background: #0a0e27;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        # Metrics
        metrics = self._create_metrics()
        content_layout.addWidget(metrics)
        
        # Blocks
        blocks = self._create_blocks()
        content_layout.addWidget(blocks)
        
        content_layout.addStretch()
        
        main_layout.addWidget(content, 1)
        
        # === FOOTER ===
        footer = self._create_footer()
        main_layout.addWidget(footer)
        
        # === DOCK ===
        self._create_dock()
    
    def _create_header(self) -> QFrame:
        """Create header bar."""
        header = QFrame()
        header.setObjectName("top_bar")
        header.setFixedHeight(70)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(25, 10, 25, 10)
        
        # Title
        title = QLabel("EAGLE LAB")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: 800;
            color: #00d9ff;
            letter-spacing: 2px;
        """)
        
        subtitle = QLabel("Advanced Radar Simulator")
        subtitle.setStyleSheet("""
            font-size: 13px;
            color: #94a3b8;
        """)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        
        layout.addLayout(title_layout)
        layout.addStretch()
        
        # Status
        self.status_badge = QLabel("● ACTIVE")
        self.status_badge.setObjectName("status_active")
        layout.addWidget(self.status_badge)
        
        layout.addSpacing(15)
        
        # Theme
        theme_label = QLabel("Theme:")
        theme_label.setStyleSheet("color: #64748b; font-size: 11px;")
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        self.theme_combo.setFixedWidth(90)
        layout.addWidget(theme_label)
        layout.addWidget(self.theme_combo)
        
        return header
    
    def _create_metrics(self) -> QWidget:
        """Create metrics cards."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(12)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Title
        title = QLabel("LIVE TELEMETRY")
        title.setStyleSheet("""
            color: #64748b;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
        """)
        layout.addWidget(title)
        
        # Cards grid
        grid = QGridLayout()
        grid.setSpacing(12)
        
        # Create 5 metric cards
        self.metric_widgets = {}
        
        metrics_data = [
            ("antenna", "ANTENNA", "0.0°"),
            ("range", "RANGE", "-- km"),
            ("snr", "SNR", "-- dB"),
            ("prf", "PRF", "500 Hz"),
            ("blips", "BLIPS", "0"),
        ]
        
        for idx, (key, label, value) in enumerate(metrics_data):
            card = self._create_metric_card(label, value)
            self.metric_widgets[key] = card
            grid.addWidget(card, 0, idx)
            grid.setColumnStretch(idx, 1)
        
        layout.addLayout(grid)
        
        return container
    
    def _create_metric_card(self, label: str, value: str) -> QFrame:
        """Create a single metric card."""
        card = QFrame()
        card.setObjectName("card")
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setMinimumHeight(70)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        
        # Label
        label_widget = QLabel(label)
        label_widget.setStyleSheet("""
            color: #64748b;
            font-size: 10px;
            font-weight: 600;
            letter-spacing: 0.5px;
        """)
        
        # Value
        value_widget = QLabel(value)
        value_widget.setStyleSheet("""
            color: #00d9ff;
            font-size: 18px;
            font-weight: 700;
        """)
        value_widget.setObjectName("value")
        
        layout.addWidget(label_widget)
        layout.addWidget(value_widget)
        layout.addStretch()
        
        return card
    
    def _create_blocks(self) -> QWidget:
        """Create radar blocks."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(12)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Title
        title = QLabel("RADAR SIGNAL CHAIN")
        title.setStyleSheet("""
            color: #64748b;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
        """)
        layout.addWidget(title)
        
        # Blocks in flow layout
        blocks_container = QWidget()
        blocks_layout = QHBoxLayout(blocks_container)
        blocks_layout.setSpacing(10)
        blocks_layout.setContentsMargins(0, 0, 0, 0)
        
        blocks_data = [
            ("⏱️", "CLOCK", "clock"),
            ("📊", "WFG", "wfg"),
            ("📡", "TX", "tx"),
            ("📻", "ANT", "env"),
            ("📥", "RX", "rx"),
            ("🔬", "TSR", "tsr"),
            ("🎯", "TDR", "tdr"),
            ("🖥️", "PPI", "scop"),
        ]
        
        for icon, title, key in blocks_data:
            btn = self._create_block_button(icon, title, key)
            blocks_layout.addWidget(btn)
        
        blocks_layout.addStretch()
        
        layout.addWidget(blocks_container)
        
        return container
    
    def _create_block_button(self, icon: str, title: str, key: str) -> QPushButton:
        """Create a block button."""
        btn = QPushButton(f"{icon}\n{title}")
        btn.setProperty("block_key", key)
        btn.setMinimumSize(100, 90)
        btn.setMaximumSize(140, 110)
        btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(lambda: self.open_module(key))
        
        btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 rgba(0, 217, 255, 0.12),
                            stop:1 rgba(0, 217, 255, 0.04));
                border: 1px solid rgba(0, 217, 255, 0.25);
                border-radius: 8px;
                color: #00d9ff;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 rgba(0, 217, 255, 0.22),
                            stop:1 rgba(0, 217, 255, 0.12));
                border-color: #00d9ff;
            }
            QPushButton:pressed {
                background: rgba(0, 217, 255, 0.3);
            }
        """)
        
        return btn
    
    def _create_footer(self) -> QFrame:
        """Create footer bar."""
        footer = QFrame()
        footer.setObjectName("metrics_panel")
        footer.setFixedHeight(45)
        
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(20, 8, 20, 8)
        
        self.footer_label = QLabel()
        self.footer_label.setStyleSheet("""
            color: #94a3b8;
            font-size: 11px;
        """)
        layout.addWidget(self.footer_label)
        
        return footer
    
    def _create_dock(self):
        """Create diagnostics dock."""
        dock = QDockWidget("Diagnostics", self)
        dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | 
                            Qt.DockWidgetArea.RightDockWidgetArea)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        
        # Title
        title = QLabel("REAL-TIME")
        title.setStyleSheet("""
            color: #64748b;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1px;
        """)
        layout.addWidget(title)
        
        # Metrics
        self.dock_snr = QLabel("SNR: -- dB")
        self.dock_blips = QLabel("Blips: 0")
        self.dock_mti = QLabel("MTI: OFF")
        self.dock_cfar = QLabel("CFAR: 12 dB")
        
        for lbl in [self.dock_snr, self.dock_blips, self.dock_mti, self.dock_cfar]:
            lbl.setStyleSheet("""
                background: rgba(26, 31, 53, 0.5);
                border: 1px solid #2d3748;
                border-radius: 4px;
                padding: 10px;
                color: #00d9ff;
                font-size: 12px;
                font-weight: 600;
            """)
            layout.addWidget(lbl)
        
        layout.addStretch()
        
        dock.setWidget(widget)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
    
    def _setup_timer(self):
        """Setup update timer."""
        self.timer = QTimer()
        self.timer.timeout.connect(self._on_timer)
        self.timer.start(50)
    
    def _on_timer(self):
        """Timer callback."""
        self.sim.update(cfg.SIM_DT * cfg.TIME_ACCELERATION)
        self._update_ui()
        
        # Update popups
        for popup in self.popups.values():
            if popup.isVisible():
                popup.update_plots()
    
    def _update_ui(self):
        """Update all UI elements."""
        s = self.sim
        
        # Update metric cards
        self.metric_widgets["antenna"].findChild(QLabel, "value").setText(f"{s.antenna.azimuth:.1f}°")
        self.metric_widgets["range"].findChild(QLabel, "value").setText(f"{s.target.range_km:.1f} km")
        self.metric_widgets["snr"].findChild(QLabel, "value").setText(f"{s.estimated_snr:.1f} dB")
        self.metric_widgets["prf"].findChild(QLabel, "value").setText(f"{s.radar.prf:.0f} Hz")
        self.metric_widgets["blips"].findChild(QLabel, "value").setText(str(s.recent_blip_count))
        
        # Update status
        if s.is_target_illuminated():
            self.status_badge.setText("● TRACKING")
            self.status_badge.setObjectName("status_active")
        else:
            self.status_badge.setText("● SCANNING")
            self.status_badge.setObjectName("status_inactive")
        self.status_badge.setStyleSheet(self.styleSheet())
        
        # Update footer
        self.footer_label.setText(
            f"Time: {s.radar.sim_time:.1f}s  |  "
            f"Target: Az={s.target.azimuth_deg:.1f}° R={s.target.range_km:.1f}km V={s.target.velocity_ms:.0f}m/s  |  "
            f"Mode: {s.radar.mode}  |  Waveform: {s.radar.waveform}"
        )
        
        # Update dock
        self.dock_snr.setText(f"SNR: {s.estimated_snr:.1f} dB")
        self.dock_blips.setText(f"Blips: {s.recent_blip_count}")
        self.dock_mti.setText(f"MTI: {'ON' if s.radar.mti_enabled else 'OFF'}")
        self.dock_cfar.setText(f"CFAR: {s.radar.cfar_threshold:.1f} dB")
    
    def open_module(self, key: str):
        """Open analyzer module."""
        from modules.clock_module import ClockPopup
        from modules.wfg_module import WFGPopup
        from modules.tx_module import TxPopup
        from modules.env_module import EnvPopup
        from modules.rx_module import RxPopup
        from modules.tsr_module import TSRPopup
        from modules.tdr_module import TDRPopup
        from modules.scop_module import SCOPPopup
        
        modules = {
            'clock': ClockPopup,
            'wfg': WFGPopup,
            'tx': TxPopup,
            'env': EnvPopup,
            'rx': RxPopup,
            'tsr': TSRPopup,
            'tdr': TDRPopup,
            'scop': SCOPPopup,
        }
        
        if key in modules:
            if key not in self.popups or not self.popups[key].isVisible():
                self.popups[key] = modules[key](self)
            self.popups[key].show()
            self.popups[key].raise_()
            self.popups[key].activateWindow()
    
    def closeEvent(self, event):
        """Clean up on close."""
        for popup in self.popups.values():
            popup.close()
        self.timer.stop()
        event.accept()
