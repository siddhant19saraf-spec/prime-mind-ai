"""Tests for utility tools."""

import pytest
from app.tools.document_tools import parse_document, extract_tables_from_text, generate_summary
from app.tools.export_tools import export_to_markdown, export_to_csv


class TestDocumentTools:
    def test_parse_csv(self):
        csv_content = "name,age\nAlice,30\nBob,25"
        result = parse_document(csv_content, "csv")
        assert result["structure"]["headers"] == ["name", "age"]
        assert len(result["structure"]["rows"]) == 2

    def test_parse_json(self):
        json_content = '{"key": "value"}'
        result = parse_document(json_content, "json")
        assert result["structure"]["key"] == "value"

    def test_extract_tables(self):
        text = "| A | B |\n| 1 | 2 |"
        tables = extract_tables_from_text(text)
        assert len(tables) == 1
        assert tables[0]["headers"] == ["A", "B"]

    def test_generate_summary(self):
        text = "This is a long text. " * 50
        summary = generate_summary(text, max_length=100)
        assert len(summary) <= 150  # Allow some buffer


class TestExportTools:
    def test_export_markdown(self):
        data = {"title": "Test", "metrics": {"score": 95}}
        result = export_to_markdown(data)
        assert "# Test" in result
        assert "Score" in result

    def test_export_csv(self):
        data = [{"name": "Alice", "age": 30}]
        result = export_to_csv(data)
        assert "Alice" in result
        assert "name" in result
