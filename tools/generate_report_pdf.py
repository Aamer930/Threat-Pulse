from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re
import textwrap


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "docs" / "report" / "final-report.md"
OUTPUT_PATH = PROJECT_ROOT / "docs" / "report" / "final-report.pdf"

PAGE_WIDTH = 612
PAGE_HEIGHT = 792
LEFT_MARGIN = 54
RIGHT_MARGIN = 54
TOP_MARGIN = 64
BOTTOM_MARGIN = 64
FONT_SIZE = 11
TITLE_SIZE = 22
HEADING_SIZE = 15
SUBHEADING_SIZE = 12
LINE_GAP = 5

COVER_TITLE = "Network-Based Mini SOC Lab"
COVER_SUBTITLE = "Final Project Report"
COVER_AUTHORS = [
    "Ahmed Aamer",
    "Jana Yasser",
    "Menna Mohamed",
]
COVER_INSTITUTION = "Arab Academy for Science, Technology and Maritime Transport"
COVER_COLLEGE = "College of Computer Science"
COVER_MAJOR = "Cyber Security"
COVER_SUBJECT = "Professional Tr. In Cybersecurity II"


_UNICODE_MAP = {
    "\u2014": "--",   # em-dash
    "\u2013": "-",    # en-dash
    "\u2018": "'",    # left single quote
    "\u2019": "'",    # right single quote
    "\u201c": '"',    # left double quote
    "\u201d": '"',    # right double quote
    "\u2022": "-",    # bullet
    "\u2192": "->",   # right arrow
    "\u2190": "<-",   # left arrow
    "\u2713": "[OK]", # check mark
    "\u2714": "[OK]", # heavy check mark
    "\u2717": "[X]",  # ballot X
    "\u2718": "[X]",  # heavy ballot X
    "\u00e9": "e",    # é
    "\u00e8": "e",    # è
    "\u00ea": "e",    # ê
    "\u00e0": "a",    # à
    "\u00e2": "a",    # â
    "\u00fc": "u",    # ü
    "\u00f6": "o",    # ö
    "\u00e4": "a",    # ä
    "\u2026": "...",  # ellipsis
    "\u00b0": " deg", # degree
    "\u00b1": "+/-",  # plus-minus
    "\u00d7": "x",    # multiplication
    "\u00f7": "/",    # division
    # emoji replacements
    "\U00002705": "[OK]",  # white heavy check
    "\U0000274c": "[X]",   # cross mark
    "\U000026a0": "[!]",   # warning sign
}

def _sanitize(text: str) -> str:
    """Replace non-latin-1 characters with safe ASCII equivalents."""
    for char, replacement in _UNICODE_MAP.items():
        text = text.replace(char, replacement)
    # For any remaining non-latin-1 characters, replace with '?'
    result = []
    for ch in text:
        try:
            ch.encode("latin-1")
            result.append(ch)
        except (UnicodeEncodeError, UnicodeDecodeError):
            result.append("?")
    return "".join(result)


def escape_pdf_text(value: str) -> str:
    value = _sanitize(value)
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def wrap_text(text: str, width: int) -> list[str]:
    if not text.strip():
        return [""]
    return textwrap.wrap(
        text,
        width=width,
        break_long_words=False,
        break_on_hyphens=False,
    ) or [""]


def markdown_to_blocks(markdown: str) -> list[tuple[str, str]]:
    blocks: list[tuple[str, str]] = []
    in_code_block = False

    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()

        if line.startswith("```"):
            in_code_block = not in_code_block
            continue

        if in_code_block:
            blocks.append(("code", line))
            continue

        if not line.strip():
            blocks.append(("blank", ""))
            continue

        if line.startswith("# "):
            blocks.append(("title", line[2:].strip()))
            continue

        if line.startswith("## "):
            blocks.append(("heading", line[3:].strip()))
            continue

        if line.startswith("### "):
            blocks.append(("subheading", line[4:].strip()))
            continue

        if line.startswith("|") and line.endswith("|"):
            continue

        if re.match(r"^\|?[-: ]+\|[-|: ]+$", line):
            continue

        bullet_match = re.match(r"^\s*[-*]\s+(.*)$", line)
        numbered_match = re.match(r"^\s*\d+\.\s+(.*)$", line)

        if bullet_match:
            blocks.append(("bullet", bullet_match.group(1).strip()))
            continue

        if numbered_match:
            blocks.append(("numbered", numbered_match.group(1).strip()))
            continue

        cleaned = re.sub(r"`([^`]+)`", r"\1", line)
        cleaned = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", cleaned)
        blocks.append(("paragraph", cleaned))

    return blocks


