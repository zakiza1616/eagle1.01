"""
Eagle Lab - UI Styling
======================
Dark/Light theme styling for PyQt6 widgets and matplotlib.
"""

from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt

# =============================================================================
# COLORS
# =============================================================================
COLORS = {
    'background': '#1a1a2e',
    'surface': '#16213e',
    'border': '#0f3460',
    'primary': '#00ff88',
    'accent': '#e94560',
    'warning': '#ffaa00',
    'text': '#00ff88',
    'text_dim': '#888888',
    'error': '#ff4444',
}

# =============================================================================
# MAIN STYLESHEET (Enhanced Dark Cyberpunk Theme)
# =============================================================================
DARK_STYLE = """
QMainWindow, QDialog, QWidget {
    background-color: #0b0b18;
    color: #00ff9d;
    font-family: 'Segoe UI', 'Roboto', 'Helvetica Neue', sans-serif;
}

QDockWidget {
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
    color: #00ff9d;
    font-weight: bold;
    font-size: 13px;
    background-color: #12122b;
    border: 1px solid #1f1f45;
}

QDockWidget::title {
    background: #12122b;
    padding-left: 10px;
    padding-top: 4px;
}

QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1a3a, stop:1 #11112b);
    color: #00ff9d;
    border: 1px solid #2a2a5a;
    border-radius: 6px;
    padding: 12px 20px;
    font-size: 14px;
    font-weight: 600;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #22224a, stop:1 #1a1a3a);
    border-color: #00ff9d;
    color: #ffffff;
}

QPushButton:pressed {
    background: #00ff9d;
    color: #0b0b18;
}

QLabel {
    color: #e94560;
    font-size: 13px;
}

QLabel#title {
    font-size: 28px;
    font-weight: 800;
    color: #00ff9d;
    letter-spacing: 2px;
    padding: 10px;
    background: transparent;
}

QLabel#metrics_header {
    color: #6c6c9c;
    font-weight: 800;
    font-size: 11px;
    margin-bottom: 5px;
    text-transform: uppercase;
}

QLabel#subtitle {
    color: #6c6c9c;
    font-size: 14px;
    font-weight: 400;
}

QLabel#status {
    color: #00ff9d;
    font-size: 12px;
    padding: 8px 15px;
    background-color: #12122b;
    border: 1px solid #1f1f45;
    border-radius: 4px;
}

QSlider::groove:horizontal {
    border: 1px solid #1f1f45;
    height: 6px;
    background: #0b0b18;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5, stop:0 #00ff9d, stop:1 #00cc7a);
    border: 1px solid #00ff9d;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
}

QSlider::sub-page:horizontal {
    background: #00ff9d;
    border-radius: 3px;
}

QComboBox {
    background-color: #12122b;
    color: #00ff9d;
    border: 1px solid #1f1f45;
    border-radius: 4px;
    padding: 6px 10px;
    min-width: 100px;
}

QComboBox:hover {
    border-color: #00ff9d;
}

QGroupBox {
    color: #e94560;
    border: 1px solid #1f1f45;
    border-radius: 6px;
    margin-top: 20px;
    padding-top: 15px;
    font-weight: 700;
    text-transform: uppercase;
    font-size: 11px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    background-color: #0b0b18;
}

QFrame#block_frame {
    background-color: #12122b;
    border: 1px solid #1f1f45;
    border-radius: 10px;
}

QFrame#block_frame:hover {
    border-color: #00ff9d;
    background-color: #161635;
}

QFrame#top_bar {
    background-color: #12122b;
    border-bottom: 1px solid #1f1f45;
}
"""


# =============================================================================
# MATPLOTLIB STYLE (Professional MATLAB-like White Background)
# =============================================================================
def configure_matplotlib_style():
    """Configure matplotlib for professional MATLAB-style white background plots."""
    import matplotlib.pyplot as plt
    
    plt.style.use('default')  # Reset to default first
    
    plt.rcParams.update({
        # Figure
        'figure.facecolor': 'white',
        'figure.edgecolor': 'white',
        'figure.dpi': 100,
        
        # Axes
        'axes.facecolor': 'white',
        'axes.edgecolor': '#333333',
        'axes.labelcolor': '#333333',
        'axes.titlecolor': '#000000',
        'axes.grid': True,
        'axes.axisbelow': True,
        'axes.linewidth': 1.0,
        
        # Grid
        'grid.color': '#cccccc',
        'grid.linestyle': '--',
        'grid.linewidth': 0.8,
        'grid.alpha': 0.7,
        
        # Ticks
        'xtick.color': '#333333',
        'ytick.color': '#333333',
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,
        
        # Text
        'text.color': '#333333',
        
        # Legend
        'legend.facecolor': 'white',
        'legend.edgecolor': '#cccccc',
        'legend.labelcolor': '#333333',
        'legend.fontsize': 9,
        'legend.framealpha': 0.9,
        
        # Font
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
        'font.size': 10,
        'axes.titlesize': 12,
        'axes.labelsize': 10,
        'axes.titleweight': 'bold',
        
        # Lines
        'lines.linewidth': 1.5,
        'lines.markersize': 6,
    })


# Standard engineering colors
PLOT_COLORS = {
    'blue': '#0066CC',
    'red': '#CC0000',
    'green': '#009900',
    'orange': '#FF6600',
    'purple': '#6600CC',
    'cyan': '#00AACC',
    'black': '#000000',
    'gray': '#666666',
}

# =============================================================================
# QT PALETTES (Dark / Light) FOR APP-WIDE THEME TOGGLE
# =============================================================================
def get_dark_palette() -> QPalette:
    """Return a QPalette configured for dark theme."""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor('#1a1a2e'))
    palette.setColor(QPalette.ColorRole.WindowText, QColor('#00ff88'))
    palette.setColor(QPalette.ColorRole.Base, QColor('#16213e'))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor('#0f3460'))
    palette.setColor(QPalette.ColorRole.Text, QColor('#00ff88'))
    palette.setColor(QPalette.ColorRole.Button, QColor('#16213e'))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor('#00ff88'))
    palette.setColor(QPalette.ColorRole.Highlight, QColor('#e94560'))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor('#ffffff'))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor('#666666'))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor('#666666'))
    return palette


def get_light_palette() -> QPalette:
    """Return a QPalette configured for light theme."""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor('#f5f5f5'))
    palette.setColor(QPalette.ColorRole.WindowText, QColor('#1a1a1a'))
    palette.setColor(QPalette.ColorRole.Base, QColor('#ffffff'))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor('#e8e8e8'))
    palette.setColor(QPalette.ColorRole.Text, QColor('#1a1a1a'))
    palette.setColor(QPalette.ColorRole.Button, QColor('#ffffff'))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor('#1a1a1a'))
    palette.setColor(QPalette.ColorRole.Highlight, QColor('#0066CC'))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor('#ffffff'))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor('#999999'))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor('#999999'))
    return palette


def apply_theme(app, theme: str) -> None:
    """Apply dark or light palette to the Qt application."""
    theme = theme.lower()
    if theme == 'light':
        palette = get_light_palette()
    else:
        palette = get_dark_palette()
    app.setPalette(palette)

