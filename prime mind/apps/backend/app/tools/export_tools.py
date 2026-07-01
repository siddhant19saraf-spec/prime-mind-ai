import json
import csv
import io
import tempfile
from typing import Any


def export_to_markdown(data: dict, title: str = "Report") -> str:
    """Export data to markdown format.

    Args:
        data: Dictionary of data to export
        title: Report title

    Returns:
        Markdown formatted string
    """
    lines = [f"# {title}", "", "---", ""]

    for key, value in data.items():
        if isinstance(value, dict):
            lines.append(f"## {key.replace('_', ' ').title()}")
            lines.append("")
            for k, v in value.items():
                lines.append(f"- **{k.replace('_', ' ').title()}:** {v}")
            lines.append("")
        elif isinstance(value, list):
            lines.append(f"## {key.replace('_', ' ').title()}")
            lines.append("")
            for i, item in enumerate(value, 1):
                if isinstance(item, dict):
                    lines.append(f"### Item {i}")
                    for k, v in item.items():
                        lines.append(f"- **{k.replace('_', ' ').title()}:** {v}")
                    lines.append("")
                else:
                    lines.append(f"- {item}")
            lines.append("")
        else:
            lines.append(f"- **{key.replace('_', ' ').title()}:** {value}")

    return "\n".join(lines)


def export_to_csv(data: list[dict]) -> str:
    """Export list of dictionaries to CSV format.

    Args:
        data: List of dictionaries with consistent keys

    Returns:
        CSV formatted string
    """
    if not data:
        return ""

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()


def export_to_json(data: Any, pretty: bool = True) -> str:
    """Export data to JSON format.

    Args:
        data: Data to serialize
        pretty: Whether to pretty-print

    Returns:
        JSON string
    """
    if pretty:
        return json.dumps(data, indent=2, default=str)
    return json.dumps(data, default=str)


def generate_pdf(content: str, filename: str = "report.pdf") -> dict:
    """Generate a PDF file from text content.

    Args:
        content: Text content for the PDF
        filename: Output filename

    Returns:
        dict with 'path' and 'filename' keys
    """
    from fpdf import FPDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)

    for line in content.split("\n"):
        safe_line = line.encode("latin-1", "replace").decode("latin-1")
        pdf.cell(200, 8, text=safe_line, new_x="LMARGIN", new_y="NEXT")

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(tmp.name)
    return {"path": tmp.name, "filename": filename}
