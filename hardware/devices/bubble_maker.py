"""
Controlador del Generador de Burbujas
"""

import time
import threading
import config
from hardware.gpio_controller import gpio_controller
from utils.logger import logger

class BubbleMaker:
    """Controlador del generador de burbujas"""
    
    def __init__(self):
        """Inicializa el generador de burbujas"""
        self.pin = config.BUBBLE_MAKER_PIN
        self.active = False
        self.bubble_thread = None
        self._initialize()
    
    def _initialize(self):
        """Configura el pin GPIO del generador"""
        logger.info("Inicializando generador de burbujas...")
        
        if gpio_controller.setup_output_pin(self.pin, initial_state=0):
            logger.hardware(f"Generador de burbujas configurado en GPIO {self.pin}")
            logger.success("Generador de burbujas inicializado")
        else:
            logger.error("Error inicializando generador de burbujas")
    
    def activate(self, duration=None):
        """
        Activa el generador de burbujas
        
        Args:
            duration (float): Duración en segundos (None = usar config.BUBBLES_DURATION)
        
        Returns:
            bool: True si se activó correctamente
        """
        if self.active:
            logger.warning("Generador de burbujas ya está activo")
            return False
        
        duration = duration or config.BUBBLES_DURATION
        
        try:
            # Activar GPIO
            gpio_controller.set_pin_high(self.pin)
            self.active = True
            
            logger.hardware(f"🫧 Generador de burbujas ACTIVADO (GPIO {self.pin}) - {duration}s")
            
            # Crear thread para desactivar después del tiempo
            self.bubble_thread = threading.Thread(
                target=self._deactivate_after_delay,
                args=(duration,),
                daemon=True
            )
            self.bubble_thread.start()
            
            return True
            
        except Exception as e:
            logger.error(f"Error activando generador de burbujas: {e}")
            self.active = False
            return False
    
    def _deactivate_after_delay(self, duration):
        """Desactiva el generador después del tiempo especificado"""
        time.sleep(duration)
        self.stop()
    
    def stop(self):
        """
        Detiene el generador de burbujas
        
        Returns:
            bool: True si se detuvo correctamente
        """
        try:
            # Desactivar GPIO
            gpio_controller.set_pin_low(self.pin)
            self.active = False
            
            logger.hardware(f"🫧 Generador de burbujas DESACTIVADO (GPIO {self.pin})")
            
            return True
            
        except Exception as e:
            logger.error(f"Error deteniendo generador de burbujas: {e}")
            return False
    
    def get_status(self):
        """
        Retorna el estado del generador
        
        Returns:
            dict: Estado del generador
        """
        return {
            'active': self.active,
            'pin': self.pin
        }
    
    def is_active(self):
        """Verifica si el generador está activo"""
        return self.active
    
    def cleanup(self):
        """Limpia el estado del generador"""
        if self.active:
            self.stop()
        logger.info("Generador de burbujas limpiado")
