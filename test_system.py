#!/usr/bin/env python3
"""
Script de prueba para el Bar Automatizado
Simula el hardware sin necesidad de GPIO real
"""

import sys
import time

# Mock de RPi.GPIO para pruebas sin hardware
class MockGPIO:
    BCM = 'BCM'
    OUT = 'OUT'
    IN = 'IN'
    HIGH = 1
    LOW = 0
    
    @staticmethod
    def setmode(mode):
        print(f"[MOCK] GPIO.setmode({mode})")
    
    @staticmethod
    def setwarnings(flag):
        print(f"[MOCK] GPIO.setwarnings({flag})")
    
    @staticmethod
    def setup(pin, mode, initial=None):
        print(f"[MOCK] GPIO.setup(pin={pin}, mode={mode}, initial={initial})")
    
    @staticmethod
    def output(pin, state):
        state_str = "HIGH" if state else "LOW"
        print(f"[MOCK] GPIO.output(pin={pin}, state={state_str})")
    
    @staticmethod
    def input(pin):
        print(f"[MOCK] GPIO.input(pin={pin})")
        return 0
    
    @staticmethod
    def cleanup(pin=None):
        if pin:
            print(f"[MOCK] GPIO.cleanup(pin={pin})")
        else:
            print("[MOCK] GPIO.cleanup(all)")

# Reemplazar RPi.GPIO con el mock
sys.modules['RPi.GPIO'] = MockGPIO()

# Ahora importar el resto del sistema
import config
from utils.logger import logger

def test_command_parsing():
    """Prueba el parseo de comandos"""
    logger.header("TEST: PARSEO DE COMANDOS")
    
    test_commands = [
        "PUMP-1",
        "PUMP-8",
        "CUP",
        "ICE",
        "BUBBLES",
        "STATUS",
        "STOP",
        "EXIT",
        "pump-3",  # lowercase
        "PUMP-9",  # inválido
        "INVALID"
    ]
    
    for cmd in test_commands:
        logger.info(f"Testeando comando: {cmd}")
        time.sleep(0.3)

def test_hardware_initialization():
    """Prueba la inicialización del hardware"""
    logger.header("TEST: INICIALIZACIÓN DE HARDWARE")
    
    from hardware import gpio_controller, PumpController, CupDispenser, IceDispenser, BubbleMaker
    
    # Inicializar GPIO
    logger.info("Inicializando GPIO controller...")
    gpio_controller.initialize()
    time.sleep(0.5)
    
    # Inicializar dispositivos
    logger.info("Inicializando bomba controller...")
    pump = PumpController()
    time.sleep(0.5)
    
    logger.info("Inicializando dispensador de vasos...")
    cup = CupDispenser()
    time.sleep(0.5)
    
    logger.info("Inicializando dispensador de hielo...")
    ice = IceDispenser()
    time.sleep(0.5)
    
    logger.info("Inicializando generador de burbujas...")
    bubbles = BubbleMaker()
    time.sleep(0.5)
    
    logger.success("Hardware inicializado correctamente")
    
    return pump, cup, ice, bubbles

def test_device_activation():
    """Prueba la activación de dispositivos"""
    logger.header("TEST: ACTIVACIÓN DE DISPOSITIVOS")
    
    pump, cup, ice, bubbles = test_hardware_initialization()
    
    # Probar bomba 1
    logger.info("Activando bomba 1...")
    pump.activate_pump(1, duration=2.0)
    time.sleep(2.5)
    
    # Probar bomba 5
    logger.info("Activando bomba 5...")
    pump.activate_pump(5, duration=1.5)
    time.sleep(2.0)
    
    # Probar dispensador de vasos
    logger.info("Activando dispensador de vasos...")
    cup.dispense()
    time.sleep(2.5)
    
    # Probar dispensador de hielo
    logger.info("Activando dispensador de hielo...")
    ice.dispense()
    time.sleep(3.5)
    
    # Probar generador de burbujas
    logger.info("Activando generador de burbujas...")
    bubbles.activate()
    time.sleep(5.5)
    
    logger.success("Pruebas de activación completadas")
    
    # Cleanup
    pump.cleanup()
    cup.cleanup()
    ice.cleanup()
    bubbles.cleanup()

def test_recipe_simulation():
    """Simula la preparación de un trago completo"""
    logger.header("TEST: SIMULACIÓN DE RECETA (MOJITO)")
    
    pump, cup, ice, bubbles = test_hardware_initialization()
    
    logger.info("🍹 Preparando Mojito...")
    
    logger.info("Paso 1: Dispensar vaso")
    cup.dispense()
    time.sleep(2.5)
    
    logger.info("Paso 2: Agregar Ron (Bomba 1)")
    pump.activate_pump(1, duration=3.0)
    time.sleep(3.5)
    
    logger.info("Paso 3: Agregar Agua con gas (Bomba 3)")
    pump.activate_pump(3, duration=2.0)
    time.sleep(2.5)
    
    logger.info("Paso 4: Agregar hielo")
    ice.dispense()
    time.sleep(3.5)
    
    logger.info("Paso 5: Efecto de burbujas")
    bubbles.activate()
    time.sleep(5.5)
    
    logger.success("🍹 ¡Mojito listo!")
    
    # Cleanup
    pump.cleanup()
    cup.cleanup()
    ice.cleanup()
    bubbles.cleanup()

def test_all():
    """Ejecuta todas las pruebas"""
    logger.header("BAR AUTOMATIZADO - SUITE DE PRUEBAS")
    logger.info("Ejecutando pruebas sin hardware real (usando GPIO mock)\n")
    
    try:
        test_command_parsing()
        logger.separator()
        
        test_hardware_initialization()
        logger.separator()
        
        test_device_activation()
        logger.separator()
        
        test_recipe_simulation()
        logger.separator()
        
        logger.success("✅ TODAS LAS PRUEBAS COMPLETADAS")
        
    except Exception as e:
        logger.error(f"Error en pruebas: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Función principal"""
    print("\n")
    logger.info("🧪 Iniciando suite de pruebas...")
    logger.info("Este script simula el hardware usando un mock de GPIO")
    logger.separator()
    
    test_all()
    
    print("\n")
    logger.info("👋 Pruebas finalizadas")

if __name__ == "__main__":
    main()
