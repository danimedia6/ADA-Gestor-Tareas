"""Ventana de escritorio para gestionar las tareas activas."""

from textwrap import shorten
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Dict, Optional

from app.models.task import Task
from app.services.task_manager import TaskManager


_FIELDS = (
    ("id", "ID", ""),
    ("description", "Descripción", ""),
    ("priority", "Prioridad", "Media"),
    ("due_date", "Vencimiento (AAAA-MM-DD)", ""),
    ("category", "Categoría", "General"),
)


def _parse_id(value: str) -> int:
    value = value.strip()
    if not value.isdecimal():
        raise ValueError("Escribe un ID entero positivo.")
    try:
        task_id = int(value)
    except ValueError as error:
        raise ValueError("El ID indicado es demasiado largo.") from error
    if task_id <= 0:
        raise ValueError("Escribe un ID entero positivo.")
    return task_id


class MainWindow:
    """Presenta los datos y delega las operaciones al gestor de tareas."""

    def __init__(self, root: tk.Tk, manager: TaskManager) -> None:
        self._root = root
        self._manager = manager
        self._editing_id: Optional[int] = None
        self._fields = {
            field: tk.StringVar(master=root, value=default)
            for field, _, default in _FIELDS
        }
        self._search_id = tk.StringVar(master=root)
        self._count_text = tk.StringVar(master=root)
        self._next_text = tk.StringVar(master=root)
        self._form_title = tk.StringVar(master=root, value="Nueva tarea")
        self._save_text = tk.StringVar(master=root, value="Registrar tarea")
        self._status_text = tk.StringVar(master=root)
        self._build(root)
        self._refresh()

    def _build(self, root: tk.Tk) -> None:
        root.title("ADA · Gestor de tareas")
        root.geometry("1100x720")
        root.minsize(960, 640)
        root.configure(bg="#edf1f5")
        self._configure_styles(root)

        layout = ttk.Frame(root, style="Page.TFrame", padding=(24, 20))
        layout.pack(fill="both", expand=True)
        layout.columnconfigure(0, weight=1)
        layout.rowconfigure(2, weight=1)
        ttk.Label(layout, text="Gestor de tareas", style="Title.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 15),
        )

        summary = ttk.Frame(layout, style="Summary.TFrame", padding=(16, 10))
        summary.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        summary.columnconfigure(1, weight=1)
        ttk.Label(summary, text="Tareas activas", style="SummaryLabel.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 38),
        )
        ttk.Label(summary, text="Próxima tarea prioritaria", style="SummaryLabel.TLabel").grid(
            row=0, column=1, sticky="w",
        )
        ttk.Label(summary, textvariable=self._count_text, style="Count.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 38),
        )
        ttk.Label(summary, textvariable=self._next_text, style="SummaryValue.TLabel").grid(
            row=1, column=1, sticky="w",
        )

        content = ttk.Frame(layout, style="Page.TFrame")
        content.grid(row=2, column=0, sticky="nsew")
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)
        self._build_form(content)
        self._build_task_table(content)

        self._status_label = ttk.Label(layout, textvariable=self._status_text, style="Status.TLabel")
        self._status_label.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        self._id_entry.focus_set()

    @staticmethod
    def _configure_styles(root: tk.Tk) -> None:
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), foreground="#192a3d")
        style.configure("Page.TFrame", background="#edf1f5")
        style.configure("Panel.TFrame", background="#ffffff")
        style.configure("Panel.TLabel", background="#ffffff")
        style.configure("Title.TLabel", background="#edf1f5", font=("Segoe UI", 24, "bold"))
        style.configure("Section.TLabel", background="#ffffff", font=("Segoe UI", 13, "bold"))
        style.configure("Summary.TFrame", background="#20354d")
        style.configure("SummaryLabel.TLabel", background="#20354d", foreground="#d3dfeb")
        style.configure("SummaryValue.TLabel", background="#20354d", foreground="#ffffff",
                        font=("Segoe UI", 11, "bold"))
        style.configure("Count.TLabel", background="#20354d", foreground="#ffffff",
                        font=("Segoe UI", 17, "bold"))
        style.configure("TEntry", padding=5, fieldbackground="#ffffff")
        style.map("TEntry", fieldbackground=[("readonly", "#edf1f5")])
        style.configure("TCombobox", padding=5)
        style.map("TCombobox", fieldbackground=[("readonly", "#ffffff")])
        style.configure("TButton", padding=(10, 6), background="#edf1f5")
        style.map("TButton", background=[("active", "#dce6f1")])
        style.configure("Primary.TButton", background="#244e77", foreground="#ffffff",
                        font=("Segoe UI", 10, "bold"))
        style.map("Primary.TButton", background=[("active", "#1b3e60")])
        style.configure("Treeview", rowheight=30, background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", padding=(6, 7), background="#e6edf4",
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#c6dcef")],
                  foreground=[("selected", "#192a3d")])
        style.configure("Status.TLabel", background="#edf1f5", foreground="#285846")
        style.configure("Error.TLabel", background="#edf1f5", foreground="#992e37")

    def _build_form(self, parent: ttk.Frame) -> None:
        form = ttk.Frame(parent, style="Panel.TFrame", padding=16, width=284)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 16))
        form.columnconfigure(0, weight=1, minsize=248)
        ttk.Label(form, textvariable=self._form_title, style="Section.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 10),
        )

        for row, (field, label, _) in enumerate(_FIELDS):
            ttk.Label(form, text=label, style="Panel.TLabel").grid(
                row=2 * row + 1, column=0, sticky="w", pady=(0, 3),
            )
            if field == "priority":
                widget = ttk.Combobox(form, textvariable=self._fields[field], state="readonly",
                                      values=("Alta", "Media", "Baja"))
            else:
                widget = ttk.Entry(form, textvariable=self._fields[field])
            widget.grid(row=2 * row + 2, column=0, sticky="ew", pady=(0, 9))
            widget.bind("<Return>", lambda _event: self._save_task())
            if field == "id":
                self._id_entry = widget

        ttk.Button(form, textvariable=self._save_text, command=self._save_task,
                   style="Primary.TButton").grid(row=11, column=0, sticky="ew", pady=(5, 5))
        ttk.Button(form, text="Nueva tarea", command=self._new_task).grid(
            row=12, column=0, sticky="ew",
        )

    def _build_task_table(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=16)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(panel, style="Panel.TFrame")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        toolbar.columnconfigure(0, weight=1)
        ttk.Label(toolbar, text="Tareas registradas", style="Section.TLabel").grid(
            row=0, column=0, sticky="w",
        )
        ttk.Label(toolbar, text="ID", style="Panel.TLabel").grid(row=0, column=1, padx=(8, 5))
        search = ttk.Entry(toolbar, width=9, textvariable=self._search_id)
        search.grid(row=0, column=2)
        search.bind("<Return>", lambda _event: self._find_task())
        ttk.Button(toolbar, text="Buscar por ID", command=self._find_task).grid(
            row=0, column=3, padx=(6, 0),
        )

        table_frame = ttk.Frame(panel, style="Panel.TFrame")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        self._table = ttk.Treeview(table_frame, columns=tuple(field for field, _, _ in _FIELDS),
                                   show="headings", selectmode="browse", height=8)
        columns = (
            ("id", "ID", 56, 48, "center"),
            ("description", "Descripción", 202, 105, "w"),
            ("priority", "Prioridad", 80, 67, "center"),
            ("due_date", "Vencimiento", 104, 96, "center"),
            ("category", "Categoría", 98, 75, "w"),
        )
        for field, label, width, minimum, anchor in columns:
            self._table.heading(field, text=label, anchor=anchor)
            self._table.column(field, width=width, minwidth=minimum, anchor=anchor,
                               stretch=(field == "description"))
        self._table.tag_configure("alternate", background="#f2f6fa")
        self._table.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self._table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._table.configure(yscrollcommand=scrollbar.set)
        self._table.bind("<<TreeviewSelect>>", self._selection_changed)

        actions = ttk.Frame(panel, style="Panel.TFrame")
        actions.grid(row=2, column=0, sticky="e", pady=(10, 0))
        ttk.Button(actions, text="Completar seleccionada", command=self._complete_selected).grid(
            row=0, column=0, padx=(0, 8),
        )
        ttk.Button(actions, text="Completar prioritaria", command=self._complete_next,
                   style="Primary.TButton").grid(row=0, column=1)

    def _refresh(self) -> None:
        displayed = self._table.get_children()
        if displayed:
            self._table.delete(*displayed)
        for index, task in enumerate(self._manager.list_tasks()):
            self._table.insert(
                "", "end", iid=str(task.id),
                values=(task.id, task.description, task.priority, str(task.due_date), task.category),
                tags=("alternate",) if index % 2 else (),
            )
        if self._editing_id is not None and self._table.exists(str(self._editing_id)):
            self._highlight(self._editing_id)
        self._count_text.set(str(len(self._manager)))
        task = self._manager.peek_priority()
        if task is None:
            self._next_text.set("Sin tareas pendientes")
        else:
            description = shorten(task.description, width=46, placeholder="…")
            self._next_text.set(f"#{task.id} · {description}  |  {task.priority} · {task.due_date}")

    def _message(self, text: str, *, error: bool = False) -> None:
        self._status_text.set(text)
        self._status_label.configure(style="Error.TLabel" if error else "Status.TLabel")

    def _show_form_error(self, title: str, message: str) -> None:
        self._message(message, error=True)
        messagebox.showerror(title, message, parent=self._root)

    def _new_task(self) -> None:
        self._editing_id = None
        selection = self._table.selection()
        if selection:
            self._table.selection_remove(*selection)
        self._id_entry.state(["!readonly"])
        for field, _, default in _FIELDS:
            self._fields[field].set(default)
        self._form_title.set("Nueva tarea")
        self._save_text.set("Registrar tarea")
        self._id_entry.focus_set()
        self._message("")

    def _field_values(self) -> Dict[str, str]:
        fields = {field: self._fields[field].get().strip() for field, _, _ in _FIELDS if field != "id"}
        fields["category"] = fields["category"] or "General"
        return fields

    def _save_task(self) -> None:
        editing_id = self._editing_id
        title = (
            "No se pudo registrar la tarea" if editing_id is None else "No se pudo actualizar la tarea"
        )
        try:
            if editing_id is None:
                task = Task(id=_parse_id(self._fields["id"].get()), **self._field_values())
                self._manager.add_task(task)
            else:
                task = self._manager.update_task(editing_id, **self._field_values())
        except (TypeError, ValueError, RuntimeError) as error:
            self._show_form_error(title, str(error))
            return

        if task is None:
            assert editing_id is not None
            self._report_missing(editing_id, dialog_title=title)
            return

        self._refresh()
        if editing_id is None:
            self._new_task()
            self._message(f"Tarea #{task.id} registrada.")
        else:
            self._load_task(task)
            self._message(f"Tarea #{task.id} actualizada.")

    def _find_task(self) -> None:
        try:
            task_id = _parse_id(self._search_id.get())
        except ValueError as error:
            self._message(str(error), error=True)
            return
        task = self._manager.find_task(task_id)
        if task is None:
            self._message(f"No existe una tarea con el ID {task_id}.", error=True)
            return
        if not self._table.exists(str(task.id)):
            self._refresh()
        self._highlight(task.id)
        self._load_task(task)
        self._message(f"Tarea #{task.id} encontrada.")

    def _selected_id(self) -> Optional[int]:
        selection = self._table.selection()
        return int(selection[0]) if selection else None

    def _selection_changed(self, _event: tk.Event) -> None:
        task_id = self._selected_id()
        if task_id is None or task_id == self._editing_id:
            return
        task = self._manager.find_task(task_id)
        if task is None:
            self._report_missing(task_id)
            return
        self._load_task(task)
        self._message("")

    def _highlight(self, task_id: int) -> None:
        row = str(task_id)
        self._table.selection_set(row)
        self._table.focus(row)
        self._table.see(row)

    def _load_task(self, task: Task) -> None:
        self._editing_id = task.id
        self._fields["id"].set(str(task.id))
        self._fields["description"].set(task.description)
        self._fields["priority"].set(task.priority)
        self._fields["due_date"].set(str(task.due_date))
        self._fields["category"].set(task.category)
        self._id_entry.state(["readonly"])
        self._form_title.set(f"Editar tarea #{task.id}")
        self._save_text.set("Guardar cambios")

    def _report_missing(self, task_id: int, *, dialog_title: Optional[str] = None) -> None:
        self._new_task()
        self._refresh()
        message = f"La tarea #{task_id} ya no está disponible."
        if dialog_title is None:
            self._message(message, error=True)
        else:
            self._show_form_error(dialog_title, message)

    def _complete_selected(self) -> None:
        task_id = self._selected_id()
        if task_id is None:
            self._message("Selecciona una tarea en la tabla para completarla.", error=True)
            return
        try:
            completed = self._manager.complete_task(task_id)
        except RuntimeError as error:
            self._message(str(error), error=True)
            return
        if completed is None:
            self._report_missing(task_id)
            return
        self._show_completion(completed)

    def _complete_next(self) -> None:
        try:
            completed = self._manager.complete_next()
        except RuntimeError as error:
            self._message(str(error), error=True)
            return
        if completed is None:
            self._message("No hay tareas pendientes para completar.", error=True)
            return
        self._show_completion(completed)

    def _show_completion(self, task: Task) -> None:
        if task.id == self._editing_id:
            self._new_task()
        self._refresh()
        self._message(f"Tarea #{task.id} completada.")
