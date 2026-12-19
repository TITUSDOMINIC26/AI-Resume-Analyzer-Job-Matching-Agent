
import io
import re
import fitz

from docx import Document


def clean_text(text: str) -> str:
    """Normalize extracted resume text."""

    text = re.sub(r"\r\n|\r", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF resume."""

    if not file_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        with fitz.open(
            stream=file_bytes,
            filetype="pdf"
        ) as doc:

            pages = [
                page.get_text("text")
                for page in doc
            ]

            return clean_text("\n".join(pages))

    except Exception as exc:
        raise ValueError(
            "Unable to read PDF. Please upload a valid PDF."
        ) from exc


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract paragraphs and table content from DOCX."""

    if not file_bytes:
        raise ValueError("Uploaded DOCX is empty.")

    try:
        doc = Document(io.BytesIO(file_bytes))

        extracted_content = []

        # Extract paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                extracted_content.append(paragraph.text)

        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_content = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if row_content:
                    extracted_content.append(
                        " | ".join(row_content)
                    )

        return clean_text("\n".join(extracted_content))

    except Exception as exc:
        raise ValueError(
            "Unable to read DOCX. Please upload a valid DOCX."
        ) from exc


def extract_resume_text(
    filename: str,
    file_bytes: bytes
) -> str:
    """Extract text from supported resume formats."""

    if not filename:
        raise ValueError("Filename is required.")

    if not file_bytes:
        raise ValueError("Uploaded resume is empty.")

    lower_name = filename.lower()

    if lower_name.endswith(".pdf"):
        text = extract_text_from_pdf(file_bytes)

    elif lower_name.endswith(".docx"):
        text = extract_text_from_docx(file_bytes)

    else:
        raise ValueError(
            "Unsupported file type. "
            "Please upload a PDF or DOCX resume."
        )

    if not text.strip():
        raise ValueError(
            "No readable text found. "
            "The resume may be scanned or image-based."
        )

    return text
