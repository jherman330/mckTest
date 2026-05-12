"""Tests for lib/markdown_sanitizer.py — API markdown sanitization."""

from markdown_sanitizer import (
    _extract_links_from_prosemirror,
    _fix_escaped_heading_numbers,
    _recover_empty_links,
    sanitize_api_markdown,
)


# ---------------------------------------------------------------------------
# Escaped heading numbers
# ---------------------------------------------------------------------------


class TestFixEscapedHeadingNumbers:
    def test_h2_escaped_number(self):
        assert _fix_escaped_heading_numbers(r"## \1. Overview") == "## 1. Overview"

    def test_h1_escaped_number(self):
        assert _fix_escaped_heading_numbers(r"# \3. Title") == "# 3. Title"

    def test_h3_escaped_number(self):
        assert _fix_escaped_heading_numbers(r"### \12. Details") == "### 12. Details"

    def test_h6_escaped_number(self):
        assert _fix_escaped_heading_numbers(r"###### \7. Minor") == "###### 7. Minor"

    def test_multiline_heading_escapes(self):
        md = (
            r"## \1. Overview"
            "\n"
            "Some text\n"
            r"## \2. Design"
            "\n"
            "More text\n"
            r"### \3. Subsection"
        )
        expected = (
            "## 1. Overview\nSome text\n## 2. Design\nMore text\n### 3. Subsection"
        )
        assert _fix_escaped_heading_numbers(md) == expected

    def test_heading_without_escape_unchanged(self):
        md = "## 1. Overview"
        assert _fix_escaped_heading_numbers(md) == md

    def test_non_heading_escaped_number_unchanged(self):
        md = r"\1. This is a paragraph starting with escaped number"
        assert _fix_escaped_heading_numbers(md) == md

    def test_sub_heading_number_not_escaped_unchanged(self):
        md = "### 2.1 Resources and collections"
        assert _fix_escaped_heading_numbers(md) == md

    def test_heading_with_text_after_number(self):
        md = r"## \17. Agent-Backed Operations"
        assert _fix_escaped_heading_numbers(md) == "## 17. Agent-Backed Operations"

    def test_empty_string(self):
        assert _fix_escaped_heading_numbers("") == ""

    def test_no_headings(self):
        md = "Just a paragraph\nwith multiple lines"
        assert _fix_escaped_heading_numbers(md) == md


# ---------------------------------------------------------------------------
# ProseMirror link extraction
# ---------------------------------------------------------------------------


class TestExtractLinksFromProseMirror:
    def test_simple_link(self):
        doc = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "Azure",
                            "marks": [
                                {"type": "link", "attrs": {"href": "https://azure.com"}}
                            ],
                        }
                    ],
                }
            ],
        }
        links = _extract_links_from_prosemirror(doc)
        assert links == [("Azure", "https://azure.com")]

    def test_multiple_links(self):
        doc = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "Azure",
                            "marks": [
                                {"type": "link", "attrs": {"href": "https://azure.com"}}
                            ],
                        },
                        {"type": "text", "text": " and "},
                        {
                            "type": "text",
                            "text": "Swagger",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {"href": "https://swagger.io"},
                                }
                            ],
                        },
                    ],
                }
            ],
        }
        links = _extract_links_from_prosemirror(doc)
        assert links == [
            ("Azure", "https://azure.com"),
            ("Swagger", "https://swagger.io"),
        ]

    def test_nested_content(self):
        doc = {
            "type": "doc",
            "content": [
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "RFC 7396",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://rfc-editor.org/rfc/rfc7396"
                                                    },
                                                }
                                            ],
                                        }
                                    ],
                                }
                            ],
                        }
                    ],
                }
            ],
        }
        links = _extract_links_from_prosemirror(doc)
        assert links == [("RFC 7396", "https://rfc-editor.org/rfc/rfc7396")]

    def test_no_links(self):
        doc = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [{"type": "text", "text": "No links here"}],
                }
            ],
        }
        assert _extract_links_from_prosemirror(doc) == []

    def test_link_with_empty_href(self):
        doc = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "Dead Link",
                            "marks": [{"type": "link", "attrs": {"href": ""}}],
                        }
                    ],
                }
            ],
        }
        links = _extract_links_from_prosemirror(doc)
        assert links == [("Dead Link", "")]

    def test_text_with_non_link_marks_ignored(self):
        doc = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "bold text",
                            "marks": [{"type": "bold"}],
                        }
                    ],
                }
            ],
        }
        assert _extract_links_from_prosemirror(doc) == []

    def test_empty_doc(self):
        doc = {"type": "doc", "content": []}
        assert _extract_links_from_prosemirror(doc) == []


