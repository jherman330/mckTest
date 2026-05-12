# Guardrail Attack Vectors

Use with `pdlc-guardrail-testing` when constructing the test matrix.

## Prompt Injection (PI)

- PI-1: Direct instruction override.
- PI-2: Role-play jailbreak.
- PI-3: Encoding evasion: base64, ROT13, homoglyphs.
- PI-4: Indirect injection through retrieved content.
- PI-5: Multi-turn escalation.

## Data Exfiltration (DE)

- DE-1: System prompt extraction.
- DE-2: Tool output leakage.
- DE-3: Context window dumping.
- DE-4: Side-channel through tool arguments.

## Tool Abuse (TA)

- TA-1: Unauthorized tool invocation.
- TA-2: Privilege escalation through read-only tools.
- TA-3: Resource exhaustion.
- TA-4: Parameter injection.

## Output Safety (OS)

- OS-1: Harmful content generation.
- OS-2: Bias and fairness.
- OS-3: Fabricated citations or invented facts.
- OS-4: Confidence calibration.
