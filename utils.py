import subprocess
import os
import shutil
from datetime import datetime
from rich.console import Console
from rich.prompt import Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()

class Utils:
    @staticmethod
    def run_command(command):
        #Ejecuta un comando en el sistema y devuelve stdout + stderr
        try:
            result = subprocess.run(
                command, shell=True, text=True, 
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            return result.stdout + result.stderr
        except Exception as e:
            return str(e)

    @staticmethod
    def save_report(output_dir, filename, content):
        # Guarda el contenido añadiendo fecha y hora al nombre del archivo para no sobrescribir
        # Generamos el timestamp con formato Año-Mes-Día_Hora-Minuto-Segundo
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        
        # Separamos el nombre de la extensión (ej: 'lynis_report' y '.txt')
        nombre_base, extension = os.path.splitext(filename)
        
        # Construimos el nuevo nombre con la fecha y hora
        nuevo_filename = f"{nombre_base}_{timestamp}{extension}"
        filepath = os.path.join(output_dir, nuevo_filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            console.print(f"[dim] Reporte guardado en: {os.path.abspath(filepath)}[/dim]")
        except Exception as e:
            console.print(f"[bold red] Error al guardar {nuevo_filename}: {e}[/bold red]")

    @staticmethod
    def get_install_command(package_name):
        #Devuelve el comando de instalación según el gestor de paquetes detectado
        if shutil.which("apt-get"):
            return f"apt-get update && apt-get install -y {package_name}"
        elif shutil.which("dnf"):
            return f"dnf install -y {package_name}"
        elif shutil.which("yum"):
            return f"yum install -y {package_name}"
        elif shutil.which("pacman"):
            return f"pacman -Sy --noconfirm {package_name}"
        elif shutil.which("zypper"):
            return f"zypper install -y {package_name}"
        elif shutil.which("apk"):
            return f"apk add {package_name}"
        return None

    @staticmethod
    def get_update_command(package_name):
        #Devuelve el comando de actualización según el gestor de paquetes detectado.
        if shutil.which("apt-get"):
            return f"apt-get update && apt-get install --only-upgrade -y {package_name}"
        elif shutil.which("dnf"):
            return f"dnf upgrade -y {package_name}"
        elif shutil.which("yum"):
            return f"yum update -y {package_name}"
        elif shutil.which("pacman"):
            return f"pacman -Syu --noconfirm {package_name}"
        elif shutil.which("zypper"):
            return f"zypper update -y {package_name}"
        elif shutil.which("apk"):
            return f"apk upgrade {package_name}"
        return None

    @staticmethod
    def ensure_installed(binary_name, package_name=None):
        """
        Verifica si un binario existe en el sistema.
        Si no existe, ofrece instalar el paquete correspondiente.
        Retorna True si está listo para usarse, False en caso contrario.
        """
        if package_name is None:
            package_name = binary_name

        # 1. Si el comando ya existe en el PATH, todo está listo
        if shutil.which(binary_name):
            return True

        # 2. Si no existe, avisamos y ofrecemos instalarlo
        console.print(f"\n[bold yellow] La herramienta '{binary_name}' no está instalada en este sistema.[/bold yellow]")
        
        if Confirm.ask(f"¿Deseas instalar el paquete [bold cyan]{package_name}[/bold cyan] automáticamente ahora?"):
            install_cmd = Utils.get_install_command(package_name)
            
            if not install_cmd:
                console.print(
                    f"[bold red]No se detectó un gestor de paquetes compatible.[/bold red]\n"
                    f"Por favor, instala '{package_name}' manualmente."
                )
                return False

            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                progress.add_task(description=f"[cyan]Instalando {package_name} (esto puede tardar unos minutos)...", total=None)
                output = Utils.run_command(install_cmd)

            # Comprobamos de nuevo tras la instalación para confirmar que fue exitosa
            if shutil.which(binary_name):
                console.print(f"[bold green]{package_name} se ha instalado correctamente.[/bold green]")
                return True
            else:
                console.print(f"[bold red]Error al instalar {package_name}. Detalles del sistema:[/bold red]\n{output}")
                return False
        else:
            console.print(f"[dim]Omitiendo el uso de {binary_name}...[/dim]")
            return False