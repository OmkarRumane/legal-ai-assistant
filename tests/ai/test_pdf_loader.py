from unittest.mock import MagicMock, patch

from apps.api.ai.loaders import pdf_loader


def test_image_only_pages_do_not_crash():
    text_page, image_page = MagicMock(), MagicMock()
    text_page.extract_text.return_value = "Section 1"
    image_page.extract_text.return_value = None

    with patch.object(pdf_loader, "PdfReader") as reader:
        reader.return_value.pages = [text_page, image_page]
        text, pages = pdf_loader.load_pdf_text("any.pdf")

    assert pages == 2
    assert "Section 1" in text
