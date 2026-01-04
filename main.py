#!/usr/bin/env python3
"""
Eagle Lab - Interactive Educational Radar Simulator
====================================================
Entry point for the application.

Run with: python main.py

Author: Eagle Lab Development Team
Version: 2.0 (Modular Refactored)
"""

import sys
import os

# Add the project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt

from ui.military_dashboard import MilitaryMainWindow
from ui.military_style import configure_military_matplotlib
from simulation_core import get_simulation
import config as cfg


def setup_application() -> QApplication:
    """Initialize and configure the Qt application."""
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Eagle Lab")
    app.setApplicationVersion("3.0")
    app.setOrganizationName("Eagle Lab Team")
    
    return app


def main():
    """Main entry point for Eagle Lab."""
    print("=" * 60)
    print("  EAGLE LAB - MILITARY STANDARD EDITION v3.0")
    print("=" * 60)
    print(f"  Antenna Rotation: {cfg.ANTENNA_RPM} RPM ({cfg.ANTENNA_ROTATION_PERIOD:.0f}s/rev)")
    print(f"  Target Speed: {cfg.TARGET_SPEED_MS} m/s")
    print(f"  Figure-8 Period: {cfg.FIGURE8_PERIOD}s")
    print(f"  Time Acceleration: {cfg.TIME_ACCELERATION}x")
    print("=" * 60)
    print()
    
    # Configure matplotlib for military oscilloscope style
    configure_military_matplotlib()
    
    # Initialize Qt application
    app = setup_application()
    
    # Initialize simulation (singleton)
    sim = get_simulation()
    print(f"[SIM] Simulation initialized")
    print(f"[SIM] Default PRF: {sim.radar.prf} Hz")
    print(f"[SIM] Max Range: {sim.radar.r_max:.1f} km")
    print()
    
    # Create and show military main window
    window = MilitaryMainWindow()
    window.show()
    
    print("[UI] Military standard interface ready")
    print("[UI] Click schematic blocks to open analyzers")
    print()
    
    # Run event loop
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