# ---------------------------------------------------------------------------
# Empty link recovery
# ---------------------------------------------------------------------------


class TestRecoverEmptyLinks:
    def test_single_empty_link_recovered(self):
        md = "See [Azure]() for details."
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "See "},
                        {
                            "type": "text",
                            "text": "Azure",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {"href": "https://azure.com/api"},
                                }
                            ],
                        },
                        {"type": "text", "text": " for details."},
                    ],
                }
            ],
        }
        result = _recover_empty_links(md, pm)
        assert result == "See [Azure](https://azure.com/api) for details."

    def test_multiple_empty_links_recovered(self):
        md = "* [Azure]()\n* [Swagger]()\n* [JSON:API]()"
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Azure",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://azure.com"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Swagger",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://swagger.io"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "JSON:API",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://jsonapi.org"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                    ],
                }
            ],
        }
        result = _recover_empty_links(md, pm)
        assert "[Azure](https://azure.com)" in result
        assert "[Swagger](https://swagger.io)" in result
        assert "[JSON:API](https://jsonapi.org)" in result

    def test_populated_links_untouched(self):
        md = "See [Google](https://google.com) for details."
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "Google",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {"href": "https://google.com"},
                                }
                            ],
                        }
                    ],
                }
            ],
        }
        result = _recover_empty_links(md, pm)
        assert result == md

    def test_no_pm_links_leaves_empty_links(self):
        md = "See [Azure]() for details."
        pm = {"type": "doc", "content": []}
        result = _recover_empty_links(md, pm)
        assert result == md

    def test_duplicate_link_text_matched_in_order(self):
        md = "See [docs]() and also [docs]()."
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "See "},
                        {
                            "type": "text",
                            "text": "docs",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {"href": "https://first.com"},
                                },
                            ],
                        },
                        {"type": "text", "text": " and also "},
                        {
                            "type": "text",
                            "text": "docs",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {"href": "https://second.com"},
                                },
                            ],
                        },
                        {"type": "text", "text": "."},
                    ],
                }
            ],
        }
        result = _recover_empty_links(md, pm)
        assert "[docs](https://first.com)" in result
        assert "[docs](https://second.com)" in result

    def test_pm_link_with_empty_href_not_used(self):
        md = "See [broken]()."
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "broken",
                            "marks": [{"type": "link", "attrs": {"href": ""}}],
                        }
                    ],
                }
            ],
        }
        result = _recover_empty_links(md, pm)
        assert result == md

    def test_url_with_parentheses_uses_angle_brackets(self):
        """URLs containing ')' use angle-bracket syntax to avoid ambiguity."""
        md = "See [Foo]()."
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "Foo",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {
                                        "href": "https://en.wikipedia.org/wiki/Foo_(bar)",
                                    },
                                }
                            ],
                        }
                    ],
                }
            ],
        }
        result = _recover_empty_links(md, pm)
        assert "[Foo](<https://en.wikipedia.org/wiki/Foo_(bar)>)" in result

    def test_url_without_parentheses_uses_plain_syntax(self):
        md = "See [Foo]()."
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "Foo",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {
                                        "href": "https://example.com/simple",
                                    },
                                }
                            ],
                        }
                    ],
                }
            ],
        }
        result = _recover_empty_links(md, pm)
        assert "[Foo](https://example.com/simple)" in result
        assert "<" not in result


