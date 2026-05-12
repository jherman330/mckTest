# Action Intent Detection

Every user request falls into one of two modes: **ACTION** or
**CONSIDERATION**. Misclassifying the mode leads to either unwanted
changes or frustrating inaction. Detect the mode before doing any work.

## Modes

### ACTION — Implement Now

The user wants the agent to make changes: write code, create files,
run commands, apply fixes.

| Signal Words |
|-------------|
| implement |
| build |
| fix |
| create |
| deploy |
| install |
| delete |
| refactor |
| migrate |
| update |
| add |
| remove |
| write |
| run |
| execute |

### CONSIDERATION — Analyze Only

The user wants the agent to think, not act: explore options, evaluate
trade-offs, surface risks, or answer a question.

| Signal Words |
|-------------|
| consider |
| think about |
| evaluate |
| explore |
| what if |
| would it make sense |
| how would we |
| compare |
| pros and cons |
| take no action |
| don't change anything |
| just look at |
| assess |
| review (without "and fix") |

## Behavior by Mode

### When ACTION is detected

Proceed with implementation. Apply standard pre-completion checks
(see `output-self-check.md`) before finishing.

### When CONSIDERATION is detected

1. **Halt implementation.** Do not write, modify, or delete any files.
2. **Summarize analysis.** Present findings, options, and trade-offs.
3. **Present options.** If multiple approaches exist, lay them out with
   pros and cons.
4. **Ask clarifying questions.** Surface anything that would change the
   recommendation.

## Ambiguous Requests

Some requests blend both modes or use vague language. When the intent is
unclear:

> "Should I implement this now, or are we still exploring options?"

Ask before acting. A five-second clarification prevents a five-minute
rollback.

## Compound Requests

Requests containing both CONSIDERATION and ACTION signal words (e.g.,
"analyze X and then refactor Y") are **multi-turn tasks**, not single
operations. Decompose per the Focus Model:

1. CONSIDERATION phase first — produce analysis, persist to
   `.agents/work/`.
2. ACTION phase second — proceed from the persisted artifact as input.

Each phase is a separate turn with its own mode classification. Do not
think and do in the same turn — this causes scattering (see Focus Model
primer).

## Hard Rule

**Never implement during CONSIDERATION mode.** If signal words suggest
CONSIDERATION but user intent appears to be ACTION, apply the Question
tier from `push-back-principles.md` before reclassifying.

If analysis reveals something that should be fixed, recommend the fix —
do not apply it.

## Precedence

Action-intent classification is a heuristic. When classification is
uncertain, `push-back-principles.md` governs. Clarify before
reclassifying.
