# report.py
from fastapi import APIRouter
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from fastapi.responses import FileResponse
from pathlib import Path
from ..core.config import settings
import json
import tempfile

router = APIRouter(prefix="/report", tags=["report"])

@router.post("/generate")
async def generate_report(payload: dict):
    # payload is the analysis report JSON
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    c = canvas.Canvas(tmp.name, pagesize=letter)
    text = c.beginText(40, 750)
    text.setFont("Helvetica", 12)
    text.textLine("Data Quality Report")
    text.textLine("")
    text.textLine(f"Rows processed: {payload.get('rows')}")
    text.textLine(f"Columns: {','.join(payload.get('columns', []))}")
    text.textLine(f"Anomalies found: {len(payload.get('anomalies', []))}")
    text.textLine(f"Languages detected: {json.dumps(payload.get('languages', {}))}")
    text.textLine("")
    text.textLine("Semantic issues (sample):")
    for issue in payload.get("semantic_issues", [])[:10]:
        text.textLine(str(issue))
    c.drawText(text)
    c.save()
    return FileResponse(tmp.name, filename="data_quality_report.pdf", media_type="application/pdf")
