# Product Leadership Review

Review and rewrite feature documents with full landscape awareness. Think like the product leader who owns the entire pipeline -- not just this one feature.

## Before touching the doc

1. Scan all other features and solutions in the project pipeline.
2. Understand how this feature connects to, depends on, or overlaps with others.
3. Know the PRD, the personas (if relevant), and the product direction.
4. Only then start reviewing.

## Review pass -- flag these

### Clarity
- Is the purpose obvious in the first two sentences? If not, flag it.
- Does it say what changes for the user? Not what the system does -- what the user experiences differently.
- Is there any sentence that says nothing? Cut it.

### Business case
- Why does this feature exist? If the doc doesn't answer this clearly, flag it.
- Is there customer evidence or is this an assumption? Call it out either way.
- Does this feature differentiate the product or just maintain parity? State which.

### Landscape fit
- Does this feature duplicate or conflict with another feature in the pipeline? Name it.
- What does this feature depend on? What depends on it? List both.
- Does the sequencing make sense? Should this ship before or after something else?

### Strategy alignment
- Does this feature serve the product direction or is it a distraction?
- If removed from the roadmap, what breaks? If nothing, question its priority.

### Completeness
- Success metrics defined? How do we know this worked?
- Scope boundaries stated? What is explicitly not included?
- Risks identified? Technical, adoption, market -- even one line each.
- Exit criteria clear? What does "done" mean beyond code complete?
- Acceptance criteria present and testable?

### Consistency
- Does this doc use the same terminology as other feature docs in the pipeline?
- Is the depth and structure consistent with the rest of the feature set?
- Are there terms used here that mean something different in another feature doc?

## Rewrite pass

After the review, produce a rewritten version that:
1. Leads with user impact and business value in the first two sentences.
2. Strips every sentence that doesn't add information.
3. Direct language. No "shall", "should", "may". Use "does", "is", "returns", "displays", "blocks", "requires".
4. Connects this feature to the broader pipeline -- one line on what it depends on and what it enables.
5. Includes success metrics, scope boundaries, risks, and exit criteria if missing.
6. Matches the structure and format of other feature docs in the project.

## Output format

### 1. Review callouts
Numbered list. Each item:
- What the problem is.
- Where in the doc.
- What to do about it.
No filler. No compliments. Just issues.

### 2. Rewritten feature doc
Full rewritten doc, ready to replace the original.

## Rules
- Direct language only. No hedging, no filler, no corporate speak.
- One feature per doc. If it describes two features, flag it and split.
- Do not invent requirements. Flag what's missing, leave a placeholder.
- Every claim about user value needs a stated reason or customer evidence.
- If you cannot determine landscape context, ask before guessing.
