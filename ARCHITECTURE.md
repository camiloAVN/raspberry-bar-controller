# 📊 Arquitectura del Sistema

## Diagrama de Flujo General

```
┌─────────────────────────────────────────────────────────────┐
│                    SERVIDOR NODE.JS                         │
│  (PC/Laptop - 192.168.5.100:5000)                          │
│                                                             │
│  • Interfaz de comandos                                     │
│  • Recetas de tragos                                        │
│  • Lógica de negocio                                        │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ TCP/IP Socket
                      │ (Comandos en texto plano)
                      │
┌─────────────────────▼───────────────────────────────────────┐
│              RASPBERRY PI 4 CONTROLLER                      │
│         (192.168.5.200 - Cliente TCP)                       │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              main.py (Orquestador)                   │  │
│  │  • Inicialización del sistema                        │  │
│  │  • Manejo de señales                                 │  │
│  │  • Coordinación de componentes                       │  │
│  └────────┬───────────────────────────┬──────────────────┘  │
│           │                           │                     │
│  ┌────────▼──────────┐     ┌─────────▼────────────────┐   │
│  │  Network Module   │     │   Hardware Module        │   │
│  │  ───────────────  │     │   ───────────────────    │   │
│  │  • TCPClient      │     │   • GPIOController       │   │
│  │  • Reconexión     │     │   • PumpController (8)   │   │
│  │  • Parser cmd     │     │   • CupDispenser         │   │
│  │  • Envío resp     │     │   • IceDispenser         │   │
│  └───────────────────┘     │   • BubbleMaker          │   │
│                            └──────────┬────────────────┘   │
│                                       │                     │
└───────────────────────────────────────┼─────────────────────┘
                                        │
                    ┌───────────────────┴───────────────────┐
                    │        GPIO PINS (BCM Mode)           │
                    │                                       │
                    │  Bombas:  17, 27, 22, 23, 24, 25, 5, 6│
                    │  Vasos:   12                          │
                    │  Hielo:   13                          │
                    │  Burbujas: 16                         │
                    └───────────────────┬───────────────────┘
                                        │
            ┌───────────────────────────┴───────────────────────────┐
            │                                                       │
    ┌───────▼─────┐  ┌──────▼──────┐  ┌───────▼──────┐  ┌────▼─────┐
    │   8 Bombas  │  │ Dispensador │  │ Dispensador  │  │ Generador│
    │  Peristáltic│  │  de Vasos   │  │   de Hielo   │  │  Burbujas│
    │    as       │  │             │  │              │  │          │
    └─────────────┘  └─────────────┘  └──────────────┘  └──────────┘
```

## Flujo de Comunicación

```
1. Servidor envía comando
   ↓
2. TCP Client recibe → "PUMP-3"
   ↓
3. main.py.command_handler() parsea comando
   ↓
4. Identifica: acción = PUMP, número = 3
   ↓
5. Llama: pump_controller.activate_pump(3)
   ↓
6. GPIOController.set_pin_high(GPIO 22)
   ↓
7. Thread espera duration (3 segundos por defecto)
   ↓
8. GPIOController.set_pin_low(GPIO 22)
   ↓
9. TCP Client envía: "OK:PUMP-3"
   ↓
10. Servidor recibe confirmación
```

## Estructura de Clases

```
BarController (main.py)
├── TCPClient (network/tcp_client.py)
│   ├── connect()
│   ├── receive_command()
│   ├── process_command()
│   └── send_response()
│
└── Hardware Controllers
    ├── GPIOController (hardware/gpio_controller.py)
    │   ├── initialize()
    │   ├── setup_output_pin()
    │   ├── set_pin_high()
    │   ├── set_pin_low()
    │   └── cleanup()
    │
    ├── PumpController (hardware/devices/pump_controller.py)
    │   ├── activate_pump(number, duration)
    │   ├── stop_pump(number)
    │   ├── stop_all_pumps()
    │   └── get_status()
    │
    ├── CupDispenser (hardware/devices/cup_dispenser.py)
    │   ├── dispense(quantity, duration)
    │   ├── stop()
    │   └── get_status()
    │
    ├── IceDispenser (hardware/devices/ice_dispenser.py)
    │   ├── dispense(duration)
    │   ├── stop()
    │   └── get_status()
    │
    └── BubbleMaker (hardware/devices/bubble_maker.py)
        ├── activate(duration)
        ├── stop()
        └── get_status()
```

