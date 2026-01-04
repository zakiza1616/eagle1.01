"""
Eagle Lab - Main Window (Block Diagram Dashboard)
==================================================
The main application window showing the radar block diagram.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFrame, QComboBox, QDockWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtWidgets import QApplication

from .styling import DARK_STYLE, COLORS, apply_theme
from simulation_core import get_simulation
import config as cfg


class StatusPanel(QWidget):
    """Dockable panel showing live metrics."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        self.setStyleSheet("background-color: #12122b;")

        header = QLabel("REAL-TIME METRICS")
        header.setStyleSheet("color: #6c6c9c; font-weight: 800; font-size: 11px; margin-bottom: 5px;")
        layout.addWidget(header)

        self.snr_label = QLabel("SNR: -- dB")
        self.blip_label = QLabel("Blips (10s): 0")
        self.prf_label = QLabel("PRF: -- Hz")
        self.mti_label = QLabel("MTI: OFF")
        self.cfar_label = QLabel("CFAR: -- dB")

        for lbl in [self.snr_label, self.blip_label, self.prf_label, self.mti_label, self.cfar_label]:
            lbl.setStyleSheet("color: #00ff9d; font-size: 13px; font-weight: 500; background: #1a1a3a; padding: 8px; border-radius: 4px; border: 1px solid #1f1f45;")
            layout.addWidget(lbl)

        layout.addStretch()

    def update_metrics(self, sim):
        # Latest SNR
        if sim.snr_history:
            _, snr = sim.snr_history[-1]
            self.snr_label.setText(f"SNR: {snr:.1f} dB")
        else:
            self.snr_label.setText("SNR: -- dB")

        self.blip_label.setText(f"Blips (10s): {sim.recent_blip_count(10)}")
        self.prf_label.setText(f"PRF: {sim.radar.prf:.0f} Hz")
        self.mti_label.setText(f"MTI: {'ON' if sim.radar.mti_enabled else 'OFF'}")
        self.cfar_label.setText(f"CFAR: {sim.radar.cfar_threshold:.1f} dB")


