from datetime import datetime
from apps.api.utils.file_utils import save_uploaded_file
from apps.api.models.document import DocumentMetadata
from apps.api.ai.loaders.pdf_loader import load_pdf_text
from apps.api.ai.loaders.docx_loader import load_docx_text
from apps.api.ai.loaders.excel_loader import load_excel_text
from apps.api.services.embedding_service import EmbeddingService

class DocumentService:

    @staticmethod
    def process_document(file):
        file_path, document_id = save_uploaded_file(file)
        extension = file.filename.split(".")[-1].lower()

        page_count = None

        if extension == "pdf":
            text, page_count = load_pdf_text(file_path)
        elif extension == "docx":
            text = load_docx_text(file_path)
        elif extension in ["xls", "xlsx"]:
            text = load_excel_text(file_path)
        else:
            raise ValueError("Unsupported file format")

        metadata = DocumentMetadata(
            document_id=document_id,
            filename=file.filename,
            file_type=extension,
            uploaded_at=datetime.utcnow(),
            size_kb=round(len(text.encode("utf-8")) / 1024, 2),
            page_count=page_count
        )

        return {
            "metadata": metadata,
            "text": text
        }
    
          
