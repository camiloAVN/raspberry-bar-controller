"""
Cliente TCP para comunicación con servidor Node.js
"""

import socket
import time
import config
from utils.logger import logger

class TCPClient:
    """Cliente TCP con reconexión automática"""
    
    def __init__(self, host, port, command_handler):
        """
        Inicializa el cliente TCP
        
        Args:
            host (str): Dirección IP del servidor
            port (int): Puerto del servidor
            command_handler: Función que procesa comandos recibidos
        """
        self.host = host
        self.port = port
        self.command_handler = command_handler
        self.socket = None
        self.connected = False
        self.running = False
    
    def connect(self):
        """
        Intenta conectar al servidor
        
        Returns:
            bool: True si la conexión fue exitosa
        """
        try:
            logger.network(f"Intentando conectar a {self.host}:{self.port}")
            
            # Crear socket TCP
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(config.SOCKET_TIMEOUT)
            
            # Conectar al servidor
            self.socket.connect((self.host, self.port))
            self.connected = True
            
            logger.success(f"✅ Conectado al servidor {self.host}:{self.port}")
            logger.info("⌛ Esperando comandos del servidor...")
            
            return True
            
        except ConnectionRefusedError:
            logger.error(f"Conexión rechazada a {self.host}:{self.port}")
            logger.warning("¿Está el servidor Node.js activo?")
            return False
            
        except socket.timeout:
            logger.error(f"Timeout conectando a {self.host}:{self.port}")
            return False
            
        except Exception as e:
            logger.error(f"Error de conexión: {e}")
            return False
    
    def send_response(self, response):
        """
        Envía una respuesta al servidor
        
        Args:
            response (str): Respuesta a enviar
        
        Returns:
            bool: True si se envió correctamente
        """
        if not self.connected or not self.socket:
            logger.error("No hay conexión activa para enviar respuesta")
            return False
        
        try:
            # Agregar salto de línea si no lo tiene
            if not response.endswith('\n'):
                response += '\n'
            
            self.socket.send(response.encode('utf-8'))
            logger.response(f"Respuesta enviada: {response.strip()}")
            return True
            
        except Exception as e:
            logger.error(f"Error enviando respuesta: {e}")
            self.connected = False
            return False
    
    def receive_command(self):
        """
        Recibe un comando del servidor
        
        Returns:
            str: Comando recibido o None si hay error
        """
        if not self.connected or not self.socket:
            return None
        
        try:
            # Recibir datos del servidor
            data = self.socket.recv(1024)
            
            if not data:
                logger.warning("Servidor desconectado (datos vacíos)")
                self.connected = False
                return None
            
            # Decodificar comando
            command = data.decode('utf-8').strip()
            logger.command(f"Comando recibido: '{command}'")
            
            return command
            
        except socket.timeout:
            # Timeout normal, no es error
            return None
            
        except Exception as e:
            logger.error(f"Error recibiendo comando: {e}")
            self.connected = False
            return None
    
    def process_command(self, command):
        """
        Procesa un comando recibido
        
        Args:
            command (str): Comando a procesar
        
        Returns:
            str: Respuesta a enviar al servidor
        """
        if not command:
            return None
        
        try:
            # Llamar al handler de comandos
            response = self.command_handler(command)
            return response
            
        except Exception as e:
            logger.error(f"Error procesando comando '{command}': {e}")
            return f"ERROR:PROCESSING:{command}"
    
    def run(self):
        """Loop principal del cliente"""
        self.running = True
        
        while self.running:
            # Verificar conexión
            if not self.connected:
                if not self.connect():
                    logger.warning(f"Reintentando en {config.RECONNECT_DELAY} segundos...")
                    time.sleep(config.RECONNECT_DELAY)
                    continue
            
            # Recibir y procesar comando
            command = self.receive_command()
            
            if command:
                # Procesar comando
                response = self.process_command(command)
                
                # Enviar respuesta
                if response:
                    self.send_response(response)
                    
                    # Si el comando es EXIT, cerrar
                    if response == "OK:EXIT":
                        logger.info("Comando EXIT recibido. Cerrando cliente...")
                        self.running = False
                        break
            
            elif not self.connected:
                # Si se perdió la conexión, cerrar socket
                self.disconnect()
        
        # Cerrar al terminar
        self.disconnect()
    
    def disconnect(self):
        """Cierra la conexión"""
        self.connected = False
        
        if self.socket:
            try:
                self.socket.close()
                logger.network("Socket cerrado")
            except Exception as e:
                logger.error(f"Error cerrando socket: {e}")
            finally:
                self.socket = None
    
    def stop(self):
        """Detiene el cliente"""
        logger.info("Deteniendo cliente TCP...")
        self.running = False
        self.disconnect()
    
    def is_connected(self):
        """Verifica si está conectado"""
        return self.connected
    
    def is_running(self):
        """Verifica si está ejecutándose"""
        return self.running
