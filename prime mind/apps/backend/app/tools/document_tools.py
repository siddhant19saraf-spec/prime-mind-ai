import json
import csv
import io
from typing import Any


def parse_document(content: str, format: str = "text") -> dict:
    """Parse a document and extract structured content.

    Args:
        content: The raw document content
        format: The format of the document (text, csv, json, markdown)

    Returns:
        dict with 'content', 'structure', and 'metadata' keys
    """
    result = {"content": content, "structure": {}, "metadata": {}}

    if format == "csv":
        reader = csv.DictReader(io.StringIO(content))
        rows = list(reader)
        result["structure"] = {"headers": reader.fieldnames, "rows": rows}
        result["metadata"]["row_count"] = len(rows)

    elif format == "json":
        try:
            data = json.loads(content)
            result["structure"] = data if isinstance(data, dict) else {"data": data}
        except json.JSONDecodeError:
            result["structure"] = {"error": "Invalid JSON"}

    elif format == "markdown":
        lines = content.split("\n")
        headings = [line.strip("# ").strip() for line in lines if line.startswith("#")]
        result["structure"] = {"headings": headings, "line_count": len(lines)}

    return result


def extract_tables_from_text(text: str) -> list[dict]:
    """Extract tabular data from text content.

    Args:
        text: Text content that may contain tables

    Returns:
        list of dicts with 'headers' and 'rows' for each table found
    """
    tables = []
    lines = text.split("\n")
    current_table = None

    for line in lines:
        if "|" in line and line.count("|") > 2:
            cells = [c.strip() for c in line.split("|") if c.strip()]
            if current_table is None:
                current_table = {"headers": cells, "rows": []}
            else:
                current_table["rows"].append(cells)
        else:
            if current_table:
                tables.append(current_table)
                current_table = None

    if current_table:
        tables.append(current_table)

    return tables


def generate_summary(content: str, max_length: int = 500) -> str:
    """Generate a summary of text content.

    Args:
        content: Text to summarize
        max_length: Maximum summary length

    Returns:
        Summary text
    """
    words = content.split()
    if len(words) <= max_length:
        return content

    sentences = content.replace("\n", " ").split(". ")
    summary = ""
    for sentence in sentences:
        if len(summary) + len(sentence) < max_length:
            summary += sentence + ". "
        else:
            break

    return summary.strip()
