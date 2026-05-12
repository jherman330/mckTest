# ProseMirror Conversion

## Overview

The 8090 Software Factory API requires all written content — requirements,
blueprints, and work order descriptions — to include both a markdown
representation and a structured ProseMirror JSON representation. Without
the ProseMirror representation, write operations are rejected. PDLC agents
author content in markdown, so the system must transparently convert
markdown into the structured format the API expects before any content
can be saved.

This feature converts standard markdown into the ProseMirror document
structure used by the 8090 rich-text editor, preserving semantic fidelity
for all commonly used block and inline elements. It also handles a format
asymmetry in the 8090 API: some endpoints expect the structured
representation as a serialized string while others expect it as a nested
object. By managing this conversion and format variation automatically,
the feature lets agents focus on authoring content rather than on API
serialization concerns.

## Terminology

- **ProseMirror document**: A structured JSON representation of rich-text
  content, organized as a tree of typed nodes (paragraphs, headings, lists,
  etc.) with optional inline marks (bold, italic, etc.).
- **Block-level element**: A content structure that occupies its own
  vertical space in a document — headings, paragraphs, code blocks, tables,
  lists, blockquotes, and horizontal rules.
- **Inline mark**: A text-level annotation applied within a block element —
  bold, italic, inline code, and hyperlinks.
- **Heading ID**: A deterministic, stable identifier assigned to each
  heading, used by the 8090 editor to maintain heading anchors and
  table-of-contents references across edits.
- **Format asymmetry**: The 8090 API's requirement that some artifact types
  receive the ProseMirror representation as a serialized JSON string while
  others receive it as a JSON object.
- **Fidelity warning**: A non-fatal diagnostic raised when the source
  markdown contains elements that cannot be faithfully represented in the
  target structured format.
- **Empty document guard**: Behavior that ensures the converted output
  always contains at least one content node, preventing API rejection of
  empty payloads.

## Requirements

### REQ-PMC-001: Markdown-to-Structured-Format Conversion

**User Story:** As a PDLC agent, I want markdown content automatically
converted into the structured format required by the 8090 API, so that I
can save requirements, blueprints, and work orders without manually
constructing the structured representation.

**Acceptance Criteria:**

- **AC-PMC-001.1:** When a non-empty markdown string is provided, the
  system shall produce a valid structured document containing one or more
  content nodes.
- **AC-PMC-001.2:** When the conversion completes, the system shall return
  both the structured document and a list of any warnings generated during
  conversion.

### REQ-PMC-002: Block-Level Element Support

**User Story:** As a PDLC agent, I want all standard block-level markdown
elements preserved in the structured output, so that document structure
(sections, lists, tables, code) is faithfully represented in the 8090
editor.

**Acceptance Criteria:**

- **AC-PMC-002.1:** When the markdown contains headings (levels 1 through
  6), the system shall produce corresponding heading nodes with the correct
  level.
- **AC-PMC-002.2:** When the markdown contains fenced code blocks, the
  system shall produce code block nodes that preserve the content verbatim
  and retain the specified language identifier.
- **AC-PMC-002.3:** When the markdown contains a table with a header row
  and separator, the system shall produce a table structure with distinct
  header cells for the first row and data cells for subsequent rows.
- **AC-PMC-002.4:** When the markdown contains bullet list items, the
  system shall produce a bullet list with one list item per entry.
- **AC-PMC-002.5:** When the markdown contains numbered list items, the
  system shall produce an ordered list with one list item per entry.
- **AC-PMC-002.6:** When the markdown contains blockquoted lines, the
  system shall produce a blockquote node containing the quoted content.
- **AC-PMC-002.7:** When the markdown contains a horizontal rule marker,
  the system shall produce a horizontal rule node.
- **AC-PMC-002.8:** When the markdown contains lines that do not match any
  specific block pattern, the system shall produce paragraph nodes for
  those lines.

### REQ-PMC-003: Inline Mark Support

**User Story:** As a PDLC agent, I want inline formatting (bold, italic,
code, links, images) preserved in the structured output, so that emphasis
and references render correctly in the 8090 editor.

**Acceptance Criteria:**

- **AC-PMC-003.1:** When text is enclosed in bold markers, the system shall
  produce a text node with a bold mark.
- **AC-PMC-003.2:** When text is enclosed in italic markers, the system
  shall produce a text node with an italic mark.
- **AC-PMC-003.3:** When text is enclosed in inline code markers, the
  system shall produce a text node with a code mark.
- **AC-PMC-003.4:** When text contains a hyperlink, the system shall
  produce a text node with a link mark that includes the target URL.
- **AC-PMC-003.5:** When text contains an image reference, the system shall
  produce an image node that includes the source URL and alt text.
- **AC-PMC-003.6:** When a block element contains a mix of plain text and
  inline marks, the system shall produce a sequence of text nodes that
  preserves the original order and nesting of marks.

### REQ-PMC-004: Deterministic Heading Identifiers

**User Story:** As a PDLC agent, I want each heading to receive a stable,
deterministic identifier, so that the 8090 editor's table-of-contents
anchors and cross-references remain consistent across repeated saves.

**Acceptance Criteria:**

- **AC-PMC-004.1:** When a heading is converted, the system shall assign it
  an identifier derived deterministically from the heading text.
- **AC-PMC-004.2:** When the same heading text is converted multiple times,
  the system shall produce the same identifier each time.
