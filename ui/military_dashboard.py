"""
Eagle Lab - Military Dashboard
===============================
Command & Control schematic pipeline view.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QFrame, QDockWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QPen, QColor, QFont
from PyQt6.QtCore import QRect

from .military_style import MILITARY_STYLE, MILITARY_COLORS
from simulation_core import get_simulation
import config as cfg


class SchematicBlock(QPushButton):
    """Military-style schematic block."""
    
    def __init__(self, label: str, key: str, parent=None):
        super().__init__(label, parent)
        self.key = key
        self.setMinimumSize(90, 70)
        self.setMaximumSize(110, 80)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        self.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #e0e0e0;
                border: 2px solid #404040;
                font-size: 10px;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                border-color: #00bfff;
                background-color: #3a3a3a;
            }
            QPushButton:pressed {
                background-color: #1a1a1a;
                border-color: #00ff00;
            }
        """)


class PipelineWidget(QWidget):
    """Draw the radar pipeline schematic."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(15)
        
        # Create blocks
        self.blocks_data = [
            ("CLOCK", "clock"),
            ("WFG", "wfg"),
            ("TX", "tx"),
            ("ANT", "env"),
            ("RX", "rx"),
            ("TSR", "tsr"),
            ("TDR", "tdr"),
            ("PPI", "scop"),
        ]
        
        self.blocks = []
        for label, key in self.blocks_data:
            block = SchematicBlock(label, key, self)
            self.blocks.append(block)
            layout.addWidget(block)
    
    def paintEvent(self, event):
        """Draw connection lines between blocks."""
        super().paintEvent(event)
        
        painter = QPainter(self)
        pen = QPen(QColor(MILITARY_COLORS['cyan']))
        pen.setWidth(2)
        painter.setPen(pen)
        
        # Draw lines connecting blocks
        for i in range(len(self.blocks) - 1):
            block1 = self.blocks[i]
            block2 = self.blocks[i + 1]
            
            # Get positions
            x1 = block1.x() + block1.width()
            y1 = block1.y() + block1.height() // 2
            x2 = block2.x()
            y2 = block2.y() + block2.height() // 2
            
            # Draw line with arrow
            painter.drawLine(x1, y1, x2, y2)
            
            # Draw arrow head
            arrow_size = 6
            painter.drawLine(x2, y2, x2 - arrow_size, y2 - arrow_size)
            painter.drawLine(x2, y2, x2 - arrow_size, y2 + arrow_size)


class TelemetryBar(QFrame):
    """Compact top telemetry bar."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("toolbar")
        self.setFixedHeight(45)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(25)
        
        # Create telemetry displays
        self.telemetry_widgets = {}
        
        items = [
            ("ANTENNA", "---°"),
            ("RANGE", "--- km"),
            ("SNR", "-- dB"),
            ("PRF", "500 Hz"),
            ("BLIPS", "0"),
            ("MODE", "FIXED"),
        ]
        
        for label, value in items:
            frame, value_widget = self._create_telemetry_item(label, value)
            self.telemetry_widgets[label.lower()] = value_widget
            layout.addWidget(frame)
        
        layout.addStretch()
        
        # Status indicator
        self.status_label = QLabel("● SCANNING")
        self.status_label.setStyleSheet("""
            color: #00bfff;
            font-weight: 700;
            font-size: 11px;
        """)
        layout.addWidget(self.status_label)
    
    def _create_telemetry_item(self, label: str, value: str):
        """Create a telemetry item. Returns (frame, value_widget)."""
        frame = QFrame()
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(0, 0, 0, 0)
        frame_layout.setSpacing(2)
        
        label_widget = QLabel(label)
        label_widget.setObjectName("data_label")
        
        value_widget = QLabel(value)
        value_widget.setObjectName("data_value")
        
        frame_layout.addWidget(label_widget)
        frame_layout.addWidget(value_widget)
        
        return frame, value_widget


