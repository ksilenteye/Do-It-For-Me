"""Document generation — PDF, DOCX, Markdown."""

import json
from pathlib import Path
from typing import Any

from app.tools.base import BaseTool, ToolResult

OUTPUT_DIR = Path("data/documents")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class DocumentTool(BaseTool):
    name = "document"
    description = "Generate summaries, reports, and project documents"

    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        return True, None

    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        doc_type = params.get("type", "summary")
        fmt = params.get("format", "markdown").lower()
        title = params.get("title", f"{doc_type.replace('_', ' ').title()}")
        content = params.get(
            "content",
            self._default_content(doc_type, params),
        )

        filename_base = f"{user_id}_{doc_type}_{hash(title) % 100000}"
        file_path: str | None = None

        if fmt == "markdown":
            file_path = str(OUTPUT_DIR / f"{filename_base}.md")
            Path(file_path).write_text(content, encoding="utf-8")
        elif fmt == "docx":
            file_path = await self._write_docx(filename_base, title, content)
        elif fmt == "pdf":
            file_path = await self._write_pdf(filename_base, title, content)

        return ToolResult(
            success=True,
            message=f"Document '{title}' created as {fmt}",
            data={
                "title": title,
                "type": doc_type,
                "format": fmt,
                "file_path": file_path,
                "content_preview": content[:500],
            },
        )

    def _default_content(self, doc_type: str, params: dict[str, Any]) -> str:
        notes = params.get("source_notes", "Meeting discussion points and decisions.")
        if doc_type == "report":
            return f"# Project Report\n\n## Executive Summary\n{notes}\n\n## Action Items\n- Review deliverables\n- Schedule follow-up"
        if doc_type == "meeting_notes":
            return f"# Meeting Notes\n\n{notes}\n\n## Attendees\n- Team\n\n## Next Steps\n- TBD"
        return f"# Project Summary\n\n{notes}\n\n## Key Outcomes\n- Goals aligned\n- Timeline confirmed"

    async def _write_docx(self, base: str, title: str, content: str) -> str:
        from docx import Document

        doc = Document()
        doc.add_heading(title, 0)
        for line in content.split("\n"):
            if line.startswith("# "):
                doc.add_heading(line[2:], level=1)
            elif line.startswith("## "):
                doc.add_heading(line[3:], level=2)
            else:
                doc.add_paragraph(line)
        path = str(OUTPUT_DIR / f"{base}.docx")
        doc.save(path)
        return path

    async def _write_pdf(self, base: str, title: str, content: str) -> str:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        path = str(OUTPUT_DIR / f"{base}.pdf")
        c = canvas.Canvas(path, pagesize=letter)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(72, 750, title[:60])
        c.setFont("Helvetica", 11)
        y = 720
        for line in content.split("\n")[:40]:
            c.drawString(72, y, line[:90])
            y -= 14
            if y < 72:
                break
        c.save()
        return path
