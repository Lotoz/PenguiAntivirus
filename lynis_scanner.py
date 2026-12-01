import re
import shutil
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from utils import console, Utils

class LynisScanner:
    def __init__(self, output_dir):
        self.output_dir = output_dir

    def _detectar_comando_actualizacion(self):
       # Detecta el gestor de paquetes del sistema y devuelve el comando adecuado
        if shutil.which("apt-get"):
            return "apt-get update && apt-get install --only-upgrade lynis -y"
        elif shutil.which("dnf"):
            return "dnf upgrade lynis -y"
        elif shutil.which("yum"):
            return "yum update lynis -y"
        elif shutil.which("pacman"):
            return "pacman -Syu lynis --noconfirm"
        elif shutil.which("zypper"):
            return "zypper update -y lynis"
        elif shutil.which("apk"):
            return "apk upgrade lynis"
        return None

    def update(self):
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="[cyan]Comprobando estado de versión de Lynis...", total=None)
            info_output = Utils.run_command("lynis update info")

        update_cmd = Utils.get_update_command("lynis")

        if update_cmd:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                progress.add_task(description="[cyan]Actualizando Lynis mediante el gestor del sistema...", total=None)
                Utils.run_command(update_cmd)
            console.print("[bold green]✔ Lynis verificado/actualizado mediante el gestor de paquetes.[/bold green]\n")
        else:
            console.print(
                "[bold yellow]⚠ No se detectó un gestor de paquetes estándar.[/bold yellow]\n"
                "Por favor, actualiza Lynis manualmente.\n"
            )

        if "Outdated" in info_output or "Desactualizado" in info_output:
            console.print("[dim yellow]Nota: La versión del repositorio de tu distribución es anterior a la última publicada por Cisofy.[/dim yellow]\n")

    def run_interactive(self):
        console.print("\n[bold blue]--- Configuración de Lynis ---[/bold blue]")
        
        # Verificamos si lynis está instalado antes de preguntar nada más
        if not Utils.ensure_installed("lynis"):
            return

        if Confirm.ask("¿Deseas comprobar y actualizar Lynis?"):
            self.update()

        modo_reporte = Prompt.ask(
            "¿Qué deseas guardar y ver en el reporte? [1] Solo resultados finales [2] Todo el reporte completo",
            choices=["1", "2"], default="1"
        )
        solo_final = (modo_reporte == "1")

        self.scan(solo_final)

    def scan(self, solo_final):
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="[cyan]Auditando el sistema con Lynis...", total=None)
            output = Utils.run_command("lynis audit system --quick --cronjob")

        # Limpiamos códigos de escape ANSI por si Lynis los inyecta
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        clean_output = ansi_escape.sub('', output)

        # Extraemos la sección de resultados finales de Lynis
        if "Lynis security scan details" in clean_output:
            resultados_finales = "=== Resultados Finales de Lynis ===\n" + clean_output.split("Lynis security scan details")[1]
        else:
            # Fallback en caso de que cambie el idioma o versión
            resultados_finales = "\n".join(clean_output.split('\n')[-35:])

        # Guardamos en el fichero lo que el usuario seleccionó
        contenido_guardar = resultados_finales if solo_final else clean_output
        Utils.save_report(self.output_dir, "lynis_report.txt", contenido_guardar)

        # Si pidió todo el reporte, lo imprimimos antes del resumen final
        if not solo_final:
            console.print("\n[bold cyan]--- Reporte Completo de Lynis ---[/bold cyan]")
            console.print(clean_output)

        # Mostrar SIEMPRE en pantalla los resultados finales al terminar el análisis
        console.print("\n[bold cyan]--- Resultados Finales de Auditoría (Lynis) ---[/bold cyan]")
        console.print(resultados_finales)

        # Panel con el índice de seguridad (Hardening Index)
        match = re.search(r"Hardening index\s+:\s+\[(\d+)\]", clean_output)
        warnings = len(re.findall(r"\[WARNING\]|Warning:", clean_output))

        if match:
            score = int(match.group(1))
            color = "green" if score > 70 else "yellow" if score > 50 else "red"
            resumen = f"Puntuación de endurecimiento (Hardening Index): [bold {color}]{score}/100[/bold {color}]\n"
            if warnings > 0:
                resumen += f"\n[bold yellow]Se encontraron {warnings} advertencias.[/bold yellow]"
            else:
                resumen += "\n[bold green]No se encontraron advertencias críticas.[/bold green]"

            panel = Panel(resumen, title="[bold blue]Resumen Ejecutivo Lynis", border_style="blue", expand=False)
            console.print(panel)