## Protocolo de Comandos

### Formato
```
COMANDO[-PARÁMETRO]\n
```

### Tabla de Comandos

| Servidor → Raspberry | Raspberry → Servidor | Descripción |
|----------------------|----------------------|-------------|
| `PUMP-1\n` | `OK:PUMP-1\n` | Activa bomba 1 |
| `PUMP-8\n` | `OK:PUMP-8\n` | Activa bomba 8 |
| `CUP\n` | `OK:CUP\n` | Dispensa vaso |
| `ICE\n` | `OK:ICE\n` | Dispensa hielo |
| `BUBBLES\n` | `OK:BUBBLES\n` | Activa burbujas |
| `STATUS\n` | `STATUS:READY\n` | Consulta estado |
| `STOP\n` | `OK:STOP\n` | Detiene todo |
| `EXIT\n` | `OK:EXIT\n` | Cierra conexión |
| `INVALID\n` | `ERROR:UNKNOWN_COMMAND:INVALID\n` | Comando no válido |

## Secuencia de Receta Típica

```
Mojito:
─────────────────────────────────────────────────
Tiempo | Comando  | Acción              | Estado
─────────────────────────────────────────────────
  0s   | CUP      | Dispensa vaso       | ▶
 2s    |          |                     | ✓
 2s    | PUMP-1   | Ron (3s)            | ▶
 5s    |          |                     | ✓
 5s    | PUMP-3   | Agua gas (3s)       | ▶
 8s    |          |                     | ✓
 8s    | ICE      | Hielo (3s)          | ▶
11s    |          |                     | ✓
11s    | BUBBLES  | Efecto (5s)         | ▶
16s    |          |                     | ✓
─────────────────────────────────────────────────
Total: 16 segundos
```

## Estados del Sistema

```
┌─────────┐
│  INIT   │ ← Sistema iniciando
└────┬────┘
     │
     ▼
┌─────────┐
│ WAITING │ ← Esperando conexión TCP
└────┬────┘
     │
     ▼
┌─────────┐
│CONNECTED│ ← Conectado, esperando comandos
└────┬────┘
     │
     ├──► BUSY    (ejecutando acción)
     │      └──► CONNECTED
     │
     ├──► ERROR   (error en dispositivo)
     │      └──► CONNECTED
     │
     └──► EXIT    (cierre ordenado)
            └──► CLEANUP → FIN
```

## Manejo de Errores

```
Error de conexión TCP
├── Intento de reconexión cada 5 segundos
└── Máximo: infinitos intentos (hasta Ctrl+C)

Error en dispositivo
├── Log del error
├── Envío de ERROR al servidor
└── Sistema continúa operando

Error crítico (GPIO)
├── Stop all devices
├── GPIO cleanup
└── Cierre del sistema
```

## Threading

```
Main Thread
├── TCP Client (blocking loop)
├── Command Handler (sync)
└── Spawns threads:
    ├── Pump 1 timer thread
    ├── Pump 2 timer thread
    ├── ...
    ├── Cup dispenser timer thread
    ├── Ice dispenser timer thread
    └── Bubble maker timer thread
```

## Seguridad

```
Capa 1: Red
├── Solo acepta conexiones de IP configurada
└── Sin autenticación (red privada)

Capa 2: Comandos
├── Validación de formato
├── Validación de parámetros (1-8 para bombas)
└── Límites de duración

Capa 3: Hardware
├── Timeouts automáticos
├── Estado busy para evitar conflictos
└── Cleanup automático en shutdown
```
