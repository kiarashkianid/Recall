"""Application ports.

The use-case layer depends on these protocols instead of concrete
PostgreSQL, ChromaDB, CrewAI, ReportLab, or Tkinter implementations.
"""

from collections.abc import Callable
from typing import Protocol

from .domain import JournalEntry, NewJournalEntry


class JournalRepository(Protocol):
    def setup_schema(self) -> None:
        ...

    def add_entry(self, entry: NewJournalEntry) -> int:
        ...

    def list_entries(self) -> list[JournalEntry]:
        ...

    def list_entries_with_ids(self) -> list[JournalEntry]:
        ...

    def list_recent_entries(self, limit: int) -> list[JournalEntry]:
        ...


class VectorIndex(Protocol):
    def upsert_entry(self, entry: JournalEntry) -> None:
        ...

    def sync_entries(self, entries: list[JournalEntry]) -> int:
        ...

    def search(self, query: str) -> list[dict]:
        ...

    def format_hits(self, hits: list[dict]) -> str:
        ...

    def size(self) -> int:
        ...


class ReflectionEngine(Protocol):
    def generate_summary(
        self,
        recent_entries: list[JournalEntry],
        search_available: bool,
        search_journal: Callable[[str], str],
    ) -> str:
        ...

    def answer_question(
        self,
        question: str,
        search_journal: Callable[[str], str],
    ) -> str:
        ...


class PdfExporter(Protocol):
    def export_summary(self, summary_text: str, output_path: str) -> None:
        ...
