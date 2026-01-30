"""
Sistema de logging para el Bar Automatizado
"""

import sys
from datetime import datetime
import config

class Logger:
    """Clase simple para logging con colores en consola"""
    
    # Códigos de color ANSI
    COLORS = {
        'RESET': '\033[0m',
        'RED': '\033[91m',
        'GREEN': '\033[92m',
        'YELLOW': '\033[93m',
        'BLUE': '\033[94m',
        'MAGENTA': '\033[95m',
        'CYAN': '\033[96m',
        'WHITE': '\033[97m',
    }
    
    # Símbolos para diferentes tipos de mensajes
    SYMBOLS = {
        'info': '📘',
        'success': '✅',
        'warning': '⚠️',
        'error': '❌',
        'network': '🌐',
        'hardware': '🔧',
        'command': '📥',
        'response': '📤',
    }
    
    def __init__(self):
        self.log_file = None
        if config.LOG_TO_FILE and config.LOG_ENABLED:
            try:
                self.log_file = open(config.LOG_FILE, 'a', encoding='utf-8')
            except Exception as e:
                print(f"⚠️ No se pudo abrir archivo de log: {e}")
    
    def _format_message(self, level, message, symbol=''):
        """Formatea el mensaje con timestamp"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        return f"[{timestamp}] {symbol} {message}"
    
    def _log(self, message, color='WHITE', symbol='info'):
        """Método interno para logging"""
        if not config.LOG_ENABLED:
            return
        
        formatted_msg = self._format_message('', message, self.SYMBOLS.get(symbol, ''))
        colored_msg = f"{self.COLORS.get(color, '')}{formatted_msg}{self.COLORS['RESET']}"
        
        # Imprimir en consola
        print(colored_msg)
        
        # Guardar en archivo (sin colores)
        if self.log_file:
            try:
                self.log_file.write(formatted_msg + '\n')
                self.log_file.flush()
            except Exception:
                pass
    
    def info(self, message):
        """Mensaje informativo"""
        self._log(message, 'BLUE', 'info')
    
    def success(self, message):
        """Mensaje de éxito"""
        self._log(message, 'GREEN', 'success')
    
    def warning(self, message):
        """Mensaje de advertencia"""
        self._log(message, 'YELLOW', 'warning')
    
    def error(self, message):
        """Mensaje de error"""
        self._log(message, 'RED', 'error')
    
    def network(self, message):
        """Mensaje relacionado con red"""
        self._log(message, 'CYAN', 'network')
    
    def hardware(self, message):
        """Mensaje relacionado con hardware"""
        self._log(message, 'MAGENTA', 'hardware')
    
    def command(self, message):
        """Comando recibido"""
        self._log(message, 'CYAN', 'command')
    
    def response(self, message):
        """Respuesta enviada"""
        self._log(message, 'GREEN', 'response')
    
    def separator(self, char='=', length=60):
        """Imprime una línea separadora"""
        if config.LOG_ENABLED:
            print(char * length)
    
    def header(self, text):
        """Imprime un encabezado"""
        if config.LOG_ENABLED:
            self.separator()
            print(f"    {text}")
            self.separator()
    
    def close(self):
        """Cierra el archivo de log"""
        if self.log_file:
            self.log_file.close()

# Instancia global del logger
logger = Logger()
