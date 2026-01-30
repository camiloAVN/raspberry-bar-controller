"""
Controlador del Dispensador de Vasos
"""

import time
import threading
import config
from hardware.gpio_controller import gpio_controller
from utils.logger import logger

class CupDispenser:
    """Controlador del dispensador de vasos"""
    
    def __init__(self):
        """Inicializa el dispensador de vasos"""
        self.pin = config.CUP_DISPENSER_PIN
        self.active = False
        self.dispense_thread = None
        self._initialize()
    
    def _initialize(self):
        """Configura el pin GPIO del dispensador"""
        logger.info("Inicializando dispensador de vasos...")
        
        if gpio_controller.setup_output_pin(self.pin, initial_state=0):
            logger.hardware(f"Dispensador de vasos configurado en GPIO {self.pin}")
            logger.success("Dispensador de vasos inicializado")
        else:
            logger.error("Error inicializando dispensador de vasos")
    
    def dispense(self, quantity=1, duration=None):
        """
        Dispensa vasos
        
        Args:
            quantity (int): Cantidad de vasos (por ahora solo activa el mecanismo)
            duration (float): Duración en segundos (None = usar config.CUP_DURATION)
        
        Returns:
            bool: True si se activó correctamente
        """
        if self.active:
            logger.warning("Dispensador de vasos ya está activo")
            return False
        
        duration = duration or config.CUP_DURATION
        
        try:
            # Activar GPIO
            gpio_controller.set_pin_high(self.pin)
            self.active = True
            
            logger.hardware(f"🥤 Dispensador de vasos ACTIVADO (GPIO {self.pin}) - {duration}s")
            
            # Crear thread para desactivar después del tiempo
            self.dispense_thread = threading.Thread(
                target=self._deactivate_after_delay,
                args=(duration,),
                daemon=True
            )
            self.dispense_thread.start()
            
            return True
            
        except Exception as e:
            logger.error(f"Error activando dispensador de vasos: {e}")
            self.active = False
            return False
    
    def _deactivate_after_delay(self, duration):
        """Desactiva el dispensador después del tiempo especificado"""
        time.sleep(duration)
        self.stop()
    
    def stop(self):
        """
        Detiene el dispensador de vasos
        
        Returns:
            bool: True si se detuvo correctamente
        """
        try:
            # Desactivar GPIO
            gpio_controller.set_pin_low(self.pin)
            self.active = False
            
            logger.hardware(f"🥤 Dispensador de vasos DESACTIVADO (GPIO {self.pin})")
            
            return True
            
        except Exception as e:
            logger.error(f"Error deteniendo dispensador de vasos: {e}")
            return False
    
    def get_status(self):
        """
        Retorna el estado del dispensador
        
        Returns:
            dict: Estado del dispensador
        """
        return {
            'active': self.active,
            'pin': self.pin
        }
    
    def is_active(self):
        """Verifica si el dispensador está activo"""
        return self.active
    
    def cleanup(self):
        """Limpia el estado del dispensador"""
        if self.active:
            self.stop()
        logger.info("Dispensador de vasos limpiado")