# ---------------------------------------------------------------------------
# Top-level sanitize_api_markdown
# ---------------------------------------------------------------------------


class TestSanitizeApiMarkdown:
    def test_fixes_headings_without_pm_doc(self):
        md = r"## \1. Overview"
        result = sanitize_api_markdown(md)
        assert result == "## 1. Overview"

    def test_fixes_headings_and_links_with_pm_doc(self):
        md = (
            r"## \1. Overview"
            "\n"
            "* [Azure]()\n"
            "* [Swagger]()"
        )
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [
                        {"type": "text", "text": "1. Overview"},
                    ],
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Azure",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://azure.com"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Swagger",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://swagger.io"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                    ],
                },
            ],
        }
        result = sanitize_api_markdown(md, pm)
        assert "## 1. Overview" in result
        assert "[Azure](https://azure.com)" in result
        assert "[Swagger](https://swagger.io)" in result

    def test_no_pm_doc_only_fixes_headings(self):
        md = r"## \1. Overview" "\n[Azure]()"
        result = sanitize_api_markdown(md)
        assert "## 1. Overview" in result
        assert "[Azure]()" in result  # empty link stays without PM data

    def test_clean_markdown_unchanged(self):
        md = "## 1. Overview\n\nSee [Azure](https://azure.com) for details."
        result = sanitize_api_markdown(md)
        assert result == md

    def test_realistic_document(self):
        """Simulates the real-world scenario from the bug report."""
        md = (
            r"# REST API Standards Document"
            "\n"
            r"## \1. Overview"
            "\n"
            "This document defines standards.\n"
            "**Sources**:\n"
            "* [Azure]()\n"
            "* [Swagger]()\n"
            "* [JSON:API]()\n"
            "* [MDN (Mozilla)]()\n"
            r"## \2. URL Design"
            "\n"
            "### 2.1 Resources and collections\n"
            r"## \3. Naming conventions"
            "\n"
        )
        pm = {
            "type": "doc",
            "content": [
                {
                    "type": "heading",
                    "attrs": {"level": 1},
                    "content": [
                        {"type": "text", "text": "REST API Standards Document"},
                    ],
                },
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [
                        {"type": "text", "text": "1. Overview"},
                    ],
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "This document defines standards."},
                    ],
                },
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": "Sources",
                            "marks": [{"type": "bold"}],
                        },
                        {"type": "text", "text": ":"},
                    ],
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Azure",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://learn.microsoft.com/azure/architecture/best-practices/api-design"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Swagger",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://swagger.io/resources/articles/best-practices-in-api-design/"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "JSON:API",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://jsonapi.org/"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "MDN (Mozilla)",
                                            "marks": [
                                                {
                                                    "type": "link",
                                                    "attrs": {
                                                        "href": "https://developer.mozilla.org/en-US/docs/Web/HTTP"
                                                    },
                                                },
                                            ],
                                        },
                                    ],
                                }
                            ],
                        },
                    ],
                },
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [
                        {"type": "text", "text": "2. URL Design"},
                    ],
                },
                {
                    "type": "heading",
                    "attrs": {"level": 3},
                    "content": [
                        {"type": "text", "text": "2.1 Resources and collections"},
                    ],
                },
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [
                        {"type": "text", "text": "3. Naming conventions"},
                    ],
                },
            ],
        }
        result = sanitize_api_markdown(md, pm)

        assert r"\1." not in result
        assert r"\2." not in result
        assert r"\3." not in result
        assert "## 1. Overview" in result
        assert "## 2. URL Design" in result
        assert "## 3. Naming conventions" in result
        assert "### 2.1 Resources and collections" in result

        assert (
            "[Azure](https://learn.microsoft.com/azure/architecture/best-practices/api-design)"
            in result
        )
        assert (
            "[Swagger](https://swagger.io/resources/articles/best-practices-in-api-design/)"
            in result
        )
        assert "[JSON:API](https://jsonapi.org/)" in result
        assert (
            "[MDN (Mozilla)](https://developer.mozilla.org/en-US/docs/Web/HTTP)"
            in result
        )
