"""Build a redlined Word file (tracked changes + comments) from a document's latest review."""

import io
from functools import lru_cache

from docx import Document
from pydantic import ValidationError

from apps.api.ai.chunking.clause_extractor import extract_clauses
from apps.api.ai.pipeline.contract_steps import profile_to_text
from apps.api.ai.pipeline.redline_drafter import RedlineDrafter
from apps.api.core.llm import get_llm
from apps.api.db.metadata_store import (
    AnalysisNotFoundError,
    find_upload,
    load_analysis,
    load_document,
)
from apps.api.models.analysis import ContractAnalysis
from apps.api.models.redline import RedlineStats
from apps.api.utils.docx_redline import (
    NewSection,
    TextEdit,
    append_sections,
    apply_edits,
    build_document_from_sections,
)

ADDITIONS_TITLE = "Proposed additional clauses"


class RedlineService:
    def __init__(self, drafter: RedlineDrafter):
        self.drafter = drafter

    def build(self, document_id: str) -> tuple[bytes, str, RedlineStats]:
        """Return (docx bytes, download file name, stats).

        Raises DocumentNotFoundError (unknown document) or AnalysisNotFoundError (not reviewed).
        """
        try:
            analysis = ContractAnalysis.model_validate_json(load_analysis(document_id))
        except ValidationError as exc:
            raise AnalysisNotFoundError(
                "The saved review was made by an older version of the app"
            ) from exc
        document = load_document(document_id)
        clauses = extract_clauses(document["text"])

        plan = self.drafter.plan(analysis, clauses, profile_to_text(analysis.profile))

        upload = find_upload(document_id)
        if upload and upload.lower().endswith(".docx"):
            doc = Document(upload)  # redline the user's own file, keeping its formatting
        else:
            doc = build_document_from_sections([(c.heading, c.text) for c in clauses])

        result = apply_edits(
            doc,
            [TextEdit(e.original, e.replacement, e.comment, e.clause_id) for e in plan.edits],
            clauses=[(c.clause_id, c.text) for c in clauses],
        )
        append_sections(
            doc,
            [NewSection(a.heading, a.text, a.reason) for a in plan.additions],
            ADDITIONS_TITLE,
        )

        buffer = io.BytesIO()
        doc.save(buffer)
        stem = (analysis.filename or document_id).rsplit(".", 1)[0]
        stats = RedlineStats(
            edits_applied=len(result.applied),
            clauses_added=len(plan.additions),
            not_placed=len(result.unplaced),
            skipped=plan.skipped
            + [
                f"{edit.clause_id}: change not placed ({reason})"
                for edit, reason in result.unplaced
            ],
            errors=plan.errors,
        )
        return buffer.getvalue(), f"{stem}_redline.docx", stats


@lru_cache(maxsize=1)
def get_redline_service() -> RedlineService:
    return RedlineService(RedlineDrafter(get_llm()))
