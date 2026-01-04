"""
Eagle Lab - Military Base Module
=================================
Base class for all military-standard analyzer windows.
"""

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from ui.military_style import MILITARY_STYLE
from simulation_core import get_simulation


class MilitaryBaseModule(QDialog):
    """Base class for military-standard analyzer modules."""
    
    def __init__(self, title: str, subtitle: str, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle(f"Eagle Lab - {title}")
        self.resize(1200, 800)  # Default size for 1080p screens
        self.setStyleSheet(MILITARY_STYLE)
        
        # Center on screen
        self._center_on_screen()
        
        self.sim = get_simulation()
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = self._create_header(title, subtitle)
        main_layout.addWidget(header)
        
        # Content
        content = QFrame()
        content.setStyleSheet("background: #121212;")
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        self.content_layout.setSpacing(15)
        
        main_layout.addWidget(content, 1)
        
        # Setup specific content
        self.setup_content()
    
    def _center_on_screen(self):
        """Center window on screen (military requirement)."""
        qr = self.frameGeometry()
        cp = self.screen().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())
    
    def _create_header(self, title: str, subtitle: str) -> QFrame:
        """Create military-style header."""
        header = QFrame()
        header.setObjectName("toolbar")
        header.setFixedHeight(60)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 10, 20, 10)
        
        # Title
        title_layout = QVBoxLayout()
        
        title_label = QLabel(title.upper())
        title_label.setStyleSheet("""
            font-size: 16px;
            font-weight: 700;
            color: #ffffff;
            text-transform: uppercase;
            letter-spacing: 2px;
        """)
        
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("""
            font-size: 11px;
            color: #b0b0b0;
            text-transform: uppercase;
        """)
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)
        
        layout.addLayout(title_layout)
        layout.addStretch()
        
        # Status
        self.status_label = QLabel("● ACTIVE")
        self.status_label.setObjectName("status_active")
        layout.addWidget(self.status_label)
        
        return header
    
    def create_oscilloscope_canvas(self, figsize=(12, 8)):
        """Create oscilloscope-style canvas (black bg, green grid, yellow trace)."""
        figure = Figure(figsize=figsize, dpi=100)
        figure.patch.set_facecolor('#000000')
        canvas = FigureCanvas(figure)
        canvas.setStyleSheet("border: 1px solid #404040;")
        return figure, canvas
    
    def setup_content(self):
        """Override in subclasses."""
        pass
    
    def update_plots(self):
        """Override in subclasses."""
        pass

