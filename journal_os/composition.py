"""Wire concrete adapters into the application core."""

from .ai_summary import CrewAIReflectionEngine
from .db import PostgresJournalRepository
from .pdf_export import ReportLabPdfExporter
from .use_cases import JournalApplication
from .vector_store import ChromaVectorIndex


def build_application() -> JournalApplication:
    return JournalApplication(
        repository=PostgresJournalRepository(),
        vector_index=ChromaVectorIndex(),
        reflection_engine=CrewAIReflectionEngine(),
        pdf_exporter=ReportLabPdfExporter(),
    )
