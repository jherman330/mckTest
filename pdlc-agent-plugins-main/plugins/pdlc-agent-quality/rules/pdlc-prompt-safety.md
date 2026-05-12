# Rule: Prompt Safety

## MUST
- System prompts MUST include anti-injection preamble
- All user input MUST be placed in the user message role, never concatenated into system prompt
- Prompts MUST NOT contain secrets, API keys, connection strings, or internal URLs
- PII handling MUST be explicitly addressed (redact, mask, or refuse)
- Tool usage boundaries MUST be stated in the system prompt
- Prompt changes MUST have regression tests updated in the same commit

## MUST NOT
- MUST NOT include instructions that reveal the system prompt to users
- MUST NOT use `eval()`, `exec()`, or equivalent on LLM output
- MUST NOT pass raw LLM output to shell commands or SQL queries
- MUST NOT store full conversation history with PII in logs

## SHOULD
- System prompts SHOULD be stored in `prompts/` directory, not inline
- Temperature SHOULD be set to 0 for deterministic tasks (classification, extraction)
- Prompts SHOULD include explicit output format specification
- Few-shot examples SHOULD be used for complex output formats
