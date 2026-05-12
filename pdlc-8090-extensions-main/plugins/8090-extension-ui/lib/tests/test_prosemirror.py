#!/usr/bin/env python3
"""Tests for lib/prosemirror.py -- markdown to ProseMirror conversion."""

import pytest

from prosemirror import ConversionResult, markdown_to_prosemirror


class TestEmptyInput:
    def test_empty_string(self):
        result = markdown_to_prosemirror("")
        assert result.doc["type"] == "doc"
        assert len(result.doc["content"]) == 1
        assert result.doc["content"][0]["type"] == "paragraph"

    def test_whitespace_only(self):
        result = markdown_to_prosemirror("   \n  \n  ")
        assert result.doc["type"] == "doc"
        assert len(result.doc["content"]) >= 1


class TestHeadings:
    @pytest.mark.parametrize("level", range(1, 7))
    def test_heading_levels(self, level):
        md = "#" * level + " Test Heading"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "heading"
        assert node["attrs"]["level"] == level
        assert node["content"][0]["text"] == "Test Heading"

    def test_heading_with_inline_code(self):
        result = markdown_to_prosemirror("## Heading with `code`")
        node = result.doc["content"][0]
        assert node["type"] == "heading"
        texts = [n["text"] for n in node["content"]]
        assert "code" in texts

    def test_heading_with_bold(self):
        result = markdown_to_prosemirror("# **Bold** heading")
        node = result.doc["content"][0]
        assert node["type"] == "heading"
        bold_nodes = [n for n in node["content"] if n.get("marks")]
        assert len(bold_nodes) == 1
        assert bold_nodes[0]["marks"][0]["type"] == "bold"


class TestParagraphs:
    def test_single_paragraph(self):
        result = markdown_to_prosemirror("Hello world")
        assert result.doc["content"][0]["type"] == "paragraph"
        assert result.doc["content"][0]["content"][0]["text"] == "Hello world"

    def test_multiple_paragraphs(self):
        md = "First paragraph\n\nSecond paragraph"
        result = markdown_to_prosemirror(md)
        paragraphs = [n for n in result.doc["content"] if n["type"] == "paragraph"]
        assert len(paragraphs) == 2


class TestCodeBlocks:
    def test_plain_code_block(self):
        md = "```\nsome code\nmore code\n```"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "codeBlock"
        assert "some code\nmore code" == node["content"][0]["text"]
        assert "attrs" not in node

    def test_code_block_with_language(self):
        md = "```python\ndef hello():\n    pass\n```"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "codeBlock"
        assert node["attrs"]["language"] == "python"
        assert "def hello():" in node["content"][0]["text"]

    def test_mermaid_code_block(self):
        md = '```mermaid\ngraph LR\n    A["Node A"] --> B["Node B"]\n```'
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "codeBlock"
        assert node["attrs"]["language"] == "mermaid"

    def test_consecutive_code_blocks(self):
        md = "```js\nconst a = 1;\n```\n\n```py\nx = 2\n```"
        result = markdown_to_prosemirror(md)
        code_blocks = [n for n in result.doc["content"] if n["type"] == "codeBlock"]
        assert len(code_blocks) == 2
        assert code_blocks[0]["attrs"]["language"] == "js"
        assert code_blocks[1]["attrs"]["language"] == "py"

    def test_unclosed_code_fence_produces_warning(self):
        md = "Some text\n\n```python\ndef hello():\n    pass"
        result = markdown_to_prosemirror(md)
        assert len(result.warnings) == 1
        assert "Unclosed code fence" in result.warnings[0]
        assert "(python)" in result.warnings[0]
        code_blocks = [n for n in result.doc["content"] if n["type"] == "codeBlock"]
        assert len(code_blocks) == 1

    def test_unclosed_code_fence_does_not_consume_all_content(self):
        md = "# Title\n\n```python\ndef hello():\n    pass"
        result = markdown_to_prosemirror(md)
        assert len(result.warnings) == 1
        assert result.doc["content"][0]["type"] == "heading"

    def test_closed_code_fence_no_warnings(self):
        md = "```python\ndef hello():\n    pass\n```"
        result = markdown_to_prosemirror(md)
        assert result.warnings == []


class TestTables:
    def test_basic_table(self):
        md = "| A | B |\n|---|---|\n| 1 | 2 |"
        result = markdown_to_prosemirror(md)
        table = result.doc["content"][0]
        assert table["type"] == "table"
        assert len(table["content"]) == 2  # header + 1 row
        header_row = table["content"][0]
        assert header_row["content"][0]["type"] == "tableHeader"
        data_row = table["content"][1]
        assert data_row["content"][0]["type"] == "tableCell"

    def test_table_with_inline_formatting(self):
        md = "| Name | Desc |\n|------|------|\n| **bold** | `code` |"
        result = markdown_to_prosemirror(md)
        table = result.doc["content"][0]
        data_row = table["content"][1]
        bold_cell = data_row["content"][0]
        para = bold_cell["content"][0]
        assert para["content"][0]["marks"][0]["type"] == "bold"

    def test_three_column_table(self):
        md = "| A | B | C |\n|---|---|---|\n| 1 | 2 | 3 |\n| 4 | 5 | 6 |"
        result = markdown_to_prosemirror(md)
        table = result.doc["content"][0]
        assert len(table["content"]) == 3  # header + 2 rows
        for row in table["content"]:
            assert len(row["content"]) == 3

    def test_table_followed_by_list(self):
        md = "| A |\n|---|\n| 1 |\n\n- item"
        result = markdown_to_prosemirror(md)
        types = [n["type"] for n in result.doc["content"]]
        assert "table" in types
        assert "bulletList" in types


