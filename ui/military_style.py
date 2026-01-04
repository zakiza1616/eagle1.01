"""
Eagle Lab - Military/Professional Style
========================================
Command & Control aesthetic - No sci-fi elements.
"""

# Military Color Palette
MILITARY_COLORS = {
    'bg_primary': '#121212',      # Matte black
    'bg_secondary': '#2d2d2d',    # Gunmetal grey
    'bg_tertiary': '#1a1a1a',     # Darker variant
    'text_primary': '#e0e0e0',    # Off-white
    'text_secondary': '#b0b0b0',  # Grey text
    'text_dim': '#707070',        # Dim grey
    
    # Functional colors
    'amber': '#ffa500',           # Warning/Caution
    'cyan': '#00bfff',            # Information
    'green': '#00ff00',           # Active/Good
    'red': '#ff3030',             # Alert/Danger
    'yellow': '#ffff00',          # Highlight
    'white': '#ffffff',           # Pure white for critical info
}

# Military Standard Stylesheet
MILITARY_STYLE = """
/* ==================== GLOBAL ==================== */
QMainWindow, QDialog, QWidget {
    background-color: #121212;
    color: #e0e0e0;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
}

/* ==================== BUTTONS ==================== */
QPushButton {
    background-color: #2d2d2d;
    color: #e0e0e0;
    border: 1px solid #404040;
    border-radius: 0px;
    padding: 8px 16px;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
}

QPushButton:hover {
    background-color: #3a3a3a;
    border-color: #00bfff;
}

QPushButton:pressed {
    background-color: #1a1a1a;
    border-color: #00ff00;
}

QPushButton:disabled {
    background-color: #1a1a1a;
    color: #505050;
    border-color: #303030;
}

/* ==================== LABELS ==================== */
QLabel {
    color: #e0e0e0;
    background: transparent;
}

QLabel#title {
    font-size: 16px;
    font-weight: 700;
    color: #ffffff;
    text-transform: uppercase;
    letter-spacing: 2px;
}

QLabel#subtitle {
    font-size: 11px;
    color: #b0b0b0;
    text-transform: uppercase;
}

QLabel#data_value {
    font-family: 'Consolas', 'Roboto Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    color: #00bfff;
}

QLabel#data_label {
    font-size: 10px;
    color: #707070;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QLabel#status_active {
    color: #00ff00;
    font-weight: 700;
}

QLabel#status_warning {
    color: #ffa500;
    font-weight: 700;
}

QLabel#status_alert {
    color: #ff3030;
    font-weight: 700;
}

/* ==================== GROUP BOX ==================== */
QGroupBox {
    background-color: #1a1a1a;
    border: 1px solid #404040;
    border-radius: 0px;
    margin-top: 12px;
    padding: 12px 8px 8px 8px;
    font-weight: 600;
    font-size: 10px;
    color: #b0b0b0;
    text-transform: uppercase;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 8px;
    padding: 0 4px;
    background: #121212;
    color: #00bfff;
}

/* ==================== SLIDERS ==================== */
QSlider::groove:horizontal {
    background: #1a1a1a;
    height: 4px;
    border: 1px solid #404040;
    border-radius: 0px;
}

QSlider::handle:horizontal {
    background: #00bfff;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 0px;
    border: 1px solid #ffffff;
}

QSlider::sub-page:horizontal {
    background: #404040;
}

/* ==================== COMBO BOX ==================== */
QComboBox {
    background-color: #2d2d2d;
    color: #e0e0e0;
    border: 1px solid #404040;
    border-radius: 0px;
    padding: 6px 8px;
    min-width: 100px;
}

QComboBox:hover {
    border-color: #00bfff;
}

QComboBox::drop-down {
    border: none;
    width: 20px;
}

QComboBox QAbstractItemView {
    background-color: #2d2d2d;
    border: 1px solid #404040;
    selection-background-color: #404040;
    selection-color: #00bfff;
    color: #e0e0e0;
}

/* ==================== CHECKBOX ==================== */
QCheckBox {
    color: #e0e0e0;
    spacing: 6px;
}

QCheckBox::indicator {
    width: 14px;
    height: 14px;
    border: 1px solid #404040;
    border-radius: 0px;
    background: #1a1a1a;
}

QCheckBox::indicator:checked {
    background: #00ff00;
    border-color: #00ff00;
}

/* ==================== FRAMES ==================== */
QFrame#panel {
    background-color: #2d2d2d;
    border: 1px solid #404040;
    border-radius: 0px;
}

QFrame#toolbar {
    background-color: #1a1a1a;
    border-bottom: 1px solid #404040;
}

QFrame#block {
    background-color: #2d2d2d;
    border: 2px solid #404040;
    border-radius: 0px;
}

QFrame#block:hover {
    border-color: #00bfff;
}

/* ==================== DOCK WIDGET ==================== */
QDockWidget {
    color: #e0e0e0;
    font-weight: 600;
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
}

QDockWidget::title {
    background: #2d2d2d;
    border: 1px solid #404040;
    padding: 6px;
    text-align: left;
}

/* ==================== SCROLL BAR ==================== */
QScrollBar:vertical {
    background: #1a1a1a;
    width: 12px;
    border: 1px solid #404040;
}

QScrollBar::handle:vertical {
    background: #404040;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background: #00bfff;
}

/* ==================== TABLE ==================== */
QTableWidget {
    background-color: #121212;
    alternate-background-color: #1a1a1a;
    gridline-color: #404040;
    color: #e0e0e0;
    border: 1px solid #404040;
}

QTableWidget::item:selected {
    background-color: #404040;
    color: #00bfff;
}

QHeaderView::section {
    background-color: #2d2d2d;
    color: #b0b0b0;
    border: 1px solid #404040;
    padding: 4px;
    font-weight: 600;
    text-transform: uppercase;
}
"""

