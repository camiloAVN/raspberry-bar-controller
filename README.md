# 🍹 Bar Automatizado - Raspberry Pi 4 Controller

Sistema de control para bar automatizado con comunicación TCP/IP para control remoto de bombas, dispensadores y efectos.

## 📋 Descripción

Este sistema permite controlar un bar automatizado mediante comandos de texto plano enviados por TCP desde un servidor Node.js. El sistema gestiona:

- **8 Bombas de líquidos** programables
- **Dispensador de vasos**
- **Dispensador de hielo**
- **Generador de burbujas** para efectos visuales

## 🏗️ Estructura del Proyecto

```
raspberry-bar-controller/
│
├── main.py                     # Punto de entrada principal
├── config.py                   # Configuración centralizada
├── requirements.txt            # Dependencias Python
│
├── network/
│   ├── __init__.py
│   └── tcp_client.py          # Cliente TCP con reconexión automática
│
├── hardware/
│   ├── __init__.py
│   ├── gpio_controller.py     # Controlador base GPIO
│   └── devices/
│       ├── __init__.py
│       ├── pump_controller.py     # Control de 8 bombas
│       ├── cup_dispenser.py       # Dispensador de vasos
│       ├── ice_dispenser.py       # Dispensador de hielo
│       └── bubble_maker.py        # Generador de burbujas
│
└── utils/
    ├── __init__.py
    └── logger.py              # Sistema de logs con colores
```

## 🔌 Configuración de Hardware (GPIO)

### Bombas (8 unidades)
```
Bomba 1 → GPIO 17
Bomba 2 → GPIO 27
Bomba 3 → GPIO 22
Bomba 4 → GPIO 23
Bomba 5 → GPIO 24
Bomba 6 → GPIO 25
Bomba 7 → GPIO 5
Bomba 8 → GPIO 6
```

### Otros Dispositivos
```
Dispensador de Vasos → GPIO 12
Dispensador de Hielo → GPIO 13
Generador de Burbujas → GPIO 16
```

> **Nota:** Puedes modificar estos pines en `config.py`

## ⚙️ Instalación

### 1. Clonar o copiar el proyecto a la Raspberry Pi

```bash
cd ~
mkdir raspberry-bar-controller
cd raspberry-bar-controller
# Copiar todos los archivos aquí
```

### 2. Instalar dependencias

```bash
pip3 install -r requirements.txt
```

### 3. Configurar el servidor

Edita `config.py` y configura la IP de tu servidor Node.js:

```python
SERVER_HOST = '192.168.5.100'  # IP de tu servidor
SERVER_PORT = 5000              # Puerto del servidor
```

## 🚀 Uso

### Iniciar el sistema

```bash
python3 main.py
```

### Iniciar con IP/Puerto personalizado

```bash
python3 main.py 192.168.1.100 5000
```

### Detener el sistema

Presiona `Ctrl+C` o envía el comando `EXIT` desde el servidor.

## 📡 Protocolo de Comandos

### Comandos disponibles

| Comando | Descripción | Ejemplo |
|---------|-------------|---------|
| `PUMP-1` a `PUMP-8` | Activa bomba específica | `PUMP-1` |
| `CUP` | Dispensa un vaso | `CUP` |
| `ICE` | Dispensa hielo | `ICE` |
| `BUBBLES` | Activa burbujas | `BUBBLES` |
| `STATUS` | Consulta estado del sistema | `STATUS` |
| `STOP` | Detiene todos los dispositivos | `STOP` |
| `EXIT` | Cierra el sistema | `EXIT` |

### Respuestas del sistema

| Respuesta | Significado |
|-----------|-------------|
| `OK:PUMP-1` | Bomba 1 activada correctamente |
| `OK:CUP` | Vaso dispensado correctamente |
| `OK:ICE` | Hielo dispensado correctamente |
| `OK:BUBBLES` | Burbujas activadas correctamente |
| `STATUS:READY` | Sistema listo |
| `STATUS:BUSY` | Sistema ocupado |
| `ERROR:PUMP-1:...` | Error en bomba 1 |
| `ERROR:UNKNOWN_COMMAND:...` | Comando no reconocido |

