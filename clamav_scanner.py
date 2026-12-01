from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from utils import console, Utils

class ClamAVScanner:
    def __init__(self, output_dir):
        self.output_dir = output_dir

    def update(self):
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="[cyan]Actualizando base de datos de ClamAV (freshclam)...", total=None)
            # En sistemas Linux a veces el demonio bloquea freshclam, lo detenemos temporalmente si es necesario o ejecutamos directo
            Utils.run_command("freshclam")
        console.print("[bold green]Base de firmas de ClamAV actualizada.[/bold green]\n")

    def run_interactive(self):
        console.print("\n[bold blue]--- Configuración de ClamAV ---[/bold blue]")
        
        # Verificamos el binario 'clamscan' e instalamos el paquete 'clamav' si falta
        if not Utils.ensure_installed(binary_name="clamscan", package_name="clamav"):
            return

        if Confirm.ask("¿Deseas actualizar ClamAV antes de empezar?"):
            self.update()

        target_dir = Prompt.ask("¿Qué directorio deseas analizar?", default="/tmp")
        
        modo_vista = Prompt.ask(
            "¿Qué salida deseas ver y guardar? [1] Solo infectados [2] Salida completa (todos los archivos)",
            choices=["1", "2"], default="1"
        )
        solo_infectados = (modo_vista == "1")

        self.scan(target_dir, solo_infectados)

    def scan(self, target_dir, solo_infectados):
        # Si elige solo infectados pasamos --infected, de lo contrario escanea mostrando todo
        flag_infected = "--infected" if solo_infectados else ""
        cmd = f"clamscan -r {target_dir} {flag_infected}"

        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description=f"[cyan]Escaneando {target_dir} con ClamAV...", total=None)
            output = Utils.run_command(cmd)

        # Guardar en el fichero según la preferencia del usuario
        Utils.save_report(self.output_dir, "clamav_report.txt", output)

        # Mostrar en terminal si el usuario pidió ver toda la salida
        if not solo_infectados:
            console.print("\n[bold cyan]--- Salida Completa de ClamAV ---[/bold cyan]")
            console.print(output)

        # Tabla resumen final de amenazas encontradas
        infected_files = [line for line in output.split('\n') if "FOUND" in line]
        if infected_files:
            table = Table(title="Amenazas Detectadas por ClamAV", title_style="bold red")
            table.add_column("Archivo Infectado", style="red", overflow="fold")
            table.add_column("Amenaza", style="yellow")
            for line in infected_files:
                parts = line.split(': ')
                if len(parts) == 2:
                    table.add_row(parts[0], parts[1].replace(' FOUND', ''))
            console.print(table)
        else:
            console.print("[bold green]ClamAV: Sistema limpio. No se detectaron amenazas.[/bold green]\n")