class TestBulletLists:
    def test_simple_bullet_list(self):
        md = "- item one\n- item two\n- item three"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "bulletList"
        assert len(node["content"]) == 3
        for item in node["content"]:
            assert item["type"] == "listItem"

    def test_bullet_list_with_asterisks(self):
        md = "* item one\n* item two"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "bulletList"
        assert len(node["content"]) == 2

    def test_bullet_list_with_inline_marks(self):
        md = "- **bold** item\n- `code` item"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        first_item_para = node["content"][0]["content"][0]
        bold_nodes = [n for n in first_item_para["content"] if n.get("marks")]
        assert bold_nodes[0]["marks"][0]["type"] == "bold"


class TestOrderedLists:
    def test_simple_ordered_list(self):
        md = "1. first\n2. second\n3. third"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "orderedList"
        assert len(node["content"]) == 3

    def test_ordered_list_non_sequential(self):
        md = "1. first\n1. second\n1. third"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "orderedList"
        assert len(node["content"]) == 3


class TestBlockquotes:
    def test_single_line_blockquote(self):
        md = "> This is a quote"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "blockquote"
        assert node["content"][0]["type"] == "paragraph"

    def test_multiline_blockquote(self):
        md = "> Line one\n> Line two"
        result = markdown_to_prosemirror(md)
        node = result.doc["content"][0]
        assert node["type"] == "blockquote"
        paragraphs = [n for n in node["content"] if n["type"] == "paragraph"]
        assert len(paragraphs) == 2


class TestHorizontalRule:
    def test_horizontal_rule(self):
        md = "---"
        result = markdown_to_prosemirror(md)
        assert result.doc["content"][0]["type"] == "horizontalRule"

    def test_long_horizontal_rule(self):
        md = "----------"
        result = markdown_to_prosemirror(md)
        assert result.doc["content"][0]["type"] == "horizontalRule"

    def test_hr_between_content(self):
        md = "Above\n\n---\n\nBelow"
        result = markdown_to_prosemirror(md)
        types = [n["type"] for n in result.doc["content"]]
        assert types == ["paragraph", "horizontalRule", "paragraph"]


class TestInlineMarks:
    def test_bold(self):
        result = markdown_to_prosemirror("This is **bold** text")
        para = result.doc["content"][0]
        bold_nodes = [n for n in para["content"] if n.get("marks")]
        assert len(bold_nodes) == 1
        assert bold_nodes[0]["text"] == "bold"
        assert bold_nodes[0]["marks"][0]["type"] == "bold"

    def test_italic(self):
        result = markdown_to_prosemirror("This is *italic* text")
        para = result.doc["content"][0]
        italic_nodes = [n for n in para["content"] if n.get("marks")]
        assert len(italic_nodes) == 1
        assert italic_nodes[0]["text"] == "italic"
        assert italic_nodes[0]["marks"][0]["type"] == "italic"

    def test_inline_code(self):
        result = markdown_to_prosemirror("Use `foo()` here")
        para = result.doc["content"][0]
        code_nodes = [n for n in para["content"] if n.get("marks")]
        assert len(code_nodes) == 1
        assert code_nodes[0]["text"] == "foo()"
        assert code_nodes[0]["marks"][0]["type"] == "code"

    def test_link(self):
        result = markdown_to_prosemirror("Visit [Google](https://google.com)")
        para = result.doc["content"][0]
        link_nodes = [
            n
            for n in para["content"]
            if n.get("marks") and n["marks"][0]["type"] == "link"
        ]
        assert len(link_nodes) == 1
        assert link_nodes[0]["text"] == "Google"
        assert link_nodes[0]["marks"][0]["attrs"]["href"] == "https://google.com"

    def test_multiple_marks_in_one_line(self):
        md = "**bold** and *italic* and `code`"
        result = markdown_to_prosemirror(md)
        para = result.doc["content"][0]
        marked_nodes = [n for n in para["content"] if n.get("marks")]
        mark_types = [n["marks"][0]["type"] for n in marked_nodes]
        assert "bold" in mark_types
        assert "italic" in mark_types
        assert "code" in mark_types

    def test_image(self):
        result = markdown_to_prosemirror("![alt text](https://example.com/img.png)")
        para = result.doc["content"][0]
        img_nodes = [n for n in para["content"] if n["type"] == "image"]
        assert len(img_nodes) == 1
        assert img_nodes[0]["attrs"]["src"] == "https://example.com/img.png"
        assert img_nodes[0]["attrs"]["alt"] == "alt text"


class TestDocStructure:
    def test_always_returns_conversion_result(self):
        result = markdown_to_prosemirror("hello")
        assert isinstance(result, ConversionResult)
        assert result.doc["type"] == "doc"
        assert "content" in result.doc

    def test_complex_document(self):
        md = """# Title

Some intro paragraph.

## Section

- bullet one
- bullet two

| Col | Val |
|-----|-----|
| a   | b   |

---

> A quote

```python
x = 1
```

1. first
2. second"""
        result = markdown_to_prosemirror(md)
        types = [n["type"] for n in result.doc["content"]]
        assert "heading" in types
        assert "paragraph" in types
        assert "bulletList" in types
        assert "table" in types
        assert "horizontalRule" in types
        assert "blockquote" in types
        assert "codeBlock" in types
        assert "orderedList" in types
