"""
Bar Automatizado - Controlador Raspberry Pi 4
Sistema de control para bar automatizado con comunicación TCP
"""

import sys
import signal
import config
from utils.logger import logger
from hardware import (
    gpio_controller,
    PumpController,
    CupDispenser,
    IceDispenser,
    BubbleMaker
)
from network import TCPClient

class BarController:
    """Controlador principal del bar automatizado"""
    
    def __init__(self):
        """Inicializa el controlador del bar"""
        self.pump_controller = None
        self.cup_dispenser = None
        self.ice_dispenser = None
        self.bubble_maker = None
        self.tcp_client = None
        self.system_busy = False
    
    def initialize_hardware(self):
        """Inicializa todo el hardware"""
        logger.header("INICIALIZANDO HARDWARE")
        
        # Inicializar GPIO
        if not gpio_controller.initialize():
            logger.error("Error crítico: No se pudo inicializar GPIO")
            return False
        
        # Inicializar dispositivos
        try:
            self.pump_controller = PumpController()
            self.cup_dispenser = CupDispenser()
            self.ice_dispenser = IceDispenser()
            self.bubble_maker = BubbleMaker()
            
            logger.success("✅ Todo el hardware inicializado correctamente")
            return True
            
        except Exception as e:
            logger.error(f"Error inicializando hardware: {e}")
            return False
    
    def command_handler(self, command):
        """
        Maneja los comandos recibidos del servidor
        
        Args:
            command (str): Comando recibido
        
        Returns:
            str: Respuesta a enviar al servidor
        """
        command = command.upper().strip()
        
        # Comando STATUS
        if command == "STATUS":
            status = "BUSY" if self.system_busy else "READY"
            return f"STATUS:{status}"
        
        # Comando STOP - detener todo
        elif command == "STOP":
            self.stop_all_devices()
            return "OK:STOP"
        
        # Comando EXIT
        elif command == "EXIT":
            return "OK:EXIT"
        
        # Comandos de BOMBAS (PUMP-1 a PUMP-8)
        elif command.startswith("PUMP-"):
            try:
                pump_number = int(command.split("-")[1])
                
                if 1 <= pump_number <= 8:
                    if self.pump_controller.activate_pump(pump_number):
                        return f"OK:PUMP-{pump_number}"
                    else:
                        return f"ERROR:PUMP-{pump_number}:Activation failed"
                else:
                    return f"ERROR:PUMP-{pump_number}:Invalid pump number (1-8)"
                    
            except (ValueError, IndexError):
                return f"ERROR:PUMP:Invalid format (use PUMP-1 to PUMP-8)"
        
        # Comando CUP - dispensar vaso
        elif command == "CUP":
            if self.cup_dispenser.dispense():
                return "OK:CUP"
            else:
                return "ERROR:CUP:Activation failed"
        
        # Comando ICE - dispensar hielo
        elif command == "ICE":
            if self.ice_dispenser.dispense():
                return "OK:ICE"
            else:
                return "ERROR:ICE:Activation failed"
        
        # Comando BUBBLES - activar burbujas
        elif command == "BUBBLES":
            if self.bubble_maker.activate():
                return "OK:BUBBLES"
            else:
                return "ERROR:BUBBLES:Activation failed"
        
        # Comando desconocido
        else:
            logger.warning(f"Comando desconocido: {command}")
            return f"ERROR:UNKNOWN_COMMAND:{command}"
    
    def stop_all_devices(self):
        """Detiene todos los dispositivos"""
        logger.warning("🛑 Deteniendo todos los dispositivos...")
        
        if self.pump_controller:
            self.pump_controller.stop_all_pumps()
        
        if self.cup_dispenser and self.cup_dispenser.is_active():
            self.cup_dispenser.stop()
        
        if self.ice_dispenser and self.ice_dispenser.is_active():
            self.ice_dispenser.stop()
        
        if self.bubble_maker and self.bubble_maker.is_active():
            self.bubble_maker.stop()
        
        logger.success("Todos los dispositivos detenidos")
    
    def cleanup(self):
        """Limpia todos los recursos"""
        logger.header("LIMPIANDO SISTEMA")
        
        # Detener cliente TCP
        if self.tcp_client:
            self.tcp_client.stop()
        
        # Limpiar dispositivos
        if self.pump_controller:
            self.pump_controller.cleanup()
        
        if self.cup_dispenser:
            self.cup_dispenser.cleanup()
        
        if self.ice_dispenser:
            self.ice_dispenser.cleanup()
        
        if self.bubble_maker:
            self.bubble_maker.cleanup()
        
        # Limpiar GPIO
        gpio_controller.cleanup()
        
        # Cerrar logger
        logger.success("Sistema limpiado correctamente")
        logger.close()
    
    def run(self):
        """Ejecuta el sistema completo"""
        logger.header("BAR AUTOMATIZADO - RASPBERRY PI 4")
        logger.info(f"📡 Servidor: {config.SERVER_HOST}:{config.SERVER_PORT}")
        logger.separator()
        
        # Inicializar hardware
        if not self.initialize_hardware():
            logger.error("Error crítico en inicialización de hardware")
            return
        
        logger.separator()
        
        # Crear y ejecutar cliente TCP
        try:
            logger.header("INICIANDO CLIENTE TCP")
            
            self.tcp_client = TCPClient(
                config.SERVER_HOST,
                config.SERVER_PORT,
                self.command_handler
            )
            
            logger.info("✨ Sistema listo para recibir comandos")
            logger.info("📝 Comandos disponibles:")
            logger.info("   - PUMP-1 a PUMP-8 : Activar bombas")
            logger.info("   - CUP            : Dispensar vaso")
            logger.info("   - ICE            : Dispensar hielo")
            logger.info("   - BUBBLES        : Activar burbujas")
            logger.info("   - STATUS         : Consultar estado")
            logger.info("   - STOP           : Detener todo")
            logger.info("   - EXIT           : Cerrar sistema")
            logger.separator()
            
            # Ejecutar cliente (blocking)
            self.tcp_client.run()
            
        except KeyboardInterrupt:
            logger.warning("\n🛑 Interrupción de usuario (Ctrl+C)")
        
        except Exception as e:
            logger.error(f"Error crítico: {e}")
        
        finally:
            self.cleanup()
            logger.info("👋 Sistema finalizado")

def signal_handler(sig, frame):
    """Maneja señales del sistema (Ctrl+C)"""
    print("\n")
    logger.warning("Señal de interrupción recibida")
    sys.exit(0)

def main():
    """Función principal"""
    # Configurar manejador de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Verificar argumentos de línea de comandos
    if len(sys.argv) > 1:
        config.SERVER_HOST = sys.argv[1]
        logger.info(f"Host personalizado: {config.SERVER_HOST}")
    
    if len(sys.argv) > 2:
        try:
            config.SERVER_PORT = int(sys.argv[2])
            logger.info(f"Puerto personalizado: {config.SERVER_PORT}")
        except ValueError:
            logger.error("Puerto inválido, usando puerto por defecto")
    
    # Crear y ejecutar controlador
    controller = BarController()
    controller.run()

if __name__ == "__main__":
    main()
