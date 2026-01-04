"""
Eagle Lab - Modern Professional Style
======================================
Premium dark theme with glassmorphism and modern design principles.
"""

# Modern Color Palette - Professional Radar Theme
COLORS = {
    'bg_dark': '#0a0e27',
    'bg_medium': '#141b2d',
    'bg_light': '#1f2937',
    'surface': '#1a1f35',
    'surface_hover': '#242b42',
    'border': '#2d3748',
    'border_active': '#00d9ff',
    
    'primary': '#00d9ff',
    'primary_glow': '#00fff2',
    'secondary': '#7c3aed',
    'accent': '#f59e0b',
    'success': '#10b981',
    'warning': '#f59e0b',
    'danger': '#ef4444',
    
    'text_primary': '#f8fafc',
    'text_secondary': '#94a3b8',
    'text_dim': '#64748b',
}

# Premium Modern Stylesheet
MODERN_STYLE = """
/* ==================== GLOBAL ==================== */
QMainWindow, QDialog, QWidget {
    background-color: #0a0e27;
    color: #f8fafc;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    font-size: 13px;
}

/* ==================== BUTTONS ==================== */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(0, 217, 255, 0.15),
                stop:1 rgba(0, 217, 255, 0.05));
    color: #00d9ff;
    border: 1.5px solid rgba(0, 217, 255, 0.3);
    border-radius: 8px;
    padding: 14px 24px;
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(0, 217, 255, 0.25),
                stop:1 rgba(0, 217, 255, 0.15));
    border-color: #00d9ff;
    color: #ffffff;
}

QPushButton:pressed {
    background: rgba(0, 217, 255, 0.3);
    border-color: #00fff2;
}

QPushButton:disabled {
    background: rgba(45, 55, 72, 0.3);
    color: #64748b;
    border-color: #2d3748;
}

/* ==================== LABELS ==================== */
QLabel {
    color: #f8fafc;
    background: transparent;
}

QLabel#title {
    font-size: 32px;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: -0.5px;
}

QLabel#subtitle {
    font-size: 14px;
    color: #94a3b8;
    font-weight: 400;
}

QLabel#section_title {
    font-size: 11px;
    font-weight: 700;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* ==================== GROUP BOX ==================== */
QGroupBox {
    background: rgba(26, 31, 53, 0.4);
    border: 1px solid #2d3748;
    border-radius: 10px;
    margin-top: 24px;
    padding: 20px 15px 15px 15px;
    font-weight: 600;
    font-size: 12px;
    color: #94a3b8;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    top: 8px;
    padding: 0 8px;
    background: #0a0e27;
    color: #00d9ff;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ==================== SLIDERS ==================== */
QSlider::groove:horizontal {
    background: #1f2937;
    height: 4px;
    border-radius: 2px;
    border: 1px solid #2d3748;
}

QSlider::handle:horizontal {
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                fx:0.5, fy:0.5,
                stop:0 #00fff2, stop:0.5 #00d9ff, stop:1 #0099cc);
    width: 18px;
    height: 18px;
    margin: -8px 0;
    border-radius: 9px;
    border: 2px solid rgba(0, 217, 255, 0.5);
}

QSlider::handle:horizontal:hover {
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                fx:0.5, fy:0.5,
                stop:0 #ffffff, stop:0.5 #00fff2, stop:1 #00d9ff);
    border-color: #00fff2;
}

QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #00d9ff, stop:1 #7c3aed);
    border-radius: 2px;
}

/* ==================== COMBO BOX ==================== */
QComboBox {
    background: #1a1f35;
    color: #f8fafc;
    border: 1px solid #2d3748;
    border-radius: 6px;
    padding: 8px 12px;
    min-width: 120px;
}

QComboBox:hover {
    border-color: #00d9ff;
    background: #242b42;
}

QComboBox::drop-down {
    border: none;
    width: 25px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #94a3b8;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background: #1a1f35;
    border: 1px solid #2d3748;
    selection-background-color: rgba(0, 217, 255, 0.2);
    selection-color: #ffffff;
    color: #f8fafc;
    outline: none;
}

/* ==================== CHECKBOX ==================== */
QCheckBox {
    color: #f8fafc;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #2d3748;
    border-radius: 4px;
    background: #1a1f35;
}

QCheckBox::indicator:hover {
    border-color: #00d9ff;
}

QCheckBox::indicator:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #00d9ff, stop:1 #7c3aed);
    border-color: #00d9ff;
}

/* ==================== FRAMES ==================== */
QFrame#card {
    background: rgba(26, 31, 53, 0.6);
    border: 1px solid #2d3748;
    border-radius: 12px;
}

QFrame#card:hover {
    background: rgba(36, 43, 66, 0.6);
    border-color: rgba(0, 217, 255, 0.4);
}

QFrame#top_bar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(20, 27, 45, 0.95),
                stop:1 rgba(10, 14, 39, 0.95));
    border-bottom: 1px solid #2d3748;
}

QFrame#metrics_panel {
    background: rgba(26, 31, 53, 0.8);
    border: 1px solid #2d3748;
    border-radius: 8px;
    padding: 4px;
}

/* ==================== DOCK WIDGET ==================== */
QDockWidget {
    color: #f8fafc;
    font-weight: 600;
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
}

QDockWidget::title {
    background: rgba(26, 31, 53, 0.9);
    border: 1px solid #2d3748;
    border-bottom: 2px solid #00d9ff;
    padding: 8px;
    text-align: left;
}

/* ==================== SCROLL BAR ==================== */
QScrollBar:vertical {
    background: #141b2d;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #2d3748;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #00d9ff;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* ==================== STATUS LABELS ==================== */
QLabel#metric_value {
    background: transparent;
    border: none;
    padding: 0px;
    font-size: 16px;
    font-weight: 700;
    color: #00d9ff;
}

QLabel#metric_label {
    color: #64748b;
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QLabel#status_active {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.4);
    border-radius: 4px;
    padding: 4px 12px;
    color: #10b981;
    font-weight: 700;
}

QLabel#status_inactive {
    background: rgba(100, 116, 139, 0.15);
    border: 1px solid rgba(100, 116, 139, 0.3);
    border-radius: 4px;
    padding: 4px 12px;
    color: #64748b;
    font-weight: 700;
}
"""

