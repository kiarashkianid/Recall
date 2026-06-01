"""Core domain models for Recall.

This module intentionally has no framework, database, AI, or UI imports.
"""

from dataclasses import dataclass
from datetime import date


JournalDate = str | date


@dataclass(frozen=True)
class NewJournalEntry:
    """A journal entry before persistence assigns an id."""

    title: str
    content: str
    journal_date: JournalDate


@dataclass(frozen=True)
class JournalEntry:
    """A persisted journal entry."""

    id: int | None
    title: str
    content: str
    journal_date: JournalDate

    @property
    def date_text(self) -> str:
        return str(self.journal_date)
