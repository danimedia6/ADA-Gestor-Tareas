"""Modelo de una tarea y validaciones de sus datos."""

from dataclasses import dataclass
from datetime import date
from typing import Union


@dataclass
class Task:
    """Representa una tarea con una fecha de vencimiento normalizada a date."""

    id: int
    description: str
    priority: str
    due_date: Union[date, str]
    category: str = "General"

    def __post_init__(self) -> None:
        if isinstance(self.id, bool) or not isinstance(self.id, int):
            raise TypeError("El ID debe ser un entero.")
        if self.id <= 0:
            raise ValueError("El ID debe ser positivo.")

        if not isinstance(self.description, str):
            raise TypeError("La descripción debe ser una cadena.")
        if not self.description.strip():
            raise ValueError("La descripción no puede estar vacía.")

        if not isinstance(self.priority, str):
            raise TypeError("La prioridad debe ser una cadena.")
        if self.priority not in ("Alta", "Media", "Baja"):
            raise ValueError("La prioridad debe ser Alta, Media o Baja.")

        if not isinstance(self.category, str):
            raise TypeError("La categoría debe ser una cadena.")

        if isinstance(self.due_date, str):
            try:
                parsed_date = date.fromisoformat(self.due_date)
            except ValueError as error:
                raise ValueError(
                    "El vencimiento debe ser una fecha válida en formato AAAA-MM-DD."
                ) from error
            if parsed_date.isoformat() != self.due_date:
                raise ValueError("El formato del vencimiento debe ser AAAA-MM-DD.")
            self.due_date = parsed_date
        elif type(self.due_date) is not date:
            raise TypeError(
                "El vencimiento debe ser datetime.date o una cadena AAAA-MM-DD."
            )
