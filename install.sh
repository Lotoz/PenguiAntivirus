#!/bin/bash

# Verificar que se ejecute con sudo
if [ "$EUID" -ne 0 ]; then
  echo " Por favor, ejecuta el instalador con sudo: sudo ./install.sh o asigna los permisos correspondientes"
  exit 1
fi

INSTALL_DIR="/opt/auditoria_cli"

echo "Instalando Suite de Auditoría en $INSTALL_DIR..."

# Instalar python3-venv según la distribución del servidor destino
if command -v apt-get &> /dev/null; then
    #apt-get genera error probar si con esto funciona
    apt update && apt install -y python3-venv python3-pip
elif command -v dnf &> /dev/null; then
    dnf install -y python3 python3-pip
elif command -v pacman &> /dev/null; then
    pacman -Sy --noconfirm python python-pip
fi

# Copiar los archivos del proyecto a /opt/auditoria_cli
mkdir -p "$INSTALL_DIR"
cp *.py "$INSTALL_DIR/"
cp requirements.txt "$INSTALL_DIR/"

# Crear el entorno virtual nuevo en ese PC e instalar Rich
python3 -m venv "$INSTALL_DIR/env"
"$INSTALL_DIR/env/bin/pip" install --upgrade pip
"$INSTALL_DIR/env/bin/pip" install -r "$INSTALL_DIR/requirements.txt"

# Crear el comando global en /usr/local/bin/auditar
cat << 'EOF' > /usr/local/bin/auditar
#!/bin/bash
/opt/auditoria_cli/env/bin/python /opt/auditoria_cli/main.py "$@"
EOF

chmod +x /usr/local/bin/auditar

echo "¡Instalación completada! Ahora puedes ejecutar 'sudo auditar' desde cualquier lugar."
