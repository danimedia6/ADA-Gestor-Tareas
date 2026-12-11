"""Punto de entrada de ADA-Gestor-Tareas."""

import tkinter as tk

from app.services.task_manager import TaskManager
from app.ui.main_window import MainWindow


def main() -> None:
    """Abre la ventana principal e inicia el bucle de eventos."""
    root = tk.Tk()
    MainWindow(root, TaskManager())
    root.mainloop()


if __name__ == "__main__":
    main()