class EagleLabMainWindow(QMainWindow):
    """Main window with block diagram flowchart."""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Eagle Lab - Interactive Radar Simulator")
        self.setMinimumSize(1300, 450)
        self.setStyleSheet(DARK_STYLE)
        
        # Get simulation instance
        self.sim = get_simulation()
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        # Main central layout
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Top Bar
        top_bar = QFrame()
        top_bar.setObjectName("top_bar")
        top_bar.setFixedHeight(80)
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 0, 20, 0)

        # Title and Subtitle in a container
        title_container = QVBoxLayout()
        title = QLabel("EAGLE LAB")
        title.setObjectName("title")
        subtitle = QLabel("Educational Radar Simulator | Advanced Signal Chain")
        subtitle.setObjectName("subtitle")
        title_container.addWidget(title)
        title_container.addWidget(subtitle)
        top_layout.addLayout(title_container)

        top_layout.addStretch()

        # Metrics summary in top bar
        metrics_layout = QHBoxLayout()
        self.top_metrics = QLabel("System Status: Standby")
        self.top_metrics.setStyleSheet("color: #00ff9d; font-weight: bold; font-size: 13px;")
        metrics_layout.addWidget(self.top_metrics)
        top_layout.addLayout(metrics_layout)

        top_layout.addSpacing(40)

        # Theme selector in top bar
        theme_container = QHBoxLayout()
        theme_label = QLabel("DISPLAY:")
        theme_label.setStyleSheet("color: #6c6c9c; font-weight: bold; font-size: 11px;")
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        self.theme_combo.setFixedWidth(80)
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        theme_container.addWidget(theme_label)
        theme_container.addWidget(self.theme_combo)
        top_layout.addLayout(theme_container)

        main_layout.addWidget(top_bar)

        # Content Area
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)

        # Block diagram container
        diagram_widget = QWidget()
        diagram_layout = QHBoxLayout(diagram_widget)
        diagram_layout.setSpacing(10)

        # Create blocks with descriptions
        blocks = [
            ("⏱️ CLOCK", "Timing & Sync\nPRF Control", "clock"),
            ("📊 WFG", "Waveform Gen\nChirp/Pulse", "wfg"),
            ("📡 TX", "Transmitter\n32 kW", "tx"),
            ("📻 ANTENNA", "Rotating Beam\n6 RPM", "env"),
            ("📥 RX", "Receiver\nLNA/Mixer", "rx"),
            ("🔬 TSR", "DSP Processor\nMTI/CFAR", "tsr"),
            ("🎯 TDR", "Tracker\nKalman Filter", "tdr"),
            ("🖥️ SCOP", "PPI Display\nPhosphor", "scop"),
        ]

        self.block_buttons = {}

        for i, (name, desc, key) in enumerate(blocks):
            block_frame = QFrame()
            block_frame.setObjectName("block_frame")
            block_layout = QVBoxLayout(block_frame)
            block_layout.setContentsMargins(10, 10, 10, 10)
            block_layout.setSpacing(8)

            btn = QPushButton(name)
            btn.setMinimumSize(120, 60)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setProperty("block_key", key)
            btn.clicked.connect(lambda checked, k=key: self.open_module(k))

            desc_label = QLabel(desc)
            desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            desc_label.setStyleSheet("color: #6c6c9c; font-size: 10px; font-weight: 500;")

            block_layout.addWidget(btn)
            block_layout.addWidget(desc_label)

            diagram_layout.addWidget(block_frame)
            self.block_buttons[key] = btn

            # Add arrow between blocks (except last)
            if i < len(blocks) - 1:
                arrow = QLabel("→")
                arrow.setStyleSheet("color: #1f1f45; font-size: 24px; font-weight: bold;")
                arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
                diagram_layout.addWidget(arrow)

        content_layout.addWidget(diagram_widget, stretch=1)

        # Status bar at bottom
        self.status_label = QLabel()
        self.status_label.setObjectName("status")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFixedHeight(40)
        content_layout.addWidget(self.status_label)

        main_layout.addWidget(content_area)

        # Dockable status panel
        self.status_panel = StatusPanel(self)
        self.status_dock = QDockWidget("Live Metrics", self)
        self.status_dock.setWidget(self.status_panel)
        self.status_dock.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable | QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.status_dock)
        
        # Store popup references
        self.popups = {}
        
        # Simulation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self._on_timer)
        self.timer.start(int(1000 / cfg.SIM_UPDATE_RATE))
    
    def _on_timer(self):
        """Timer callback - update simulation and UI."""
        # Update simulation
        self.sim.update(cfg.SIM_DT * cfg.TIME_ACCELERATION)

        # Update status
        self._update_status()

        # Update top metrics
        self.top_metrics.setText(f"ANTENNA: {self.sim.antenna.azimuth:05.1f}° | PRF: {self.sim.radar.prf:.0f} Hz | STATUS: {'ILLUMINATED' if self.sim.is_target_illuminated() else 'SCANNING'}")

        # Update dock metrics
        if self.status_panel:
            self.status_panel.update_metrics(self.sim)
        
        # Update all open popups
        for popup in self.popups.values():
            if popup.isVisible():
                popup.update_plots()
    
    def _update_status(self):
        """Update the status bar with current simulation state."""
        s = self.sim
        
        illuminated = "🔴 ILLUMINATED" if s.is_target_illuminated() else ""
        
        self.status_label.setText(
            f"Time: {s.radar.sim_time:.1f}s | "
            f"Antenna: {s.antenna.azimuth:.1f}° | "
            f"Target: R={s.target.range_km:.1f}km, Az={s.target.azimuth_deg:.1f}°, "
            f"V={s.target.velocity_ms:.0f}m/s | "
            f"PRF: {s.radar.prf:.0f}Hz | "
            f"{illuminated}"
        )

    def _on_theme_changed(self, theme: str):
        """Switch between dark and light application palettes."""
        app = QApplication.instance()
        if app:
            apply_theme(app, theme)
    
    def open_module(self, key: str):
        """Open or focus a module popup window."""
        # Import modules here to avoid circular imports
        from modules.clock_module import ClockPopup
        from modules.wfg_module import WFGPopup
        from modules.tx_module import TxPopup
        from modules.env_module import EnvPopup
        from modules.rx_module import RxPopup
        from modules.tsr_module import TSRPopup
        from modules.tdr_module import TDRPopup
        from modules.scop_module import SCOPPopup
        
        module_classes = {
            'clock': ClockPopup,
            'wfg': WFGPopup,
            'tx': TxPopup,
            'env': EnvPopup,
            'rx': RxPopup,
            'tsr': TSRPopup,
            'tdr': TDRPopup,
            'scop': SCOPPopup,
        }
        
        popup_class = module_classes.get(key)
        if popup_class is None:
            return
        
        if key not in self.popups or not self.popups[key].isVisible():
            self.popups[key] = popup_class(self)
        
        self.popups[key].show()
        self.popups[key].raise_()
        self.popups[key].activateWindow()
    
    def closeEvent(self, event):
        """Clean up when main window closes."""
        # Close all popups
        for popup in self.popups.values():
            popup.close()
        
        # Stop timer
        self.timer.stop()
        
        event.accept()

