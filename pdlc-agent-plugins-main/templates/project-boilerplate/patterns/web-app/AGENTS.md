# {{PROJECT_NAME}} — 3-Tier Web Application

> Extends the PDLC Focus Model core with conventions specific to
> frontend + API + database web applications.

## Architecture Conventions

### API Design
- RESTful endpoints following `/{version}/{resource}/{id}` convention
- API versioning via URL path prefix (`/api/v1/...`)
- Consistent error response shape: `{ error: { code, message, details } }`
- Pagination via `?page=N&limit=M` with `{ data, total, page, limit }` envelope
- All endpoints return JSON; use appropriate HTTP status codes

### Database
- All schema changes via migrations (never manual DDL)
- Migrations MUST be reversible or explicitly documented as forward-only
- Seed data separated from migrations
- No raw SQL in application code — use ORM/query builder
- Indexes on all foreign keys and frequently queried columns

### Frontend
- Components follow single responsibility — one component, one purpose
- Colocate component + test + styles in the same directory
- Server state via TanStack Query (or equivalent cache layer) — never in component state
- Client state via Zustand / Redux / Context — only for UI-local concerns
- No direct API calls from components — use hooks that wrap the API client

### State Management Rules
- **Server state** (data from API): managed by query cache, never duplicated in local state
- **Client state** (UI state): managed by store or context, never fetched from API
- **Form state**: managed by form library (React Hook Form or equivalent)
- **URL state**: managed by router (filters, pagination, selected tab)

### Error Handling
- API errors caught at the API client layer, converted to typed error objects
- Components display user-friendly messages, never raw error details
- Toast notifications for transient errors, inline messages for field validation
- Unhandled promise rejections logged to monitoring, not silently swallowed
