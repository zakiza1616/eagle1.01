"""
Eagle Lab - Configuration & Physical Constants
===============================================
All radar system parameters and physical constants.
"""

# =============================================================================
# PHYSICAL CONSTANTS
# =============================================================================
C = 3e8  # Speed of light (m/s)
FC = 9.4e9  # Carrier frequency (X-band, 9.4 GHz)

# =============================================================================
# TRANSMITTER PARAMETERS
# =============================================================================
TX_POWER = 32000  # Peak power in Watts (32 kW)
TX_POWER_DBM = 10 * 3.010299957  # ~45 dBm

# =============================================================================
# PULSE PARAMETERS
# =============================================================================
TAU_LONG = 245e-6   # Long pulse width (245 µs)
TAU_SHORT = 15e-6   # Short pulse width (15 µs)
BANDWIDTH = 2e6     # Chirp bandwidth (2 MHz)

# Default PRF
DEFAULT_PRF = 350.0  # Hz
PRF_MIN = 200.0
PRF_MAX = 800.0

# =============================================================================
# ANTENNA PARAMETERS (REALISTIC)
# =============================================================================
ANTENNA_RPM = 6.0  # Rotations per minute
ANTENNA_ROTATION_PERIOD = 60.0 / ANTENNA_RPM  # 10 seconds per rotation
ANTENNA_SCAN_RATE = 360.0 / ANTENNA_ROTATION_PERIOD  # 36 degrees/second
BEAM_WIDTH = 3.5  # Degrees (3dB beamwidth)

# =============================================================================
# TARGET PARAMETERS (REALISTIC)
# =============================================================================
TARGET_SPEED_MS = 300.0  # m/s (~Mach 0.9, fast aircraft)
TARGET_SPEED_KMS = TARGET_SPEED_MS / 1000.0  # km/s

# Figure-8 pattern parameters
FIGURE8_CENTER_X = 150.0  # km (East-West center)
FIGURE8_CENTER_Y = 120.0  # km (North-South center)
FIGURE8_SCALE_X = 40.0    # km (horizontal extent)
FIGURE8_SCALE_Y = 30.0    # km (vertical extent)
FIGURE8_PERIOD = 120.0    # seconds for one complete figure-8

# =============================================================================
# DISPLAY PARAMETERS
# =============================================================================
MAX_DISPLAY_RANGE = 400.0  # km

# =============================================================================
# SCOP (PPI) PARAMETERS
# =============================================================================
PHOSPHOR_BRIGHT_TIME = 1.0   # seconds at full brightness
PHOSPHOR_FADE_TIME = 5.0     # seconds to fade to black
PHOSPHOR_TOTAL_TIME = PHOSPHOR_BRIGHT_TIME + PHOSPHOR_FADE_TIME

# =============================================================================
# SIMULATION PARAMETERS
# =============================================================================
SIM_UPDATE_RATE = 20  # Hz (50ms per update)
SIM_DT = 1.0 / SIM_UPDATE_RATE
TIME_ACCELERATION = 1.0  # 1.0 = real-time, 10.0 = 10x faster

# =============================================================================
# RECEIVER PARAMETERS
# =============================================================================
DEFAULT_NOISE_FIGURE = 3.0  # dB
BOLTZMANN = 1.38e-23  # Boltzmann constant
TEMP_REF = 290  # Reference temperature (K)

# =============================================================================
# DSP PARAMETERS
# =============================================================================
DEFAULT_CFAR_THRESHOLD = 12.0  # dB
CFAR_GUARD_CELLS = 5
CFAR_REF_CELLS = 20

# =============================================================================
# TRACKER PARAMETERS
# =============================================================================
DEFAULT_GATE_RADIUS = 5.0  # km

# =============================================================================
# VISUAL PARAMETERS (for realistic-looking plots)
# =============================================================================
VISUAL_CARRIER_FREQ = 5e6  # 5 MHz for visible oscillations in plots

