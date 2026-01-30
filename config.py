"""
Configuración centralizada del Bar Automatizado
Raspberry Pi 4 Controller
"""

# ========================================
# CONFIGURACIÓN DE RED
# ========================================
SERVER_HOST = '192.168.5.100'  # IP del servidor Node.js
SERVER_PORT = 5000              # Puerto del servidor
RECONNECT_DELAY = 5             # Segundos entre reintentos de conexión
SOCKET_TIMEOUT = 10             # Timeout del socket en segundos

# ========================================
# CONFIGURACIÓN GPIO - BOMBAS
# ========================================
PUMP_PINS = {
    1: 17,  # GPIO 17 - Bomba 1
    2: 27,  # GPIO 27 - Bomba 2
    3: 22,  # GPIO 22 - Bomba 3
    4: 23,  # GPIO 23 - Bomba 4
    5: 24,  # GPIO 24 - Bomba 5
    6: 25,  # GPIO 25 - Bomba 6
    7: 5,   # GPIO 5  - Bomba 7
    8: 6,   # GPIO 6  - Bomba 8
}

# ========================================
# CONFIGURACIÓN GPIO - OTROS DISPOSITIVOS
# ========================================
CUP_DISPENSER_PIN = 12  # GPIO 12 - Dispensador de vasos
ICE_DISPENSER_PIN = 13  # GPIO 13 - Dispensador de hielo
BUBBLE_MAKER_PIN = 16   # GPIO 16 - Generador de burbujas

# ========================================
# DURACIONES POR DEFECTO (segundos)
# ========================================
PUMP_DURATION = 3.0      # Duración activación de bomba
CUP_DURATION = 2.0       # Duración dispensado de vaso
ICE_DURATION = 3.0       # Duración dispensado de hielo
BUBBLES_DURATION = 5.0   # Duración generador de burbujas

# ========================================
# CONFIGURACIÓN DE LOGS
# ========================================
LOG_ENABLED = True
LOG_TO_FILE = True
LOG_FILE = 'bar_controller.log'