# Matplotlib Military Style
def configure_military_matplotlib():
    """Configure matplotlib for military/oscilloscope displays."""
    import matplotlib.pyplot as plt
    
    plt.style.use('default')
    
    plt.rcParams.update({
        # Dark military background
        'figure.facecolor': '#000000',
        'figure.edgecolor': '#404040',
        
        # Axes (oscilloscope style)
        'axes.facecolor': '#000000',
        'axes.edgecolor': '#00ff00',
        'axes.labelcolor': '#e0e0e0',
        'axes.titlecolor': '#00bfff',
        'axes.grid': True,
        'axes.axisbelow': True,
        'axes.linewidth': 1.0,
        
        # Grid (green phosphor style)
        'grid.color': '#003300',
        'grid.linestyle': '-',
        'grid.linewidth': 0.5,
        'grid.alpha': 0.5,
        
        # Ticks
        'xtick.color': '#00ff00',
        'ytick.color': '#00ff00',
        'xtick.labelsize': 9,
        'ytick.labelsize': 9,
        
        # Text
        'text.color': '#e0e0e0',
        'font.family': 'monospace',
        'font.monospace': ['Consolas', 'Courier New', 'DejaVu Sans Mono'],
        'font.size': 10,
        
        # Legend
        'legend.facecolor': '#1a1a1a',
        'legend.edgecolor': '#404040',
        'legend.labelcolor': '#e0e0e0',
        'legend.fontsize': 9,
        'legend.framealpha': 0.9,
        
        # Lines (oscilloscope traces)
        'lines.linewidth': 1.5,
        'lines.color': '#ffff00',  # Yellow trace default
    })

# Standard military plot colors
PLOT_COLORS_MILITARY = {
    'trace': '#ffff00',      # Yellow - Primary signal
    'trace2': '#00ff00',     # Green - Secondary signal
    'grid': '#003300',       # Dark green - Grid
    'cursor': '#ff0000',     # Red - Cursor/marker
    'trigger': '#00bfff',    # Cyan - Trigger level
    'warning': '#ffa500',    # Amber - Warning threshold
}