class PdfBuilder:
    def __init__(self) -> None:
        self.pages: list[list[str]] = []
        self.current_ops: list[str] = []
        self.y = PAGE_HEIGHT - TOP_MARGIN
        self.page_number = 0
        self._new_page()

    def _new_page(self) -> None:
        if self.current_ops:
            self.pages.append(self.current_ops)
        self.current_ops = []
        self.page_number += 1
        self.y = PAGE_HEIGHT - TOP_MARGIN

    def _ensure_space(self, height: float) -> None:
        if self.y - height < BOTTOM_MARGIN:
            self._new_page()

    def _text_line(self, text: str, x: float, size: int = FONT_SIZE) -> None:
        text = escape_pdf_text(text)
        y = self.y
        self.current_ops.append(
            f"BT /F1 {size} Tf 1 0 0 1 {x:.2f} {y:.2f} Tm ({text}) Tj ET"
        )

    def add_spacer(self, amount: float) -> None:
        self._ensure_space(amount)
        self.y -= amount

    def add_title(self, text: str) -> None:
        self._ensure_space(36)
        self._text_line(text, LEFT_MARGIN, TITLE_SIZE)
        self.y -= TITLE_SIZE + 10

    def add_heading(self, text: str) -> None:
        self._ensure_space(24)
        self._text_line(text, LEFT_MARGIN, HEADING_SIZE)
        self.y -= HEADING_SIZE + 6

    def add_subheading(self, text: str) -> None:
        self._ensure_space(18)
        self._text_line(text, LEFT_MARGIN, SUBHEADING_SIZE)
        self.y -= SUBHEADING_SIZE + 4

    def add_paragraph(self, text: str, prefix: str = "", indent: float = 0) -> None:
        width = 84 if indent == 0 else 78
        wrapped = wrap_text(f"{prefix}{text}".strip(), width)
        for index, line in enumerate(wrapped):
            self._ensure_space(FONT_SIZE + LINE_GAP)
            x = LEFT_MARGIN + indent
            if index > 0 and prefix:
                line = " " * len(prefix) + line.strip()
            self._text_line(line, x, FONT_SIZE)
            self.y -= FONT_SIZE + LINE_GAP
        self.y -= 2

    def add_footer(self) -> None:
        footer = f"Page {self.page_number}"
        self.current_ops.append(
            f"BT /F1 9 Tf 1 0 0 1 {LEFT_MARGIN:.2f} 32 Tm ({escape_pdf_text(footer)}) Tj ET"
        )

    def draw_line(self, x1: float, y1: float, x2: float, y2: float, width: float = 1) -> None:
        self.current_ops.append(f"{width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def draw_rect(self, x: float, y: float, width: float, height: float, fill_gray: float | None = None) -> None:
        if fill_gray is None:
            self.current_ops.append(f"{x:.2f} {y:.2f} {width:.2f} {height:.2f} re S")
        else:
            self.current_ops.append(
                f"q {fill_gray:.2f} g {x:.2f} {y:.2f} {width:.2f} {height:.2f} re f Q"
            )

    def add_cover_page(self) -> None:
        self.draw_rect(0, PAGE_HEIGHT - 125, PAGE_WIDTH, 125, fill_gray=0.90)
        self.draw_line(LEFT_MARGIN, PAGE_HEIGHT - 138, PAGE_WIDTH - RIGHT_MARGIN, PAGE_HEIGHT - 138, 2)

        self.y = PAGE_HEIGHT - 195
        self._text_line(COVER_TITLE, LEFT_MARGIN, 26)
        self.y -= 38
        self._text_line(COVER_SUBTITLE, LEFT_MARGIN, 15)
        self.y -= 46

        self._text_line("Prepared By", LEFT_MARGIN, 12)
        self.y -= 20
        for author in COVER_AUTHORS:
            self._text_line(author, LEFT_MARGIN + 20, 12)
            self.y -= 18

        self.y -= 14
        self._text_line(COVER_INSTITUTION, LEFT_MARGIN, 12)
        self.y -= 18
        self._text_line(COVER_COLLEGE, LEFT_MARGIN, 12)
        self.y -= 18
        self._text_line(f"Major: {COVER_MAJOR}", LEFT_MARGIN, 12)
        self.y -= 18
        self._text_line(f"Subject: {COVER_SUBJECT}", LEFT_MARGIN, 12)
        self.y -= 32
        self.add_footer()
        self._new_page()

    def finalize(self) -> bytes:
        self.add_footer()
        self.pages.append(self.current_ops)

        objects: list[bytes] = []

        def add_object(data: str | bytes) -> int:
            payload = data.encode("latin-1") if isinstance(data, str) else data
            objects.append(payload)
            return len(objects)

        font_obj = add_object("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

        content_ids: list[int] = []
        page_ids: list[int] = []

        for page_index, ops in enumerate(self.pages, start=1):
            if page_index != 1:
                footer = (
                    f"BT /F1 9 Tf 1 0 0 1 {LEFT_MARGIN:.2f} 32 Tm "
                    f"(Page {page_index}) Tj ET"
                )
                ops.append(footer)

            content_stream = "\n".join(ops).encode("latin-1")
            content_obj = add_object(
                b"<< /Length " + str(len(content_stream)).encode("ascii") + b" >>\nstream\n" + content_stream + b"\nendstream"
            )
            content_ids.append(content_obj)

        pages_placeholder = add_object("")

        for content_obj in content_ids:
            page_obj = add_object(
                f"<< /Type /Page /Parent {pages_placeholder} 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
                f"/Resources << /Font << /F1 {font_obj} 0 R >> >> /Contents {content_obj} 0 R >>"
            )
            page_ids.append(page_obj)

        kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
        objects[pages_placeholder - 1] = (
            f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("latin-1")
        )

        catalog_obj = add_object(f"<< /Type /Catalog /Pages {pages_placeholder} 0 R >>")

        pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]

        for index, obj in enumerate(objects, start=1):
            offsets.append(len(pdf))
            pdf.extend(f"{index} 0 obj\n".encode("ascii"))
            pdf.extend(obj)
            pdf.extend(b"\nendobj\n")

        xref_start = len(pdf)
        pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        pdf.extend(b"0000000000 65535 f \n")
        for offset in offsets[1:]:
            pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

        pdf.extend(
            (
                f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_obj} 0 R >>\n"
                f"startxref\n{xref_start}\n%%EOF\n"
            ).encode("ascii")
        )
        return bytes(pdf)


def build_pdf() -> None:
    markdown = INPUT_PATH.read_text(encoding="utf-8")
    blocks = markdown_to_blocks(markdown)

    pdf = PdfBuilder()
    pdf.add_cover_page()
    subtitle = "Threat Pulse - Network-Based Mini SOC Lab"
    pdf.add_title("Final Report")
    pdf.add_paragraph(subtitle)
    pdf.add_paragraph("Prepared from the validated project documentation and confirmed lab findings.")
    pdf.add_spacer(8)

    for kind, text in blocks:
        if kind == "blank":
            pdf.add_spacer(6)
        elif kind == "title":
            continue
        elif kind == "heading":
            pdf.add_heading(text)
        elif kind == "subheading":
            pdf.add_subheading(text)
        elif kind == "paragraph":
            pdf.add_paragraph(text)
        elif kind == "bullet":
            pdf.add_paragraph(text, prefix="- ", indent=12)
        elif kind == "numbered":
            pdf.add_paragraph(text, prefix="1. ", indent=12)
        elif kind == "code":
            pdf.add_paragraph(text, indent=18)

    OUTPUT_PATH.write_bytes(pdf.finalize())
    print(f"Created PDF: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_pdf()
