# Blueprint: ProseMirror Conversion

## Overview

`lib/prosemirror.py` converts markdown text to TipTap-compatible
ProseMirror JSON documents. The 8090 API requires both markdown and
ProseMirror representations for all write operations; this module handles
the conversion using only Python stdlib.

## Architecture

### Parser Design

The converter uses a line-by-line state machine with two layers:

1. **Block-level parser** — Iterates lines, matching block-level patterns
   (headings, code blocks, tables, lists, blockquotes, horizontal rules)
   and delegating to specialized parsers.
2. **Inline parser** — Regex-based (`_INLINE_PATTERN`) that scans text for
   inline marks (bold, italic, code, links, images) and produces ProseMirror
   text nodes with marks.

```mermaid
flowchart TD
    MD[Markdown text] --> SPLIT[Split into lines]
    SPLIT --> LOOP{Line pattern?}
    LOOP -->|"```"| CB[_parse_code_block]
    LOOP -->|"# heading"| HD[Heading node]
    LOOP -->|"| table"| TB[_parse_table]
    LOOP -->|"- item"| BL[_parse_bullet_list]
    LOOP -->|"1. item"| OL[_parse_ordered_list]
    LOOP -->|"---"| HR[horizontalRule]
    LOOP -->|"> quote"| BQ[_parse_blockquote]
    LOOP -->|other| PG[Paragraph node]

    HD --> INL[_parse_inline]
    TB --> INL
    BL --> INL
    OL --> INL
    BQ --> INL
    PG --> INL

    INL --> MARKS{Match?}
    MARKS -->|"`code`"| CODE[code mark]
    MARKS -->|"**bold**"| BOLD[bold mark]
    MARKS -->|"*italic*"| ITAL[italic mark]
    MARKS -->|"[text](url)"| LINK[link mark]
    MARKS -->|"![alt](url)"| IMG[image node]
    MARKS -->|plain text| TEXT[text node]

    CB --> DOC[doc node]
    HR --> DOC
    CODE --> DOC
    BOLD --> DOC
    ITAL --> DOC
    LINK --> DOC
    IMG --> DOC
    TEXT --> DOC
```

### Supported Elements

| Markdown | ProseMirror Type | Notes |
|----------|-----------------|-------|
| `# H1` – `###### H6` | `heading` (level 1-6) | Generates deterministic `id` and `data-toc-id` attrs |
| Paragraph | `paragraph` | Default for unmatched lines |
| `` ``` `` code block | `codeBlock` | Preserves language attr (including `mermaid`) |
| `| table |` | `table` → `tableRow` → `tableHeader`/`tableCell` | Header row = first row; separator row skipped |
| `- item` / `* item` | `bulletList` → `listItem` | Continuation lines (indented) become additional paragraphs |
| `1. item` | `orderedList` → `listItem` | Same continuation behavior |
| `> quote` | `blockquote` | Multi-line support |
| `---` | `horizontalRule` | |
| `**bold**` | `bold` mark | |
| `*italic*` | `italic` mark | |
| `` `code` `` | `code` mark | |
| `[text](url)` | `link` mark with `href` attr | |
| `![alt](url)` | `image` node with `src`, `alt` attrs | |

### Heading ID Generation

Headings receive deterministic IDs compatible with 8090's TipTap editor:

```
{slug}-{8-digit-hash}
```

- Slug: lowercase, non-alphanumeric replaced with `-`, trimmed
- Hash: first 8 hex digits of MD5, converted to integer mod 10^8

Example: `"Business Problem"` → `business-problem-55065823`

### Empty Document Guard

If the input produces no content nodes, a single paragraph with a space
character is emitted. This prevents 8090 from rejecting an empty
`content` array.

## Constraints

- **Stdlib only** — No markdown parsing libraries (commonmark, mistune)
- **Flat lists only** — Nested list indentation is handled via continuation
  lines, not recursive nesting. Deeply nested lists may not render
  identically to the source.
- **No HTML passthrough** — Raw HTML in markdown is treated as plain text
