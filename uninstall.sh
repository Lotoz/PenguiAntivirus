#!/bin/bash

# Verificar permisos de superusuario 
if [ "$EUID" -ne 0 ]; then
  echo "Por favor, ejecuta el desinstalador con sudo: sudo ./uninstall.sh o asigna los permisos correspondientess"
  exit 1
fi

INSTALL_DIR="/opt/auditoria_cli"
BIN_PATH="/usr/local/bin/auditar"

echo "Iniciando desinstalación de la Suite de Auditoría... :C"

# Eliminar el comando global en /usr/local/bin
if [ -f "$BIN_PATH" ] || [ -L "$BIN_PATH" ]; then
    rm -f "$BIN_PATH"
    echo "✔ Comando global '$BIN_PATH' eliminado."
else
    echo "ℹ El comando '$BIN_PATH' no existía."
fi

# Eliminar la carpeta de instalación (/opt/auditoria_cli) y su entorno virtual
if [ -d "$INSTALL_DIR" ]; then
    rm -rf "$INSTALL_DIR"
    echo " Directorio '$INSTALL_DIR' y entorno virtual eliminados."
else
    echo "El directorio '$INSTALL_DIR' no existía."
fi

# Preguntar opcionalmente si desea desinstalar las herramientas del sistema
echo ""
read -p "¿Deseas desinstalar también ClamAV, Lynis y RKHunter del sistema? (s/N): " respuesta
if [[ "$respuesta" =~ ^[SsYy]$ ]]; then
    echo "⏳ Desinstalando herramientas de seguridad..."
    if command -v apt-get &> /dev/null; then
        apt-get remove --purge -y clamav lynis rkhunter && apt-get autoremove -y
    elif command -v dnf &> /dev/null; then
        dnf remove -y clamav lynis rkhunter
    elif command -v yum &> /dev/null; then
        yum remove -y clamav lynis rkhunter
    elif command -v pacman &> /dev/null; then
        pacman -Rns --noconfirm clamav lynis rkhunter
    elif command -v zypper &> /dev/null; then
        zypper remove -y clamav lynis rkhunter
    elif command -v apk &> /dev/null; then
        apk del clamav lynis rkhunter
    else
        echo "No se detectó un gestor de paquetes compatible para desinstalar las herramientas."
    fi
    echo "Herramientas del sistema desinstaladas."
else
    echo "Se conservaron ClamAV, Lynis y RKHunter en el sistema."
fi

echo ""
echo "¡Desinstalación completada limpiamente! (Tus carpetas de reportes generados no han sido borradas)."
echo "¡Gracias por usar la app! :D"