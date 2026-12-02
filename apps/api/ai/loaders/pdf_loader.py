from pypdf import PdfReader


def load_pdf_text(file_path: str) -> tuple[str, int]:
    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        # extract_text() can return None for image-only pages
        text += (page.extract_text() or "") + "\n"

    return text, len(reader.pages)
