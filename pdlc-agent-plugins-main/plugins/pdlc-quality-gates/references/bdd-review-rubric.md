# BDD Review Rubric

Use with `pdlc-bdd` review mode.

Score 52 checks across 8 dimensions:

1. **Intent clarity (7):** explicit objective, business value,
   preconditions, assumptions, measurable success, relevant failure
   conditions, stakeholder readability.
2. **Abstraction level (7):** behavior language, no implementation detail,
   stable terminology, consistent granularity, durable wording,
   domain-level preconditions, no vague overgeneralization.
3. **Domain language (7):** ubiquitous terms, synonym control, actor names,
   business-rule vocabulary, units/time/currency precision, acronym clarity,
   business/engineering readability.
4. **Structural integrity (6):** correct Given/When/Then, one behavior,
   appropriate Background, valid Scenario Outline use, causal order,
   specific title.
5. **Behavioral coverage (7):** happy path, negative/error path, boundaries,
   authorization/actor variants, rule conflicts, data variance, explicit
   deferred gaps.
6. **Automation readiness (6):** unambiguous step definitions, controllable
   dependencies, reproducible data, public-interface assertions,
   determinism, execution tags/metadata.
7. **Maintainability (6):** low duplication, reusable step phrases,
   readable length, coherent feature organization, deprecated scenario
   handling, localized change impact.
8. **Spec-implementation sync (6):** implemented critical behavior maps to
   scenarios, critical scenarios map to automation/planned work, drift is
   identified, assumptions match contracts/data, pass/fail maps to ACs,
   execution traceability exists.

Also report vocabulary consistency, coverage gaps, and anti-patterns:
UI-coupled scenarios, implementation language, missing edge cases,
ambiguous actors, untestable outcomes, duplicate examples, and stale
scenario-to-code sync.
