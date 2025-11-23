import os
import sys
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.panel import Panel
from tareas import GestorTareas

"""
Se utiliza la biblioteca Rich para mejorar la experiencia del usuario. 

Rich es una biblioteca de Python para añadir formato y estilo a la salida de la terminal. Permite el uso de colores, tablas y paneles que convierten el texto plano en interfaces de línea de comandos modernas y fáciles de leer, lo que mejora enormemente la experiencia del usuario.

El modulo Prompt de Rich se utiliza para solicitar datos al usuario. Pero no tiene soporte para internacionalización, por eso algunos textos se muestran en inglés. (Habría que interceptar los textos para traducirlos antes de mostrarlos)
El modulo Console de Rich se utiliza para imprimir la salida de la terminal de manera formateada.
"""

# Inicialización de Rich Console
console = Console()
gestor = GestorTareas()


def limpiar_pantalla():
    # Limpia la consola para mantener la interfaz ordenada.
    os.system("cls" if os.name == "nt" else "clear")


def mostrar_menu():
    # Utiliza un Panel de rich para destacar el título y opciones coloreadas para facilitar la lectura rápida.
    console.print(
        Panel.fit("[bold blue]Gestor de Tareas[/bold blue]", border_style="blue")
    )
    console.print("1. [green]Agregar tarea[/green]")
    console.print("2. [cyan]Listar tareas[/cyan]")
    console.print("3. [yellow]Editar tarea[/yellow]")
    console.print("4. [magenta]Completar tarea[/magenta]")
    console.print("5. [red]Eliminar tarea[/red]")
    console.print("6. [white]Salir[/white]")


def agregar_tarea_ui():
    # Interfaz para agregar una nueva tarea.
    console.print("[bold green]Agregar Nueva Tarea[/bold green]")
    titulo = Prompt.ask("Título")
    descripcion = Prompt.ask("Descripción")
    prioridad = Prompt.ask(
        "Prioridad", choices=["alta", "media", "baja"], default="media"
    )

    gestor.agregar_tarea(titulo, descripcion, prioridad)
    console.print("[bold green]Tarea agregada exitosamente![/bold green]")


def listar_tareas_ui(pausa=True):
    # Muestra las tareas en formato de tabla.
    # Si pausa es True, espera input del usuario antes de continuar.
    # Si pausa es False, solo imprime la tabla (usado para la vista principal).
    tareas = gestor.listar_tareas()
    if not tareas:
        console.print("[yellow]No hay tareas registradas.[/yellow]")
        return

    # Se utiliza Table de rich para organizar la información de manera estructurada
    table = Table(title="Lista de Tareas")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Título", style="magenta")
    table.add_column("Descripción", style="white")
    table.add_column("Prioridad", style="yellow")
    table.add_column("Estado", style="green")

    for tarea in tareas:
        estado_color = "green" if tarea["estado"] == "completada" else "red"
        prioridad_color = (
            "red"
            if tarea["prioridad"] == "alta"
            else "yellow" if tarea["prioridad"] == "media" else "blue"
        )

        table.add_row(
            str(tarea["id"]),
            tarea["titulo"],
            tarea["descripcion"],
            f"[{prioridad_color}]{tarea['prioridad']}[/{prioridad_color}]",
            f"[{estado_color}]{tarea['estado']}[/{estado_color}]",
        )

    console.print(table)
    if pausa:
        input("\nPresione Enter para continuar...")


def editar_tarea_ui():
    # Interfaz para editar una tarea existente.
    # No mostramos la lista aquí porque ya se muestra en el menú principal,
    # pero podríamos mostrarla de nuevo si el usuario lo prefiere.
    id_tarea = IntPrompt.ask("ID de la tarea a editar")

    tarea = gestor.buscar_tarea(id_tarea)
    if not tarea:
        console.print("[bold red]Tarea no encontrada.[/bold red]")
        return

    console.print(f"Editando tarea: [bold]{tarea['titulo']}[/bold]")
    console.print("Deje en blanco para mantener el valor actual.")

    titulo = Prompt.ask("Nuevo título", default=tarea["titulo"])
    descripcion = Prompt.ask("Nueva descripción", default=tarea["descripcion"])
    prioridad = Prompt.ask(
        "Nueva prioridad", choices=["alta", "media", "baja"], default=tarea["prioridad"]
    )

    if gestor.editar_tarea(id_tarea, titulo, descripcion, prioridad):
        console.print("[bold green]Tarea actualizada exitosamente![/bold green]")
    else:
        console.print("[bold red]Error al actualizar la tarea.[/bold red]")


def completar_tarea_ui():
    # Interfaz para marcar una tarea como completada.
    id_tarea = IntPrompt.ask("ID de la tarea a completar")

    if gestor.completar_tarea(id_tarea):
        console.print("[bold green]Tarea marcada como completada![/bold green]")
    else:
        console.print("[bold red]Tarea no encontrada.[/bold red]")


def eliminar_tarea_ui():
    # Interfaz para eliminar una tarea.
    id_tarea = IntPrompt.ask("ID de la tarea a eliminar")

    if gestor.eliminar_tarea(id_tarea):
        console.print("[bold green]Tarea eliminada exitosamente![/bold green]")
    else:
        console.print("[bold red]Tarea no encontrada.[/bold red]")


def main():
    # Bucle principal de la aplicación.
    # Muestra la lista de tareas y luego el menú de opciones en cada iteración.
    while True:
        limpiar_pantalla()
        # Requerimiento: Mostrar primero la lista de tareas
        listar_tareas_ui(pausa=False)
        console.print("")  # Espacio separador
        mostrar_menu()

        opcion = Prompt.ask(
            "Seleccione una opción", choices=["1", "2", "3", "4", "5", "6"]
        )

        if opcion == "1":
            agregar_tarea_ui()
            input("\nPresione Enter para continuar...")
        elif opcion == "2":
            listar_tareas_ui(pausa=True)
        elif opcion == "3":
            editar_tarea_ui()
            input("\nPresione Enter para continuar...")
        elif opcion == "4":
            completar_tarea_ui()
            input("\nPresione Enter para continuar...")
        elif opcion == "5":
            eliminar_tarea_ui()
            input("\nPresione Enter para continuar...")
        elif opcion == "6":
            console.print(
                "[bold blue]¡Gracias por usar el Gestor de Tareas![/bold blue]"
            )
            break


if __name__ == "__main__":
    try:
        # Intentamos ejecutar la función principal del programa.
        main()
    except KeyboardInterrupt:
        # Capturamos la interrupción de teclado (Ctrl+C) para cerrar el programa de manera elegante sin mostrar un error al usuario.
        console.print("\n[bold blue]¡Gracias por usar el Gestor de Tareas![/bold blue]")
        sys.exit(0)