# Light theme for matplotlib plots
def configure_modern_matplotlib():
    """Configure matplotlib with modern professional style."""
    import matplotlib.pyplot as plt
    
    plt.style.use('default')
    
    plt.rcParams.update({
        # Figure
        'figure.facecolor': '#ffffff',
        'figure.edgecolor': '#e2e8f0',
        'figure.dpi': 100,
        
        # Axes
        'axes.facecolor': '#f8fafc',
        'axes.edgecolor': '#cbd5e1',
        'axes.labelcolor': '#1e293b',
        'axes.titlecolor': '#0f172a',
        'axes.grid': True,
        'axes.axisbelow': True,
        'axes.linewidth': 1.2,
        'axes.titlesize': 13,
        'axes.titleweight': 'bold',
        'axes.labelsize': 11,
        'axes.labelweight': '600',
        
        # Grid
        'grid.color': '#e2e8f0',
        'grid.linestyle': '-',
        'grid.linewidth': 0.8,
        'grid.alpha': 0.6,
        
        # Ticks
        'xtick.color': '#475569',
        'ytick.color': '#475569',
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,
        
        # Text
        'text.color': '#1e293b',
        'font.family': 'sans-serif',
        'font.sans-serif': ['Inter', 'SF Pro Display', 'Segoe UI', 'Roboto', 'Arial'],
        'font.size': 11,
        
        # Legend
        'legend.facecolor': '#ffffff',
        'legend.edgecolor': '#cbd5e1',
        'legend.labelcolor': '#1e293b',
        'legend.fontsize': 10,
        'legend.framealpha': 0.95,
        'legend.shadow': True,
        
        # Lines
        'lines.linewidth': 2.0,
        'lines.markersize': 6,
    })

# Professional color scheme for plots
PLOT_COLORS_MODERN = {
    'primary': '#00d9ff',
    'secondary': '#7c3aed',
    'accent': '#f59e0b',
    'success': '#10b981',
    'danger': '#ef4444',
    'warning': '#f59e0b',
    'info': '#3b82f6',
    
    'blue': '#3b82f6',
    'indigo': '#6366f1',
    'purple': '#7c3aed',
    'pink': '#ec4899',
    'red': '#ef4444',
    'orange': '#f59e0b',
    'yellow': '#eab308',
    'green': '#10b981',
    'teal': '#14b8a6',
    'cyan': '#06b6d4',
    
    'gray': '#64748b',
    'slate': '#475569',
}

