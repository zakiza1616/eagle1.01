# 🦅 Eagle Lab v3.0 - Professional Radar Simulator

[![Version](https://img.shields.io/badge/version-3.0-blue.svg)](https://github.com/eaglelab/radar-sim)
[![Python](https://img.shields.io/badge/python-3.9+-green.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)

An advanced, interactive radar signal processing simulator with a modern professional interface. Eagle Lab provides comprehensive visualization of the complete radar processing chain from timing generation to target tracking display.

## ✨ Features

### 🎨 Modern Professional Interface
- **Glassmorphism Design**: Sleek dark theme with semi-transparent cards and smooth gradients
- **Real-Time Metrics Dashboard**: Live telemetry cards showing antenna azimuth, target range, SNR, PRF, and detections
- **Interactive Block Diagram**: Click-through cards for each processing stage
- **Dockable Diagnostics Panel**: Resizable, floating metrics panel
- **Responsive Layout**: Fluid design that adapts to different screen sizes

### 📊 Advanced Visualizations
- **MATLAB-Style Professional Plots**: Clean white backgrounds, professional color schemes
- **Auto-Zoom Capabilities**: Intelligent viewport adjustment based on target distance
- **Real-Time SNR Tracking**: 120-second historical SNR curves
- **CFAR Heatmap**: Temporal history of detection processing
- **Phosphor Persistence**: Realistic CRT-style PPI display with fading trails

### ⚙️ Radar Processing Chain

| Module | Icon | Function | Key Features |
|--------|------|----------|--------------|
| **CLOCK** | ⏱️ | Timing & Sync | PRF control (200-800 Hz), Fixed/Interleaved modes, PRI calculation |
| **WFG** | 📊 | Waveform Generator | Chirp-Up/Down/Rectangular, Spectrograms, Time-Bandwidth product |
| **TX** | 📡 | Transmitter | 32 kW high-power, Carrier visualization (5 MHz visual frequency) |
| **ANTENNA** | 📻 | Antenna & Environment | 6 RPM rotation, Tactical map, Figure-8 target, RCS fluctuation |
| **RX** | 📥 | Receiver | Echo in thermal noise, Adjustable noise figure, SNR analysis |
| **TSR** | 🔬 | Signal Processor | MTI filtering, CFAR detection, Matched filter, Clutter suppression |
| **TDR** | 🎯 | Tracker | Kalman filtering, Validation gating, Track association |
| **SCOP** | 🖥️ | PPI Display | Polar display, Phosphor persistence (6s fade), Detection history |

## 🚀 Installation

### Requirements
- **Python 3.9+** (Tested on 3.13)
- **Windows, macOS, or Linux**

### Quick Start

```bash
# Clone the repository
git clone https://github.com/eaglelab/radar-sim.git
cd radar-sim

# Install dependencies
pip install -r requirements.txt

# Run the simulator
python main.py
```

### Dependencies
```
PyQt6>=6.4.0
matplotlib>=3.7.0
numpy>=1.24.0
scipy>=1.10.0
```

## 📖 Usage Guide

### Starting the Simulator

```bash
python main.py
```

Or with Python 3.13:
```bash
py -3.13 main.py
```

### Interface Overview

1. **Top Bar**: Shows system status (ACTIVE/TRACKING/SCANNING) and theme selector
2. **Metrics Dashboard**: Five real-time telemetry cards
3. **Block Diagram**: Eight clickable processing stage cards
4. **Diagnostics Panel**: Dockable right-side panel with detailed metrics
5. **Status Footer**: Continuous simulation state information

### Keyboard Shortcuts

- **Module Windows**: Click any block card to open its analyzer
- **Theme Switch**: Use dropdown in top bar
- **Dock Panel**: Drag to float or redock

### Realistic Parameters

The simulator uses physically accurate parameters:

- **Antenna Rotation**: 6 RPM (10 seconds per revolution)
- **Target Speed**: 300 m/s (~Mach 0.9)
- **Figure-8 Pattern**: 120-second complete cycle
- **PRF Range**: 200-800 Hz (adjustable)
- **Carrier Frequency**: 9.4 GHz (X-band)
- **Peak Power**: 32 kW

## 🎓 Educational Topics

### Radar Fundamentals
- **Timing & PRF**: Pulse Repetition Frequency, PRI, range ambiguity (R_max = c/(2·PRF))
- **Waveform Design**: Linear Frequency Modulation (LFM), chirp compression
- **Radar Equation**: Target RCS, range dependency, SNR calculations

### Signal Processing
- **Matched Filtering**: Pulse compression for range resolution
- **MTI (Moving Target Indication)**: Clutter rejection for stationary returns
- **CFAR (Constant False Alarm Rate)**: Adaptive thresholding

### Tracking & Display
- **Kalman Filtering**: State estimation and prediction
- **Data Association**: Gating and nearest-neighbor selection
- **PPI Display**: Plan Position Indicator with phosphor persistence

## 🏗️ Architecture

```
Eagle_Lab/
├── main.py                    # Entry point
├── config.py                  # Physical constants
├── simulation_core.py         # Physics engine
│
├── ui/
│   ├── main_window_modern.py  # Modern main dashboard
│   ├── modern_style.py        # Glassmorphism theme
│   └── plotting_utils.py      # Matplotlib helpers
│
└── modules/
    ├── clock_module.py        # Timing diagrams
    ├── wfg_module.py          # Waveform visualization
    ├── tx_module.py           # Transmitter scope
    ├── env_module.py          # Tactical map
    ├── rx_module.py           # Receiver analysis
    ├── tsr_module.py          # Signal processing
    ├── tdr_module.py          # Tracker visualization
    └── scop_module.py         # PPI display
```

## 🔧 Configuration

Edit `config.py` to modify simulation parameters:

```python
# Antenna
ANTENNA_RPM = 6.0
BEAM_WIDTH = 3.5  # degrees

# Target
TARGET_SPEED_MS = 300.0  # m/s
FIGURE8_PERIOD = 120.0   # seconds

# Timing
DEFAULT_PRF = 500.0  # Hz
TIME_ACCELERATION = 1.0  # Real-time
```

## 📊 Performance Optimization

- **Adaptive Throttling**: Heavy plots refresh at reduced rates when multiple windows are open
- **Smart Caching**: Simulation state updates independently of UI refresh
- **Visibility Detection**: Hidden windows skip rendering

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by professional radar systems and MATLAB signal processing toolbox
- Modern UI design based on glassmorphism principles
- Educational content aligned with IEEE radar engineering standards

## 📧 Contact

Eagle Lab Team - eagle.lab@example.com

Project Link: [https://github.com/eaglelab/radar-sim](https://github.com/eaglelab/radar-sim)

---

**Made with ❤️ for radar engineering education**
