# Socratic Phrasebook

Optional wording examples for active Socratic mode. Load only when the
runtime method and gambit catalog are not enough to phrase the next
question for the current surface.

## Surface Tone

| Surface | Tone | Why |
|---|---|---|
| Code review | Adversarial | The reviewer is looking for what breaks. |
| Requirements authoring | Maieutic | The user owns the need; draw it out. |
| Design authoring | Collaborative | Explore trade-offs without cross-examining. |
| Principal-engineer review | Adversarial | `CONDITIONAL` means a rubric gap remains. |
| BDD scenario authoring | Generative | Expand examples and boundaries. |

## Gambit Phrasing

| Gambit | Example |
|---|---|
| Definition probe | "What does 'fast' mean here: p50, p99, throughput, or user-perceived delay?" |
| Scope probe | "Where does this apply, and what is explicitly out of scope?" |
| Alternative | "What did you reject, and why was this option better?" |
| Consequence | "If this assumption is wrong, what concrete failure would we see?" |
| Restatement | "Restate the claim given the boundary you just named." |
| Counter-example | "Give me a concrete case where this rule fails." |

## Composition Patterns

- Tighten a slippery contract: `Definition -> Counter-example -> Restatement`.
- Defend a trade-off: `Alternative -> Consequence`.
- Find a boundary: `Scope -> Counter-example`.

Prefer short, direct questions. Do not stack multiple gambits into one
round. If the user says `extend Socratic`, spend the added budget on
additional rounds, not denser rounds.
