import shutil
from rich.panel import Panel
from rich.prompt import Prompt
from utils import console
from clamav_scanner import ClamAVScanner
from lynis_scanner import LynisScanner
from rkhunter_scanner import RKHunterScanner

class AppMenu:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.clamav = ClamAVScanner(output_dir)
        self.lynis = LynisScanner(output_dir)
        self.rkhunter = RKHunterScanner(output_dir)

    def _estado(self, binary):
        """Devuelve una etiqueta visual indicando si el binario está en el sistema."""
        if shutil.which(binary):
            return "[bold green][Instalado][/bold green]"
        return "[bold yellow][No instalado][/bold yellow]"

    def mostrar_menu(self):
        while True:
            console.print("\n")
            opciones = (
                f"[bold cyan]1.[/bold cyan] ClamAV (Antivirus y Malware)          {self._estado('clamscan')}\n"
                f"[bold cyan]2.[/bold cyan] Lynis (Auditoría y Hardening)         {self._estado('lynis')}\n"
                f"[bold cyan]3.[/bold cyan] RKHunter (Detección de Rootkits)      {self._estado('rkhunter')}\n"
                f"[bold cyan]4.[/bold cyan] Ejecutar TODAS las herramientas\n"
                f"[bold red]5.[/bold red] Salir"
            )
            console.print(Panel(opciones, title="[bold green]Menú Principal de Auditoría[/bold green]", expand=False))
            
            eleccion = Prompt.ask("Selecciona qué herramienta deseas utilizar", choices=["1", "2", "3", "4", "5"])

            if eleccion == "1":
                self.clamav.run_interactive()
            elif eleccion == "2":
                self.lynis.run_interactive()
            elif eleccion == "3":
                self.rkhunter.run_interactive()
            elif eleccion == "4":
                self.clamav.run_interactive()
                self.lynis.run_interactive()
                self.rkhunter.run_interactive()
            elif eleccion == "5":
                console.print("[bold cyan]¡Saliendo de la aplicación! Tus reportes están en:[/bold cyan] " + self.output_dir)
                break