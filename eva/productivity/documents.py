"""Document creation — Word, Excel, PowerPoint, HTML generation."""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def create_word_document(
    filename: str,
    title: str = "",
    content: str = "",
    output_dir: str = "~/Documents",
) -> str:
    """Create a Word document (.docx)."""
    try:
        from docx import Document
        from docx.shared import Pt

        doc = Document()

        if title:
            doc.add_heading(title, level=0)

        if content:
            for paragraph in content.split("\n\n"):
                p = doc.add_paragraph()
                p.style.font.size = Pt(11)
                p.text = paragraph.strip()

        output_path = Path(output_dir).expanduser() / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not filename.endswith(".docx"):
            output_path = output_path.with_suffix(".docx")

        doc.save(str(output_path))
        logger.info("Created Word document: %s", output_path)
        return f"Created: {output_path}"
    except ImportError:
        return "python-docx is not installed. Run: pip install python-docx"
    except Exception as e:
        return f"Failed to create document: {e}"


def create_spreadsheet(
    filename: str,
    headers: list[str] | None = None,
    data: list[list] | None = None,
    output_dir: str = "~/Documents",
) -> str:
    """Create an Excel spreadsheet (.xlsx)."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font

        wb = Workbook()
        ws = wb.active

        if headers:
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)

        if data:
            start_row = 2 if headers else 1
            for row_idx, row_data in enumerate(data, start_row):
                for col_idx, value in enumerate(row_data, 1):
                    ws.cell(row=row_idx, column=col_idx, value=value)

        output_path = Path(output_dir).expanduser() / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not filename.endswith(".xlsx"):
            output_path = output_path.with_suffix(".xlsx")

        wb.save(str(output_path))
        logger.info("Created spreadsheet: %s", output_path)
        return f"Created: {output_path}"
    except ImportError:
        return "openpyxl is not installed. Run: pip install openpyxl"
    except Exception as e:
        return f"Failed to create spreadsheet: {e}"


def create_presentation(
    filename: str,
    title: str = "",
    slides: list[dict[str, str]] | None = None,
    output_dir: str = "~/Documents",
) -> str:
    """Create a PowerPoint presentation (.pptx)."""
    try:
        from pptx import Presentation
        from pptx.util import Inches, Pt  # noqa: F401

        prs = Presentation()

        # Title slide
        if title:
            slide_layout = prs.slide_layouts[0]
            slide = prs.slides.add_slide(slide_layout)
            slide.shapes.title.text = title
            if slide.placeholders[1]:
                slide.placeholders[1].text = "Created by EVA"

        # Content slides
        if slides:
            for slide_data in slides:
                slide_layout = prs.slide_layouts[1]
                slide = prs.slides.add_slide(slide_layout)
                slide.shapes.title.text = slide_data.get("title", "")
                body = slide.placeholders[1]
                body.text = slide_data.get("content", "")

        output_path = Path(output_dir).expanduser() / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not filename.endswith(".pptx"):
            output_path = output_path.with_suffix(".pptx")

        prs.save(str(output_path))
        logger.info("Created presentation: %s", output_path)
        return f"Created: {output_path}"
    except ImportError:
        return "python-pptx is not installed. Run: pip install python-pptx"
    except Exception as e:
        return f"Failed to create presentation: {e}"


def create_html_page(
    filename: str,
    title: str = "Page",
    body: str = "",
    output_dir: str = "~/Documents",
) -> str:
    """Create an HTML page."""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 20px;
            line-height: 1.6;
            color: #333;
        }}
        h1 {{ color: #2c3e50; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    {body}
</body>
</html>"""

    output_path = Path(output_dir).expanduser() / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not filename.endswith((".html", ".htm")):
        output_path = output_path.with_suffix(".html")

    try:
        with open(output_path, "w") as f:
            f.write(html)
        logger.info("Created HTML page: %s", output_path)
        return f"Created: {output_path}"
    except Exception as e:
        return f"Failed to create HTML page: {e}"


def create_text_file(
    filename: str,
    content: str = "",
    output_dir: str = "~/Documents",
) -> str:
    """Create a plain text file."""
    output_path = Path(output_dir).expanduser() / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(output_path, "w") as f:
            f.write(content)
        return f"Created: {output_path}"
    except Exception as e:
        return f"Failed to create file: {e}"