class MilitaryMainWindow(QMainWindow):
    """Military-style main dashboard."""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Eagle Lab - Radar Simulator [MILITARY]")
        self.setMinimumSize(1200, 700)
        self.setStyleSheet(MILITARY_STYLE)
        
        # Center on screen
        self._center_on_screen()
        
        # Maximize window
        self.showMaximized()
        
        self.sim = get_simulation()
        self.popups = {}
        
        self._setup_ui()
        self._setup_timer()
    
    def _center_on_screen(self):
        """Center window on screen."""
        qr = self.frameGeometry()
        cp = self.screen().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())
    
    def _setup_ui(self):
        """Setup UI."""
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Top telemetry bar
        self.telemetry_bar = TelemetryBar()
        layout.addWidget(self.telemetry_bar)
        
        # Title section
        title_frame = QFrame()
        title_frame.setStyleSheet("background: #1a1a1a; border-bottom: 1px solid #404040;")
        title_layout = QVBoxLayout(title_frame)
        title_layout.setContentsMargins(20, 15, 20, 15)
        
        title = QLabel("RADAR SIGNAL PROCESSING CHAIN")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        subtitle = QLabel("Interactive Educational Simulator - Military Standard Interface")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        
        layout.addWidget(title_frame)
        
        # Pipeline schematic (centered)
        self.pipeline = PipelineWidget()
        self.pipeline.setStyleSheet("background: #121212;")
        
        # Connect blocks
        for block in self.pipeline.blocks:
            block.clicked.connect(lambda checked, k=block.key: self.open_module(k))
        
        layout.addWidget(self.pipeline, 1)
        
        # Footer
        footer = QFrame()
        footer.setObjectName("toolbar")
        footer.setFixedHeight(30)
        
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(15, 5, 15, 5)
        
        self.footer_label = QLabel()
        self.footer_label.setStyleSheet("color: #707070; font-size: 10px; font-family: 'Consolas', monospace;")
        footer_layout.addWidget(self.footer_label)
        
        layout.addWidget(footer)
        
        # Diagnostic dock
        self._create_dock()
    
    def _create_dock(self):
        """Create diagnostic dock."""
        dock = QDockWidget("DIAGNOSTICS", self)
        dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | 
                            Qt.DockWidgetArea.RightDockWidgetArea)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        title = QLabel("SYSTEM STATUS")
        title.setStyleSheet("""
            color: #b0b0b0;
            font-size: 10px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
        """)
        layout.addWidget(title)
        
        self.dock_items = {}
        
        items = [
            ("SNR", "-- dB"),
            ("BLIPS (10s)", "0"),
            ("MTI", "OFF"),
            ("CFAR", "12.0 dB"),
        ]
        
        for label, value in items:
            frame = QFrame()
            frame.setObjectName("panel")
            frame_layout = QVBoxLayout(frame)
            frame_layout.setContentsMargins(8, 6, 8, 6)
            frame_layout.setSpacing(2)
            
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #707070; font-size: 9px; font-weight: 600;")
            
            val = QLabel(value)
            val.setObjectName("data_value")
            val.setStyleSheet("color: #00bfff; font-size: 12px; font-family: 'Consolas', monospace;")
            
            frame_layout.addWidget(lbl)
            frame_layout.addWidget(val)
            
            self.dock_items[label] = val
            layout.addWidget(frame)
        
        layout.addStretch()
        
        dock.setWidget(widget)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
    
    def _setup_timer(self):
        """Setup timer."""
        self.timer = QTimer()
        self.timer.timeout.connect(self._on_timer)
        self.timer.start(50)
    
    def _on_timer(self):
        """Update."""
        self.sim.update(cfg.SIM_DT * cfg.TIME_ACCELERATION)
        self._update_ui()
        
        for popup in self.popups.values():
            if popup.isVisible():
                popup.update_plots()
    
    def _update_ui(self):
        """Update UI."""
        s = self.sim
        
        # Telemetry bar
        self.telemetry_bar.telemetry_widgets["antenna"].setText(f"{s.antenna.azimuth:.1f}°")
        self.telemetry_bar.telemetry_widgets["range"].setText(f"{s.target.range_km:.1f} km")
        self.telemetry_bar.telemetry_widgets["snr"].setText(f"{s.estimated_snr:.1f} dB")
        self.telemetry_bar.telemetry_widgets["prf"].setText(f"{s.radar.prf:.0f} Hz")
        self.telemetry_bar.telemetry_widgets["blips"].setText(str(s.recent_blip_count))
        self.telemetry_bar.telemetry_widgets["mode"].setText(s.radar.mode.upper())
        
        # Status
        if s.is_target_illuminated():
            self.telemetry_bar.status_label.setText("● TRACKING")
            self.telemetry_bar.status_label.setStyleSheet("color: #00ff00; font-weight: 700; font-size: 11px;")
        else:
            self.telemetry_bar.status_label.setText("● SCANNING")
            self.telemetry_bar.status_label.setStyleSheet("color: #00bfff; font-weight: 700; font-size: 11px;")
        
        # Footer
        self.footer_label.setText(
            f"TIME:{s.radar.sim_time:7.1f}s | "
            f"TARGET: AZ={s.target.azimuth_deg:6.1f}° RNG={s.target.range_km:6.1f}km VEL={s.target.velocity_ms:4.0f}m/s | "
            f"WAVEFORM:{s.radar.waveform:12s}"
        )
        
        # Dock
        self.dock_items["SNR"].setText(f"{s.estimated_snr:.1f} dB")
        self.dock_items["BLIPS (10s)"].setText(str(s.recent_blip_count))
        self.dock_items["MTI"].setText("ON" if s.radar.mti_enabled else "OFF")
        self.dock_items["CFAR"].setText(f"{s.radar.cfar_threshold:.1f} dB")
    
    def open_module(self, key: str):
        """Open module."""
        from modules.military_clock import MilitaryClockPopup
        from modules.military_wfg import MilitaryWFGPopup
        from modules.military_tx import MilitaryTXPopup
        from modules.military_scop import MilitarySCOPPopup
        from modules.military_tdr import MilitaryTDRPopup
        from modules.env_module import EnvPopup
        from modules.rx_module import RxPopup
        from modules.tsr_module import TSRPopup
        
        modules = {
            'clock': MilitaryClockPopup,
            'wfg': MilitaryWFGPopup,
            'tx': MilitaryTXPopup,
            'env': EnvPopup,
            'rx': RxPopup,
            'tsr': TSRPopup,
            'tdr': MilitaryTDRPopup,
            'scop': MilitarySCOPPopup,
        }
        
        if key in modules:
            if key not in self.popups or not self.popups[key].isVisible():
                self.popups[key] = modules[key](self)
            self.popups[key].show()
            self.popups[key].raise_()
            self.popups[key].activateWindow()
    
    def closeEvent(self, event):
        """Close."""
        for popup in self.popups.values():
            popup.close()
        self.timer.stop()
        event.accept()

