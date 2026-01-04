"""
Eagle Lab - Base Module
=======================
Base class for all analyzer modules with modern styling.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QFrame, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from ui.modern_style import MODERN_STYLE
from simulation_core import get_simulation


class ModernBaseModule(QDialog):
    """Base class for all analyzer modules with modern professional styling."""
    
    def __init__(self, title: str, subtitle: str, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle(f"Eagle Lab - {title}")
        self.setMinimumSize(900, 650)
        self.resize(1200, 850)  # Default comfortable size
        self.setStyleSheet(MODERN_STYLE)
        
        self.sim = get_simulation()
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        self.header = self._create_header(title, subtitle)
        main_layout.addWidget(self.header)
        
        # Content area
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setContentsMargins(25, 25, 25, 25)
        self.content_layout.setSpacing(20)
        
        main_layout.addWidget(content_widget)
        
        # This will be overridden by subclasses
        self.setup_content()
    
    def _create_header(self, title: str, subtitle: str) -> QFrame:
        """Create modern header bar."""
        header = QFrame()
        header.setObjectName("top_bar")
        header.setFixedHeight(80)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(30, 0, 30, 0)
        
        # Title section
        title_layout = QVBoxLayout()
        
        title_label = QLabel(title.upper())
        title_label.setStyleSheet("""
            font-size: 20px;
            font-weight: 700;
            color: #00d9ff;
            letter-spacing: 1px;
        """)
        
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("""
            font-size: 13px;
            color: #94a3b8;
            margin-top: 4px;
        """)
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)
        title_layout.addStretch()
        
        layout.addLayout(title_layout)
        layout.addStretch()
        
        # Status indicator
        self.status_indicator = QLabel("● ACTIVE")
        self.status_indicator.setObjectName("status_active")
        layout.addWidget(self.status_indicator)
        
        return header
    
    def create_control_panel(self, title: str = "CONTROLS") -> QGroupBox:
        """Create a modern control panel group."""
        group = QGroupBox(title)
        group.setStyleSheet("""
            QGroupBox {
                font-size: 11px;
                font-weight: 700;
                color: #64748b;
                border: 1px solid #2d3748;
                border-radius: 10px;
                margin-top: 20px;
                padding: 15px;
                background: rgba(26, 31, 53, 0.4);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
                background: #0a0e27;
                color: #00d9ff;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
        """)
        return group
    
    def create_metric_label(self, text: str, is_value: bool = False) -> QLabel:
        """Create a styled metric label."""
        label = QLabel(text)
        if is_value:
            label.setObjectName("metric_value")
            label.setStyleSheet("""
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 rgba(0, 217, 255, 0.1),
                            stop:1 rgba(124, 58, 237, 0.1));
                border: 1px solid rgba(0, 217, 255, 0.3);
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                font-weight: 600;
                color: #00d9ff;
            """)
        else:
            label.setStyleSheet("""
                color: #64748b;
                font-size: 10px;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            """)
        return label
    
    def create_plot_canvas(self, figsize=(12, 8)) -> tuple:
        """Create matplotlib canvas with modern styling."""
        figure = Figure(figsize=figsize, dpi=100)
        figure.patch.set_facecolor('#ffffff')
        canvas = FigureCanvas(figure)
        
        # Add subtle border
        canvas.setStyleSheet("""
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
        """)
        
        return figure, canvas
    
    def setup_content(self):
        """Override this method in subclasses to add content."""
        pass
    
    def update_plots(self):
        """Override this method in subclasses to update plots."""
        pass

