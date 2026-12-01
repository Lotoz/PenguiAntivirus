from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from utils import console, Utils

class RKHunterScanner:
    def __init__(self, output_dir):
        self.output_dir = output_dir

    def update(self):
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="[cyan]Actualizando firmas de RKHunter...", total=None)
            Utils.run_command("rkhunter --update")
            Utils.run_command("rkhunter --propupd") # Actualiza propiedades de archivos del sistema para evitar falsos positivos
        console.print("[bold green]RKHunter actualizado correctamente.[/bold green]\n")

    def run_interactive(self):
        console.print("\n[bold blue]--- Configuración de RKHunter ---[/bold blue]")
        
        if not Utils.ensure_installed("rkhunter"):
            return
        if Confirm.ask("¿Deseas actualizar RKHunter antes de analizar?"):
            self.update()

        modo_reporte = Prompt.ask(
            "¿Qué deseas ver y guardar? [1] Solo el reporte final/advertencias [2] Toda la salida completa",
            choices=["1", "2"], default="1"
        )
        solo_final = (modo_reporte == "1")

        self.scan(solo_final)

    def scan(self, solo_final):
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="[cyan]Buscando rootkits con RKHunter...", total=None)
            # Ejecutamos sin colores ANSI (--nocolors) para que el fichero de texto quede limpio
            output = Utils.run_command("rkhunter -c --sk --nocolors")
            warnings_only = Utils.run_command("rkhunter -c --sk --rwo --nocolors")

        # Extraemos el resumen final ("System checks summary")
        if "System checks summary" in output:
            resumen_final = "System checks summary" + output.split("System checks summary")[1]
        else:
            resumen_final = "\n".join(output.split('\n')[-25:])

        # Preparamos el contenido según la elección del usuario
        if solo_final:
            contenido_reporte = f"=== ADVERTENCIAS DETECTADAS ===\n{warnings_only if warnings_only.strip() else 'Ninguna'}\n\n=== RESUMEN FINAL ===\n{resumen_final}"
        else:
            contenido_reporte = output

        # Guardamos en la carpeta elegida
        Utils.save_report(self.output_dir, "rkhunter_report.txt", contenido_reporte)

        # Mostramos por pantalla según la elección
        if not solo_final:
            console.print("\n[bold cyan]--- Salida Completa de RKHunter ---[/bold cyan]")
            console.print(output)
        else:
            console.print("\n[bold cyan]--- Resumen Final de RKHunter ---[/bold cyan]")
            console.print(resumen_final)

        # Tabla visual de advertencias
        if warnings_only.strip():
            table = Table(title="Advertencias de RKHunter", title_style="bold yellow")
            table.add_column("Descripción de la Advertencia", style="yellow")
            for line in warnings_only.strip().split('\n'):
                table.add_row(line.strip())
            console.print(table)
        else:
            console.print("[bold green]RKHunter: Sin advertencias de rootkits.[/bold green]\n")