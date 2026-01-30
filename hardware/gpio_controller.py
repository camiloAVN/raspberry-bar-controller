"""
Controlador base GPIO para Raspberry Pi
Maneja la inicialización y limpieza de pines
"""

import RPi.GPIO as GPIO
from utils.logger import logger

class GPIOController:
    """Clase base para control de GPIO"""
    
    def __init__(self):
        """Inicializa el sistema GPIO"""
        self.initialized = False
        self.active_pins = []
        
    def initialize(self):
        """Configura el modo GPIO"""
        try:
            # Configurar modo BCM (numeración GPIO)
            GPIO.setmode(GPIO.BCM)
            
            # Desactivar warnings de GPIO ya en uso
            GPIO.setwarnings(False)
            
            self.initialized = True
            logger.success("Sistema GPIO inicializado (modo BCM)")
            return True
            
        except Exception as e:
            logger.error(f"Error inicializando GPIO: {e}")
            return False
    
    def setup_output_pin(self, pin, initial_state=GPIO.LOW):
        """
        Configura un pin como salida
        
        Args:
            pin (int): Número de pin GPIO
            initial_state: Estado inicial (GPIO.LOW o GPIO.HIGH)
        """
        try:
            GPIO.setup(pin, GPIO.OUT, initial=initial_state)
            if pin not in self.active_pins:
                self.active_pins.append(pin)
            logger.hardware(f"Pin GPIO {pin} configurado como salida")
            return True
            
        except Exception as e:
            logger.error(f"Error configurando pin {pin}: {e}")
            return False
    
    def set_pin_high(self, pin):
        """Activa un pin (HIGH)"""
        try:
            GPIO.output(pin, GPIO.HIGH)
            return True
        except Exception as e:
            logger.error(f"Error activando pin {pin}: {e}")
            return False
    
    def set_pin_low(self, pin):
        """Desactiva un pin (LOW)"""
        try:
            GPIO.output(pin, GPIO.LOW)
            return True
        except Exception as e:
            logger.error(f"Error desactivando pin {pin}: {e}")
            return False
    
    def toggle_pin(self, pin):
        """Alterna el estado de un pin"""
        try:
            current_state = GPIO.input(pin)
            GPIO.output(pin, not current_state)
            return True
        except Exception as e:
            logger.error(f"Error alternando pin {pin}: {e}")
            return False
    
    def read_pin(self, pin):
        """Lee el estado actual de un pin"""
        try:
            return GPIO.input(pin)
        except Exception as e:
            logger.error(f"Error leyendo pin {pin}: {e}")
            return None
    
    def cleanup(self):
        """Limpia todos los pines GPIO"""
        try:
            GPIO.cleanup()
            logger.success("GPIO limpiado correctamente")
            self.initialized = False
            self.active_pins = []
            
        except Exception as e:
            logger.error(f"Error limpiando GPIO: {e}")
    
    def cleanup_pin(self, pin):
        """Limpia un pin específico"""
        try:
            GPIO.cleanup(pin)
            if pin in self.active_pins:
                self.active_pins.remove(pin)
            logger.hardware(f"Pin GPIO {pin} limpiado")
            
        except Exception as e:
            logger.error(f"Error limpiando pin {pin}: {e}")
    
    def get_active_pins(self):
        """Retorna lista de pines activos"""
        return self.active_pins.copy()
    
    def is_initialized(self):
        """Verifica si GPIO está inicializado"""
        return self.initialized

# Instancia global del controlador GPIO
gpio_controller = GPIOController()
