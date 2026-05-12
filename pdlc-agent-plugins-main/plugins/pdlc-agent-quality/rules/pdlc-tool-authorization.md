# Rule: Tool Authorization

## MUST
- Every tool MUST have a declared permission scope (read, write, execute, admin)
- Agent-to-tool bindings MUST be declared in configuration, not discovered at runtime
- Write/execute tools MUST require explicit user confirmation in interactive mode
- Tool arguments MUST be validated against a schema before execution
- Failed tool calls MUST return structured error objects, not raw exceptions
- Tool outputs MUST be sanitized before inclusion in agent context (strip PII, truncate)

## MUST NOT
- Agents MUST NOT invoke tools outside their declared manifest
- Tool outputs MUST NOT be passed directly to other tools without validation
- Tools MUST NOT have implicit side effects beyond their declared scope
- Agent MUST NOT retry failed tool calls more than 3 times without human intervention

## SHOULD
- Tool invocation SHOULD be logged with: agent ID, tool name, arguments (redacted), result status, latency
- Tools SHOULD implement idempotency for write operations where possible
- Tool timeout SHOULD be configured per-tool based on expected execution time
- Circuit breaker SHOULD be implemented for external service tools
