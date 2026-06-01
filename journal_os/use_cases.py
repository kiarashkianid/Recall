"""Application use cases for Recall.

This layer owns workflows and validation. It knows the ports it needs, but
not the concrete tools behind those ports.
"""

from dataclasses import dataclass
from datetime import datetime

from .domain import JournalEntry, NewJournalEntry
from .ports import JournalRepository, PdfExporter, ReflectionEngine, VectorIndex


@dataclass(frozen=True)
class SaveEntryResult:
    entry_id: int
    indexed: bool
    warning: str | None = None


class JournalApplication:
    def __init__(
        self,
        repository: JournalRepository,
        vector_index: VectorIndex,
        reflection_engine: ReflectionEngine,
        pdf_exporter: PdfExporter,
    ) -> None:
        self._repository = repository
        self._vector_index = vector_index
        self._reflection_engine = reflection_engine
        self._pdf_exporter = pdf_exporter

    def initialize_storage(self) -> None:
        self._repository.setup_schema()

    def sync_vector_index(self) -> int:
        entries = self._repository.list_entries_with_ids()
        if not entries:
            return 0
        return self._vector_index.sync_entries(entries)

    def save_entry(self, title: str, content: str, date_text: str) -> SaveEntryResult:
        title = title.strip()
        content = content.strip()
        date_text = date_text.strip()

        if not all([title, content, date_text]):
            raise ValueError("Please fill in the title, date, and entry.")

        try:
            datetime.strptime(date_text, "%Y-%m-%d")
        except ValueError as ex:
            raise ValueError("Date must use YYYY-MM-DD.") from ex

        new_entry = NewJournalEntry(title=title, content=content, journal_date=date_text)
        entry_id = self._repository.add_entry(new_entry)
        saved_entry = JournalEntry(
            id=entry_id,
            title=title,
            content=content,
            journal_date=date_text,
        )

        try:
            self._vector_index.upsert_entry(saved_entry)
        except Exception as ex:
            return SaveEntryResult(entry_id=entry_id, indexed=False, warning=str(ex))

        return SaveEntryResult(entry_id=entry_id, indexed=True)

    def list_entries(self) -> list[JournalEntry]:
        return self._repository.list_entries()

    def vector_index_size(self) -> int:
        return self._vector_index.size()

    def search_journal(self, query: str) -> str:
        hits = self._vector_index.search(query)
        return self._vector_index.format_hits(hits)

    def generate_reflection(self) -> str:
        recent_entries = self._repository.list_recent_entries(limit=12)
        if not recent_entries:
            raise RuntimeError(
                "No journal entries found. Add an entry first, then generate a reflection."
            )

        try:
            search_available = self._vector_index.size() > 0
        except Exception:
            search_available = False

        return self._reflection_engine.generate_summary(
            recent_entries=recent_entries,
            search_available=search_available,
            search_journal=self.search_journal,
        )

    def answer_question(self, question: str) -> str:
        if self._vector_index.size() == 0:
            raise RuntimeError("The vector store is empty. Add some journal entries first.")

        return self._reflection_engine.answer_question(
            question=question,
            search_journal=self.search_journal,
        )

    def export_summary_pdf(self, summary_text: str, output_path: str) -> None:
        self._pdf_exporter.export_summary(summary_text, output_path)
