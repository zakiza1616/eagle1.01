"""
Eagle Lab - Plotting Utilities
==============================
Helper functions for embedding Matplotlib in PyQt6.
"""

from typing import Tuple, Optional, List
import numpy as np

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar

from PyQt6.QtWidgets import QWidget, QVBoxLayout

from .modern_style import PLOT_COLORS_MODERN, configure_modern_matplotlib

# Initialize matplotlib style
configure_modern_matplotlib()


class EmbeddedPlot(QWidget):
    """A widget containing an embedded matplotlib figure."""
    
    def __init__(self, figsize: Tuple[float, float] = (10, 6), 
                 with_toolbar: bool = False, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.figure = Figure(figsize=figsize, dpi=100)
        self.figure.patch.set_facecolor('#ffffff')
        
        self.canvas = FigureCanvas(self.figure)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        if with_toolbar:
            self.toolbar = NavigationToolbar(self.canvas, self)
            layout.addWidget(self.toolbar)
        
        layout.addWidget(self.canvas)
    
    def clear(self) -> None:
        """Clear all axes in the figure."""
        self.figure.clear()
    
    def refresh(self) -> None:
        """Redraw the canvas."""
        self.canvas.draw()


def setup_axis_style(ax, title: str, xlabel: str, ylabel: str,
                     show_grid: bool = True, legend: bool = False) -> None:
    """
    Apply consistent modern professional formatting to an axis.
    
    Args:
        ax: Matplotlib axis
        title: Plot title (will be bold)
        xlabel: X-axis label with units
        ylabel: Y-axis label with units
        show_grid: Whether to show grid
        legend: Whether to show legend
    """
    ax.set_title(title, fontweight='bold', fontsize=13, color='#0f172a', pad=15)
    ax.set_xlabel(xlabel, fontweight='600', fontsize=11, color='#1e293b')
    ax.set_ylabel(ylabel, fontweight='600', fontsize=11, color='#1e293b')
    
    if show_grid:
        ax.grid(True, which='both', linestyle='-', linewidth=0.8, alpha=0.6, color='#e2e8f0')
    
    if legend:
        leg = ax.legend(loc='best', framealpha=0.95, edgecolor='#cbd5e1', shadow=True)
        leg.get_frame().set_facecolor('#ffffff')
    
    # Ensure white background
    ax.set_facecolor('#f8fafc')
    
    # Professional axis lines
    for spine in ax.spines.values():
        spine.set_color('#cbd5e1')
        spine.set_linewidth(1.2)


def create_timing_plot(ax, t: np.ndarray, signal: np.ndarray, 
                       color: str = 'primary', label: str = None,
                       fill: bool = False, fill_alpha: float = 0.2) -> None:
    """
    Create a step plot for timing diagrams.
    
    Args:
        ax: Matplotlib axis
        t: Time array
        signal: Signal array (0s and 1s)
        color: Line color (from PLOT_COLORS_MODERN or any valid color)
        label: Line label for legend
        fill: Whether to fill under the curve
        fill_alpha: Fill transparency
    """
    line_color = PLOT_COLORS_MODERN.get(color, color)
    
    ax.step(t, signal, where='post', color=line_color, linewidth=2.5, label=label)
    
    if fill:
        ax.fill_between(t, 0, signal, alpha=fill_alpha, color=line_color, step='post')


def annotate_region(ax, x_start: float, x_end: float, y_level: float,
                    label: str, color: str = 'accent') -> None:
    """
    Add a double-headed arrow annotation for a region.
    
    Args:
        ax: Matplotlib axis
        x_start: Start x position
        x_end: End x position
        y_level: Y position for the annotation
        label: Text label
        color: Arrow and text color
    """
    arrow_color = PLOT_COLORS_MODERN.get(color, color)
    
    ax.annotate('', xy=(x_end, y_level), xytext=(x_start, y_level),
                arrowprops=dict(arrowstyle='<->', color=arrow_color, lw=2.5))
    ax.text((x_start + x_end) / 2, y_level + 0.1, label,
            ha='center', color=arrow_color, fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=arrow_color, alpha=0.9))


def shade_region(ax, x_start: float, x_end: float, 
                 color: str = 'danger', alpha: float = 0.2,
                 label: Optional[str] = None) -> None:
    """
    Shade a vertical region on the plot.
    
    Args:
        ax: Matplotlib axis
        x_start: Start x position
        x_end: End x position
        color: Fill color
        alpha: Fill transparency
        label: Optional label for legend
    """
    fill_color = PLOT_COLORS_MODERN.get(color, color)
    ymin, ymax = ax.get_ylim()
    ax.axvspan(x_start, x_end, alpha=alpha, color=fill_color, label=label)


def add_arrow_annotation(ax, xy: Tuple[float, float], xytext: Tuple[float, float],
                         text: str, color: str = 'success') -> None:
    """
    Add an arrow pointing to a feature with text.
    
    Args:
        ax: Matplotlib axis
        xy: Target point (arrow tip)
        xytext: Text position (arrow tail)
        text: Annotation text
        color: Arrow and text color
    """
    arrow_color = PLOT_COLORS_MODERN.get(color, color)
    
    ax.annotate(text, xy=xy, xytext=xytext,
                fontsize=11, fontweight='bold', color=arrow_color,
                bbox=dict(boxstyle='round,pad=0.6', facecolor='white', edgecolor=arrow_color, alpha=0.9),
                arrowprops=dict(arrowstyle='->', color=arrow_color, lw=2, connectionstyle="arc3,rad=0.3"))

