#!/usr/bin/env python3
import os
import sys
from rich.panel import Panel
from rich.prompt import Prompt
from utils import console
from menu import AppMenu

def verificar_root():
    """Verifica que el script se esté ejecutando con permisos sudo/root."""
    if os.geteuid() != 0:
        console.print("[bold red]Advertencia:[/bold red] Se recomienda ejecutar con [bold yellow]sudo[/bold yellow] para que Lynis, RKHunter y Freshclam funcionen sin errores de permisos.\n")

def main():
    console.clear()
    verificar_root()
    
    console.print(Panel.fit("[bold cyan]Suite CLI de Auditoría de Seguridad Linux[/bold cyan]", border_style="cyan"))
    
    # Preguntar dónde guardar los reportes antes de arrancar el menú
    output_dir = Prompt.ask(
        "\n[bold cyan]Antes de comenzar, ¿en qué carpeta deseas guardar los reportes generados?[/bold cyan]", 
        default="./reportes_auditoria"
    )
    
    # Crear la carpeta si no existe
    try:
        os.makedirs(output_dir, exist_ok=True)
        console.print(f"[bold green]Carpeta configurada en:[/bold green] [dim]{os.path.abspath(output_dir)}[/dim]")
    except Exception as e:
        console.print(f"[bold red]No se pudo crear la carpeta de salida: {e}[/bold red]")
        sys.exit(1)

    # Iniciar el menú de herramientas
    menu = AppMenu(output_dir)
    menu.mostrar_menu()

if __name__ == "__main__":
    main()
