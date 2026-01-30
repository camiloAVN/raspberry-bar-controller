"""
Controlador de Bombas
Maneja las 8 bombas del bar automatizado
"""

import time
import threading
import config
from hardware.gpio_controller import gpio_controller
from utils.logger import logger

class PumpController:
    """Controlador para las 8 bombas de líquidos"""
    
    def __init__(self):
        """Inicializa el controlador de bombas"""
        self.pumps = {}
        self.active_pumps = set()
        self.pump_threads = {}
        self._initialize_pumps()
    
    def _initialize_pumps(self):
        """Configura todos los pines GPIO de las bombas"""
        logger.info("Inicializando controlador de bombas...")
        
        for pump_id, pin in config.PUMP_PINS.items():
            # Configurar pin como salida
            if gpio_controller.setup_output_pin(pin, initial_state=0):
                self.pumps[pump_id] = {
                    'pin': pin,
                    'active': False,
                    'name': f'Bomba {pump_id}'
                }
                logger.hardware(f"Bomba {pump_id} configurada en GPIO {pin}")
        
        logger.success(f"Controlador de bombas inicializado ({len(self.pumps)} bombas)")
    
    def activate_pump(self, pump_number, duration=None):
        """
        Activa una bomba específica
        
        Args:
            pump_number (int): Número de bomba (1-8)
            duration (float): Duración en segundos (None = usar config.PUMP_DURATION)
        
        Returns:
            bool: True si se activó correctamente
        """
        if pump_number not in self.pumps:
            logger.error(f"Bomba {pump_number} no existe")
            return False
        
        if pump_number in self.active_pumps:
            logger.warning(f"Bomba {pump_number} ya está activa")
            return False
        
        duration = duration or config.PUMP_DURATION
        pump_info = self.pumps[pump_number]
        pin = pump_info['pin']
        
        try:
            # Activar GPIO
            gpio_controller.set_pin_high(pin)
            self.active_pumps.add(pump_number)
            pump_info['active'] = True
            
            logger.hardware(f"💧 Bomba {pump_number} ACTIVADA (GPIO {pin}) - {duration}s")
            
            # Crear thread para desactivar después del tiempo
            thread = threading.Thread(
                target=self._deactivate_after_delay,
                args=(pump_number, duration),
                daemon=True
            )
            self.pump_threads[pump_number] = thread
            thread.start()
            
            return True
            
        except Exception as e:
            logger.error(f"Error activando bomba {pump_number}: {e}")
            self.active_pumps.discard(pump_number)
            pump_info['active'] = False
            return False
    
    def _deactivate_after_delay(self, pump_number, duration):
        """Desactiva la bomba después del tiempo especificado"""
        time.sleep(duration)
        self.stop_pump(pump_number)
    
    def stop_pump(self, pump_number):
        """
        Detiene una bomba específica
        
        Args:
            pump_number (int): Número de bomba (1-8)
        
        Returns:
            bool: True si se detuvo correctamente
        """
        if pump_number not in self.pumps:
            logger.error(f"Bomba {pump_number} no existe")
            return False
        
        pump_info = self.pumps[pump_number]
        pin = pump_info['pin']
        
        try:
            # Desactivar GPIO
            gpio_controller.set_pin_low(pin)
            self.active_pumps.discard(pump_number)
            pump_info['active'] = False
            
            logger.hardware(f"💧 Bomba {pump_number} DESACTIVADA (GPIO {pin})")
            
            return True
            
        except Exception as e:
            logger.error(f"Error deteniendo bomba {pump_number}: {e}")
            return False
    
    def stop_all_pumps(self):
        """Detiene todas las bombas activas"""
        logger.warning("Deteniendo todas las bombas...")
        
        active_list = list(self.active_pumps)
        for pump_number in active_list:
            self.stop_pump(pump_number)
        
        logger.success("Todas las bombas detenidas")
    
    def get_status(self):
        """
        Retorna el estado de todas las bombas
        
        Returns:
            dict: Estado de cada bomba
        """
        status = {}
        for pump_id, info in self.pumps.items():
            status[pump_id] = {
                'active': info['active'],
                'pin': info['pin']
            }
        return status
    
    def is_pump_active(self, pump_number):
        """Verifica si una bomba está activa"""
        return pump_number in self.active_pumps
    
    def get_active_pumps(self):
        """Retorna lista de bombas activas"""
        return list(self.active_pumps)
    
    def cleanup(self):
        """Limpia el estado de todas las bombas"""
        self.stop_all_pumps()
        logger.info("Controlador de bombas limpiado")