- **AC-PMC-004.3:** When the heading text contains special characters or
  mixed case, the identifier shall be normalized to a URL-safe slug.
- **AC-PMC-004.4 (implementation note):** The identifier format is
  `{slug}-{8-digit-hash}`, where the hash is the first 8 hex digits of
  the heading text's MD5 digest converted to an integer modulo 10^8
  (e.g. `"Business Problem"` produces `business-problem-55065823`).
  See `lib/prosemirror.py :: _heading_id()` for the canonical implementation.

### REQ-PMC-005: Empty Document Guard

**User Story:** As a PDLC agent, I want the conversion to always produce
a non-empty document, so that the 8090 API does not reject my save
operation due to an empty content payload.

**Acceptance Criteria:**

- **AC-PMC-005.1:** When the input markdown is empty or contains only
  whitespace, the system shall produce a document with exactly one
  placeholder content node.
- **AC-PMC-005.2:** When the input markdown contains content that results
  in no recognized elements, the system shall produce a document with at
  least one content node.

### REQ-PMC-006: Format Asymmetry Handling

**User Story:** As a PDLC agent, I want the system to deliver the
structured document in the serialization format each 8090 endpoint
requires, so that write operations are not rejected due to format
mismatches.

**Acceptance Criteria:**

- **AC-PMC-006.1:** When saving a requirement, the system shall provide the
  structured representation as a serialized JSON string.
- **AC-PMC-006.2:** When saving a blueprint, the system shall provide the
  structured representation as a JSON object.
- **AC-PMC-006.3:** When saving a work order description, the system shall
  provide the structured representation as a JSON object.
- **AC-PMC-006.4:** When the structured representation is provided in the
  wrong serialization format for the target endpoint, the system shall
  reject the operation with a clear error before sending the request.

### REQ-PMC-007: Conversion Warnings

**User Story:** As a PDLC agent, I want to be informed when my markdown
contains elements that cannot be faithfully represented in the target
format, so that I can revise content before it is saved with reduced
fidelity.

**Acceptance Criteria:**

- **AC-PMC-007.1:** When a fenced code block is not closed before the end
  of the input, the system shall include a warning indicating the location
  of the unclosed fence.
- **AC-PMC-007.2:** When the markdown contains strikethrough syntax, the
  system shall warn that it will be rendered as literal text.
- **AC-PMC-007.3:** When the markdown contains task list syntax, the system
  shall warn that checkboxes will be rendered as plain list items.
- **AC-PMC-007.4:** When the markdown contains footnote references, the
  system shall warn that they will be rendered as plain text.
- **AC-PMC-007.5:** When the markdown contains lists nested deeper than one
  level, the system shall warn that deeper nesting will be flattened.
- **AC-PMC-007.6:** When the markdown contains nested blockquotes, the
  system shall warn that only the outermost level will be captured.

### REQ-PMC-008: No External Dependencies

**User Story:** As a PDLC agent operating in constrained environments, I
want the conversion to work without installing external markdown-parsing
libraries, so that the plugin remains portable and has minimal setup
requirements.

**Acceptance Criteria:**

- **AC-PMC-008.1:** The conversion feature shall operate using only
  standard-library capabilities of the runtime environment, with no
  third-party dependencies required.

### REQ-PMC-009: List Item Continuation Lines

**User Story:** As a PDLC agent, I want list items that span multiple
lines to be kept together in a single list item, so that complex list
entries (e.g., multi-sentence descriptions) are not split into separate
items.

**Acceptance Criteria:**

- **AC-PMC-009.1:** When a list item is followed by indented continuation
  lines that are not new list items, the system shall include the
  continuation content within the same list item.
- **AC-PMC-009.2:** When a continuation line is encountered that starts a
  different block structure (e.g., a heading, code block, or table), the
  system shall end the current list and begin the new block.

## Feature Behavior & Rules

**Conversion scope:** The conversion covers the subset of markdown that
the 8090 rich-text editor supports. Markdown features outside this subset
(strikethrough, task lists, footnotes, deeply nested lists, nested
blockquotes, raw HTML) are not converted to equivalent structures. They
are either rendered as plain text or trigger fidelity warnings.

**Heading identifier stability:** Heading identifiers are pure functions of
the heading text. Reordering headings, adding new headings, or editing
unrelated content does not change existing heading identifiers. Only
changing the heading text itself changes its identifier.

**Format selection is endpoint-driven:** The choice between serialized
string and JSON object is determined by which 8090 endpoint is being
called. The agent does not choose the format; the system applies the
correct format automatically based on the artifact type (requirement vs.
blueprint vs. work order).

**Code block language preservation:** When a fenced code block specifies a
language (including diagram languages such as `mermaid`), that language
tag is preserved in the structured output so the 8090 editor can apply
appropriate syntax highlighting or rendering.

**Table structure constraints:** Tables require a header row followed by a
separator row. The first data row is always treated as the header.
Tables without a separator row are not recognized as tables and are
treated as plain text.

**Empty cell handling:** When a table cell contains no text, the
structured output includes a placeholder so the cell is not omitted from
the document structure.

**Raw HTML passthrough:** Raw HTML embedded in markdown is treated as
plain text. It is not parsed or converted to structured nodes.

**Graceful degradation for unclosed fences:** If a fenced code block is
never closed, all remaining content is captured within the code block node
and a warning is emitted. The conversion does not fail.
