"""Pruebas de presentación con Tcl y sin una pantalla gráfica."""

import tkinter as tk
import unittest
from tkinter import ttk
from unittest.mock import Mock, patch

from app.models.task import Task
from app.services.task_manager import TaskManager
from app.ui.main_window import MainWindow


class TableDouble:
    """Conserva filas y selección para probar los callbacks de la ventana."""

    def __init__(self):
        self.rows = {}
        self.selected = ()

    def get_children(self):
        return tuple(self.rows)

    def delete(self, *rows):
        for row in rows:
            del self.rows[row]
        self.selection_remove(*rows)

    def insert(self, _parent, _position, *, iid, values, tags):
        self.rows[iid] = values

    def exists(self, row):
        return row in self.rows

    def selection(self):
        return self.selected

    def selection_set(self, row):
        self.selected = (row,)

    def selection_remove(self, *rows):
        self.selected = tuple(row for row in self.selected if row not in rows)

    def focus(self, _row):
        pass

    def see(self, _row):
        pass


class HeadlessWindow(MainWindow):
    def _build(self, _root):
        self._table = TableDouble()
        self._id_entry = Mock(spec=ttk.Entry)
        self._status_label = Mock(spec=ttk.Label)


class MainWindowTest(unittest.TestCase):
    def setUp(self):
        self.manager = TaskManager()
        self.root = tk.Tcl()
        self.window = HeadlessWindow(self.root, self.manager)
        show_error = patch("app.ui.main_window.messagebox.showerror")
        self.show_error = show_error.start()
        self.addCleanup(show_error.stop)

    def fill_form(self, **changes):
        for field, value in changes.items():
            self.window._fields[field].set(value)

    def add(self, task_id, priority="Media"):
        self.fill_form(id=str(task_id), description=f"Tarea {task_id}",
                       due_date="2026-12-18", priority=priority)
        self.window._save_task()

    def assert_error(self, text):
        self.assertIn(text, self.window._status_text.get())
        self.window._status_label.configure.assert_called_with(style="Error.TLabel")

    def assert_form_error(self, title, text):
        self.assert_error(text)
        self.show_error.assert_called_once_with(title, self.window._status_text.get(), parent=self.root)

    def test_register_refreshes_table_and_summary_and_resets_form(self):
        self.fill_form(id=" 12 ", description=" Revisar informe ", priority="Alta",
                       due_date="2026-12-15", category=" ")
        self.window._save_task()

        self.assertEqual(self.manager.find_task(12), Task(12, "Revisar informe", "Alta", "2026-12-15"))
        self.assertEqual(self.window._table.rows["12"], (12, "Revisar informe", "Alta", "2026-12-15", "General"))
        self.assertEqual(self.window._count_text.get(), "1")
        self.assertIn("#12", self.window._next_text.get())
        self.assertEqual(self.window._fields["id"].get(), "")
        self.assertIn("registrada", self.window._status_text.get())

    def test_search_calls_manager_and_loads_matching_row(self):
        self.add(1)
        self.add(4, "Alta")
        self.window._search_id.set(" 04 ")
        with patch.object(self.manager, "find_task", wraps=self.manager.find_task) as find:
            self.window._find_task()
        find.assert_called_once_with(4)
        self.assertEqual(self.window._table.selection(), ("4",))
        self.assertEqual(self.window._fields["priority"].get(), "Alta")
        self.window._id_entry.state.assert_called_with(["readonly"])
        self.assertIn("encontrada", self.window._status_text.get())

    def test_selection_loads_task_and_save_updates_it(self):
        self.add(1, "Baja")
        self.add(2)
        original = self.manager.find_task(1)
        self.window._table.selection_set("1")
        self.window._selection_changed(None)
        self.assertEqual(self.window._fields["description"].get(), "Tarea 1")
        self.assertEqual(self.window._save_text.get(), "Guardar cambios")

        self.fill_form(description="Informe final", priority="Alta", due_date="2026-12-12",
                       category="Estudio")
        self.window._save_task()
        updated = self.manager.find_task(1)
        self.assertIsNot(updated, original)
        self.assertEqual(self.window._table.rows["1"], (1, "Informe final", "Alta", "2026-12-12", "Estudio"))
        self.assertIn("#1", self.window._next_text.get())
        self.assertIn("actualizada", self.window._status_text.get())
        self.window._new_task()
        self.assertEqual(self.window._table.selection(), ())
        self.assertEqual(self.window._save_text.get(), "Registrar tarea")
        self.window._id_entry.state.assert_called_with(["!readonly"])

    def test_completing_selected_and_priority_refreshes_both_views(self):
        self.add(1, "Alta")
        self.add(2, "Baja")
        self.window._table.selection_set("2")
        self.window._selection_changed(None)
        self.window._complete_selected()
        self.assertEqual(self.window._table.get_children(), ("1",))
        self.assertIsNone(self.manager.find_task(2))
        self.assertEqual(self.window._count_text.get(), "1")
        self.assertIn("#2 completada", self.window._status_text.get())

        self.window._complete_next()
        self.assertEqual(self.window._table.get_children(), ())
        self.assertEqual(self.window._count_text.get(), "0")
        self.assertEqual(self.window._next_text.get(), "Sin tareas pendientes")
        self.assertIn("#1 completada", self.window._status_text.get())

    def test_completing_priority_preserves_other_form_edits(self):
        self.add(1, "Alta")
        self.add(2, "Baja")
        self.window._table.selection_set("2")
        self.window._selection_changed(None)
        self.fill_form(description="Cambios sin guardar")
        self.window._complete_next()
        self.window._selection_changed(None)
        self.assertEqual(self.window._table.selection(), ("2",))
        self.assertEqual(self.window._fields["description"].get(), "Cambios sin guardar")
        self.assertEqual(self.manager.find_task(2).description, "Tarea 2")

    def test_invalid_registration_shows_dialog_and_preserves_data(self):
        self.add(102)
        original = self.manager.find_task(102)
        valid = dict(id="103", description="Informe", due_date="2026-12-15", priority="Media")
        cases = (
            ("id", "-1", "ID entero positivo"),
            ("id", "0", "ID entero positivo"),
            ("id", "texto", "ID entero positivo"),
            ("id", "", "ID entero positivo"),
            ("description", " ", "descripción no puede estar vacía"),
            ("priority", "", "prioridad debe ser Alta, Media o Baja"),
            ("due_date", "2026-02-30", "fecha válida"),
            ("due_date", "20261215", "AAAA-MM-DD"),
            ("due_date", "", "fecha válida"),
        )
        with patch.object(self.manager, "add_task", wraps=self.manager.add_task) as add:
            for field, value, expected in cases:
                with self.subTest(field=field, value=value):
                    self.show_error.reset_mock()
                    self.fill_form(**{**valid, field: value})
                    self.window._save_task()
                    self.assert_form_error("No se pudo registrar la tarea", expected)
                    self.assertEqual(self.window._fields[field].get(), value)
                    self.assertEqual(self.window._count_text.get(), "1")
                    self.assertEqual(self.window._table.get_children(), ("102",))
                    self.assertEqual(len(self.manager), 1)
                    self.assertIs(self.manager.find_task(102), original)
                    self.assertEqual(original, Task(102, "Tarea 102", "Media", "2026-12-18"))
            add.assert_not_called()

    def test_invalid_update_shows_dialog_and_preserves_data(self):
        self.add(1)
        original = self.manager.find_task(1)
        row = self.window._table.rows["1"]
        self.window._table.selection_set("1")
        self.window._selection_changed(None)
        for field, value, expected in (
            ("description", "", "descripción no puede estar vacía"),
            ("priority", "", "prioridad debe ser Alta, Media o Baja"),
            ("due_date", "2026-02-30", "fecha válida"),
            ("due_date", "30/02/2026", "AAAA-MM-DD"),
            ("due_date", "", "fecha válida"),
        ):
            with self.subTest(field=field, value=value):
                self.show_error.reset_mock()
                self.fill_form(description="Informe", priority="Alta", due_date="2026-12-15")
                self.fill_form(**{field: value})
                self.window._save_task()
                self.assert_form_error("No se pudo actualizar la tarea", expected)
                self.assertEqual(self.window._fields[field].get(), value)
                self.assertEqual(self.window._table.selection(), ("1",))
                self.assertEqual(self.window._table.rows["1"], row)
                self.assertEqual(self.window._count_text.get(), "1")
                self.assertEqual(len(self.manager), 1)
                self.assertIs(self.manager.find_task(1), original)
                self.assertEqual(original, Task(1, "Tarea 1", "Media", "2026-12-18"))

    def test_manager_type_and_runtime_errors_use_form_dialog(self):
        self.add(1)
        original = self.manager.find_task(1)
        self.fill_form(id="2", description="Informe", due_date="2026-12-15")
        with patch.object(self.manager, "add_task", side_effect=TypeError("Dato incorrecto.")):
            self.window._save_task()
        self.assert_form_error("No se pudo registrar la tarea", "Dato incorrecto.")

        self.show_error.reset_mock()
        self.window._table.selection_set("1")
        self.window._selection_changed(None)
        with patch.object(self.manager, "update_task", side_effect=RuntimeError("No se pudo guardar.")):
            self.window._save_task()
        self.assert_form_error("No se pudo actualizar la tarea", "No se pudo guardar.")
        self.assertEqual(len(self.manager), 1)
        self.assertIs(self.manager.find_task(1), original)
        self.assertEqual(self.window._table.get_children(), ("1",))

    def test_duplicate_registration_shows_dialog_and_preserves_original(self):
        self.add(102, "Media")
        original = self.manager.find_task(102)
        row = self.window._table.rows["102"]
        self.fill_form(id="102", description="Otra tarea", priority="Alta",
                       due_date="2026-12-15", category="Trabajo")

        self.assertEqual(self.window._save_text.get(), "Registrar tarea")
        self.assertEqual(self.window._table.selection(), ())
        with patch.object(self.manager, "add_task", wraps=self.manager.add_task) as add, patch.object(
            self.manager, "update_task", wraps=self.manager.update_task,
        ) as update:
            self.window._save_task()

        add.assert_called_once_with(Task(102, "Otra tarea", "Alta", "2026-12-15", "Trabajo"))
        update.assert_not_called()
        message = "Ya existe una tarea con el ID 102."
        self.assert_form_error("No se pudo registrar la tarea", message)
        self.assertEqual(len(self.manager), 1)
        self.assertIs(self.manager.find_task(102), original)
        self.assertEqual(original, Task(102, "Tarea 102", "Media", "2026-12-18"))
        self.assertEqual(self.window._table.get_children(), ("102",))
        self.assertEqual(self.window._table.rows["102"], row)
        self.assertEqual(self.window._fields["id"].get(), "102")

    def test_absent_tasks_and_empty_actions_have_feedback(self):
        self.window._complete_selected()
        self.assert_error("Selecciona una tarea")
        self.window._complete_next()
        self.assert_error("No hay tareas pendientes")
        self.window._search_id.set("texto")
        self.window._find_task()
        self.assert_error("ID entero positivo")
        self.window._search_id.set("42")
        self.window._find_task()
        self.assert_error("No existe una tarea con el ID 42")

        self.add(1)
        self.window._table.selection_set("1")
        self.window._selection_changed(None)
        self.manager.complete_task(1)
        self.window._save_task()
        self.assert_form_error("No se pudo actualizar la tarea", "ya no está disponible")
        self.assertEqual(self.window._table.get_children(), ())
        self.assertEqual(self.window._save_text.get(), "Registrar tarea")
