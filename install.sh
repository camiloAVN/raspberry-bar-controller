#!/bin/bash

# Script de instalación para Bar Automatizado - Raspberry Pi 4
# Autor: Camilo

echo "═══════════════════════════════════════════════════"
echo "   INSTALACIÓN BAR AUTOMATIZADO - RASPBERRY PI 4"
echo "═══════════════════════════════════════════════════"
echo ""

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar si estamos en Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/cpuinfo 2>/dev/null; then
    echo -e "${YELLOW}⚠️  Advertencia: No se detectó Raspberry Pi${NC}"
    echo "Este script está diseñado para Raspberry Pi"
    read -p "¿Desea continuar de todas formas? (s/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        exit 1
    fi
fi

echo -e "${GREEN}✓ Verificando Python 3...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 no está instalado${NC}"
    echo "Instalando Python 3..."
    sudo apt-get update
    sudo apt-get install -y python3 python3-pip
else
    echo -e "${GREEN}✓ Python 3 encontrado: $(python3 --version)${NC}"
fi

echo ""
echo -e "${GREEN}✓ Verificando pip3...${NC}"
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}❌ pip3 no está instalado${NC}"
    echo "Instalando pip3..."
    sudo apt-get install -y python3-pip
else
    echo -e "${GREEN}✓ pip3 encontrado: $(pip3 --version)${NC}"
fi

echo ""
echo -e "${GREEN}✓ Instalando dependencias...${NC}"
pip3 install -r requirements.txt

echo ""
echo -e "${GREEN}✓ Configurando permisos GPIO...${NC}"
sudo usermod -a -G gpio $USER

echo ""
echo -e "${GREEN}✓ Creando directorio de logs...${NC}"
mkdir -p logs

echo ""
echo "═══════════════════════════════════════════════════"
echo -e "${GREEN}✅ INSTALACIÓN COMPLETADA${NC}"
echo "═══════════════════════════════════════════════════"
echo ""
echo "📝 Próximos pasos:"
echo ""
echo "1. Configura la IP del servidor en config.py:"
echo "   nano config.py"
echo ""
echo "2. Conecta el hardware a los pines GPIO según README.md"
echo ""
echo "3. Ejecuta el sistema:"
echo "   python3 main.py"
echo ""
echo "   O con IP personalizada:"
echo "   python3 main.py 192.168.1.100 5000"
echo ""
echo "4. (Opcional) Crea un servicio systemd para inicio automático:"
echo "   sudo nano /etc/systemd/system/bar-controller.service"
echo ""
echo "═══════════════════════════════════════════════════"
echo ""
echo -e "${YELLOW}⚠️  NOTA: Es posible que necesites cerrar sesión y volver a"
echo "   iniciar para que los permisos GPIO tengan efecto${NC}"
echo ""
