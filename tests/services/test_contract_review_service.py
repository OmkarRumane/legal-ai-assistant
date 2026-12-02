import uuid
from unittest.mock import MagicMock, patch

from apps.api.services import contract_review_service as crs


def test_review_document_maps_pipeline_state(sample_contract):
    doc_id = str(uuid.uuid4())
    pipeline = MagicMock()
    pipeline.invoke.return_value = {
        "clauses": [object()] * 6,
        "risks": [],
        "obligations": [],
        "compliance": [],
        "rejected": [],
        "missing_clauses": [],
        "profile": None,
        "executive_summary": None,
        "errors": ["risk: clauses C1-C2 could not be analysed (TimeoutError)"],
    }

    with (
        patch.object(
            crs,
            "load_document",
            return_value={"metadata": {"filename": "msa.docx"}, "text": sample_contract},
        ),
        patch.object(crs, "save_analysis") as save_analysis,
    ):
        result = crs.ContractReviewService(pipeline).review_document(doc_id)

    saved_id, saved_json = save_analysis.call_args.args
    assert saved_id == doc_id
    assert crs.ContractAnalysis.model_validate_json(saved_json) == result

    pipeline.invoke.assert_called_once_with({"text": sample_contract, "errors": []})
    assert result.document_id == doc_id
    assert result.filename == "msa.docx"
    assert result.clause_count == 6
    assert result.errors == ["risk: clauses C1-C2 could not be analysed (TimeoutError)"]
    assert result.generated_at.tzinfo is not None