## 🧪 Ejemplo de Uso desde Node.js

```javascript
const net = require('net');

const client = net.createConnection({ port: 5000, host: '192.168.5.200' }, () => {
  console.log('Conectado a Raspberry Pi');
  
  // Preparar un trago
  client.write('CUP\n');          // Dispensar vaso
  
  setTimeout(() => {
    client.write('PUMP-1\n');     // Ron (3 segundos)
  }, 2000);
  
  setTimeout(() => {
    client.write('PUMP-4\n');     // Jugo (3 segundos)
  }, 5500);
  
  setTimeout(() => {
    client.write('ICE\n');        // Hielo (3 segundos)
  }, 9000);
  
  setTimeout(() => {
    client.write('BUBBLES\n');    // Burbujas (5 segundos)
  }, 12500);
});

client.on('data', (data) => {
  console.log('Respuesta:', data.toString());
});

client.on('end', () => {
  console.log('Desconectado');
});
```

## ⏱️ Duraciones por Defecto

Puedes modificar las duraciones en `config.py`:

```python
PUMP_DURATION = 3.0      # segundos
CUP_DURATION = 2.0       # segundos
ICE_DURATION = 3.0       # segundos
BUBBLES_DURATION = 5.0   # segundos
```

## 🔧 Personalización de Hardware

Cada dispositivo tiene su propia clase con métodos básicos. Para personalizar el comportamiento:

### Ejemplo: Modificar control de bomba

Edita `hardware/devices/pump_controller.py`:

```python
def activate_pump(self, pump_number, duration=None):
    # Aquí puedes agregar:
    # - Control PWM
    # - Sensores de flujo
    # - Válvulas adicionales
    # - etc.
    pass
```

### Ejemplo: Control con servo en lugar de relay

```python
import RPi.GPIO as GPIO

# Configurar PWM
pwm = GPIO.PWM(pin, 50)  # 50Hz para servos
pwm.start(0)

# Mover servo
pwm.ChangeDutyCycle(7.5)  # Posición 90 grados
```

## 📝 Logs

El sistema genera logs detallados en:
- **Consola:** Con colores para fácil lectura
- **Archivo:** `bar_controller.log` (si está habilitado en config.py)

### Tipos de logs

- 📘 **Info:** Información general
- ✅ **Success:** Operaciones exitosas
- ⚠️ **Warning:** Advertencias
- ❌ **Error:** Errores
- 🌐 **Network:** Eventos de red
- 🔧 **Hardware:** Operaciones de hardware
- 📥 **Command:** Comandos recibidos
- 📤 **Response:** Respuestas enviadas

## 🔒 Seguridad

### Recomendaciones

1. **Red privada:** Usa una red local privada
2. **Firewall:** Configura firewall en la Raspberry Pi
3. **Validación:** El sistema valida todos los comandos
4. **Límites:** Las duraciones están limitadas por configuración

### Ejemplo de firewall (UFW)

```bash
sudo apt-get install ufw
sudo ufw allow from 192.168.5.100 to any port 5000
sudo ufw enable
```

## 🐛 Troubleshooting

### El sistema no se conecta al servidor

1. Verifica que el servidor Node.js esté corriendo
2. Verifica la IP y puerto en `config.py`
3. Prueba hacer ping al servidor: `ping 192.168.5.100`
4. Verifica firewall en ambas máquinas

### Los GPIO no funcionan

1. Verifica los permisos: `sudo usermod -a -G gpio $USER`
2. Ejecuta como root si es necesario: `sudo python3 main.py`
3. Verifica las conexiones físicas
4. Usa un multímetro para verificar voltajes

### Errores de importación

```bash
# Reinstalar RPi.GPIO
pip3 install --upgrade RPi.GPIO
```

## 🛠️ Próximas Mejoras

- [ ] Control PWM para bombas (velocidad variable)
- [ ] Sensores de nivel de líquido
- [ ] Interfaz web para configuración
- [ ] Base de datos de recetas
- [ ] Control de temperatura
- [ ] Sistema de autenticación

## 📄 Licencia

Proyecto personal - Uso libre

## 👤 Autor

Camilo - Fullstack Developer

---

**¡Salud! 🍹**
