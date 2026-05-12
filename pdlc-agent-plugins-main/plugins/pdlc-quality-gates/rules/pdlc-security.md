# Security Rules

> Non-negotiable security standards for all code in this project.

## No Secrets in Code

**Applies to:** All files

**Rule:** Never commit secrets, credentials, API keys, tokens, passwords, or connection
strings to the repository. Use environment variables or a secrets manager.

```
# Avoid
const API_KEY = "sk-abc123def456";
DATABASE_URL = "postgres://admin:password@prod.db.example.com/mydb"

# Correct
const API_KEY = process.env.API_KEY;
```

**Rationale:** Secrets in code are the #1 cause of security incidents. Once committed,
they persist in git history even after removal.

## No Secrets in Logs

**Applies to:** All logging statements

**Rule:** Never log authentication tokens, passwords, session IDs, PII, or request bodies
that may contain credentials.

```
# Avoid
logger.info(`User login: ${email} with password: ${password}`);
logger.debug(`Auth header: ${req.headers.authorization}`);

# Correct
logger.info(`User login: ${email}`);
logger.debug("Auth header: [redacted]");
```

## Input Validation

**Applies to:** All API endpoints, form handlers, database queries

**Rule:** Validate and sanitize all external input. Never construct SQL, shell commands,
or HTML from unvalidated user input.

**Rationale:** Prevents injection attacks (SQL, XSS, command injection).

## Authentication Required

**Applies to:** All API endpoints except health checks, login, and public webhooks/callbacks

**Rule:** Every endpoint must verify authentication. Centralize auth logic in middleware,
guards, or decorators — the key requirement is that auth enforcement is systematic and
cannot be accidentally omitted from new routes. Per-route decorators tied to a shared
auth system (e.g., `@requires_auth`, `@UseGuards(AuthGuard)`) satisfy this rule.

## Least Privilege

**Applies to:** Database connections, API keys, service accounts

**Rule:** Use the minimum permissions needed. Read-only where possible. Never use admin
credentials in application code.
