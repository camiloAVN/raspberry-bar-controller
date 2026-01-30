/**
 * Ejemplo de Servidor Node.js para Bar Automatizado
 * Este es un servidor de referencia para probar la Raspberry Pi
 */

const net = require('net');
const readline = require('readline');

// Configuración
const PORT = 5000;
const HOST = '0.0.0.0'; // Escucha en todas las interfaces

// Crear interfaz de lectura de comandos
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

// Almacenar cliente conectado
let raspberryClient = null;

// Crear servidor TCP
const server = net.createServer((socket) => {
  console.log('\n✅ Raspberry Pi conectada:', socket.remoteAddress);
  raspberryClient = socket;

  // Configurar encoding
  socket.setEncoding('utf8');

  // Evento: Datos recibidos de la Raspberry
  socket.on('data', (data) => {
    const response = data.toString().trim();
    console.log('📥 Respuesta de Raspberry:', response);
  });

  // Evento: Cliente desconectado
  socket.on('end', () => {
    console.log('❌ Raspberry Pi desconectada');
    raspberryClient = null;
  });

  // Evento: Error
  socket.on('error', (err) => {
    console.error('❌ Error de socket:', err.message);
    raspberryClient = null;
  });
});

// Iniciar servidor
server.listen(PORT, HOST, () => {
  console.log('═════════════════════════════════════════════════');
  console.log('   SERVIDOR BAR AUTOMATIZADO - NODE.JS');
  console.log('═════════════════════════════════════════════════');
  console.log(`🌐 Servidor escuchando en ${HOST}:${PORT}`);
  console.log('⏳ Esperando conexión de Raspberry Pi...\n');
  console.log('Comandos disponibles:');
  console.log('  - PUMP-1 a PUMP-8 : Activar bombas');
  console.log('  - CUP            : Dispensar vaso');
  console.log('  - ICE            : Dispensar hielo');
  console.log('  - BUBBLES        : Activar burbujas');
  console.log('  - STATUS         : Consultar estado');
  console.log('  - STOP           : Detener todo');
  console.log('  - EXIT           : Cerrar conexión');
  console.log('  - RECIPE [name]  : Ejecutar receta');
  console.log('  - help           : Mostrar ayuda');
  console.log('  - quit           : Cerrar servidor');
  console.log('═════════════════════════════════════════════════\n');
  
  promptCommand();
});

// Función para enviar comando a la Raspberry
function sendCommand(command) {
  if (!raspberryClient) {
    console.log('❌ Raspberry Pi no está conectada');
    return false;
  }

  try {
    raspberryClient.write(command + '\n');
    console.log('📤 Comando enviado:', command);
    return true;
  } catch (err) {
    console.error('❌ Error enviando comando:', err.message);
    return false;
  }
}

// Recetas predefinidas
const recipes = {
  mojito: [
    { cmd: 'CUP', delay: 0 },
    { cmd: 'PUMP-1', delay: 2000 },      // Ron
    { cmd: 'PUMP-3', delay: 3500 },      // Agua con gas
    { cmd: 'ICE', delay: 4000 },         // Hielo
    { cmd: 'BUBBLES', delay: 7500 }      // Efecto
  ],
  margarita: [
    { cmd: 'CUP', delay: 0 },
    { cmd: 'PUMP-2', delay: 2000 },      // Tequila
    { cmd: 'PUMP-5', delay: 3500 },      // Triple sec
    { cmd: 'PUMP-7', delay: 5000 },      // Limón
    { cmd: 'ICE', delay: 6500 }
  ],
  test: [
    { cmd: 'PUMP-1', delay: 0 },
    { cmd: 'PUMP-2', delay: 3500 },
    { cmd: 'PUMP-3', delay: 7000 }
  ]
};

// Ejecutar receta
function executeRecipe(recipeName) {
  const recipe = recipes[recipeName.toLowerCase()];
  
  if (!recipe) {
    console.log(`❌ Receta '${recipeName}' no encontrada`);
    console.log('Recetas disponibles:', Object.keys(recipes).join(', '));
    return;
  }

  console.log(`🍹 Ejecutando receta: ${recipeName}`);
  
  recipe.forEach((step, index) => {
    setTimeout(() => {
      console.log(`  Paso ${index + 1}/${recipe.length}: ${step.cmd}`);
      sendCommand(step.cmd);
    }, step.delay);
  });
}

// Mostrar ayuda
function showHelp() {
  console.log('\n═══ AYUDA ═══');
  console.log('Comandos básicos:');
  console.log('  PUMP-1 a PUMP-8  - Activa la bomba correspondiente');
  console.log('  CUP              - Dispensa un vaso');
  console.log('  ICE              - Dispensa hielo');
  console.log('  BUBBLES          - Activa burbujas');
  console.log('  STATUS           - Consulta estado del sistema');
  console.log('  STOP             - Detiene todos los dispositivos');
  console.log('  EXIT             - Cierra la conexión con Raspberry');
  console.log('\nComandos del servidor:');
  console.log('  RECIPE mojito    - Ejecuta receta de mojito');
  console.log('  RECIPE margarita - Ejecuta receta de margarita');
  console.log('  RECIPE test      - Ejecuta secuencia de prueba');
  console.log('  help             - Muestra esta ayuda');
  console.log('  quit             - Cierra el servidor\n');
}

// Prompt para comandos
function promptCommand() {
  rl.question('Comando> ', (input) => {
    const command = input.trim();

    if (!command) {
      promptCommand();
      return;
    }

    // Comandos locales del servidor
    if (command.toLowerCase() === 'quit') {
      console.log('\n👋 Cerrando servidor...');
      if (raspberryClient) {
        sendCommand('EXIT');
      }
      server.close();
      rl.close();
      process.exit(0);
      return;
    }

    if (command.toLowerCase() === 'help') {
      showHelp();
      promptCommand();
      return;
    }

    // Comando RECIPE
    if (command.toUpperCase().startsWith('RECIPE ')) {
      const recipeName = command.substring(7).trim();
      executeRecipe(recipeName);
      promptCommand();
      return;
    }

    // Enviar comando a la Raspberry
    sendCommand(command.toUpperCase());
    promptCommand();
  });
}

// Manejo de errores del servidor
server.on('error', (err) => {
  console.error('❌ Error del servidor:', err.message);
  process.exit(1);
});

// Manejo de cierre
process.on('SIGINT', () => {
  console.log('\n\n🛑 Interrupción detectada');
  if (raspberryClient) {
    sendCommand('EXIT');
  }
  server.close();
  rl.close();
  process.exit(0);
});
