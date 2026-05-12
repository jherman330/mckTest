# Architecture: 3-Tier Web Application

## Overview

```
┌─────────────────────────────────────────────┐
│                  Frontend                   │
│  React/Vue + Router + Query Cache + Store   │
│  Served by CDN or static hosting            │
└─────────────────┬───────────────────────────┘
                  │ HTTPS / JSON
┌─────────────────▼───────────────────────────┐
│                 API Server                  │
│  Express/FastAPI + Auth Middleware + Zod    │
│  Stateless, horizontally scalable           │
└─────────────────┬───────────────────────────┘
                  │ SQL / ORM
┌─────────────────▼───────────────────────────┐
│                 Database                    │
│  PostgreSQL + Migrations + Seed Data        │
│  Managed service (Azure Database for PG)    │
└─────────────────────────────────────────────┘
```

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| API style | REST | Simpler than GraphQL for CRUD; well-tooled |
| Auth | JWT with refresh tokens | Stateless API; token rotation for security |
| ORM | Prisma (TS) / SQLAlchemy (Py) | Type-safe queries, migration support |
| State | TanStack Query + Zustand | Server/client state separation |
| Testing | Vitest + RTL + MSW + Playwright | Full pyramid, MSW for API mocking |

## Data Flow

1. User action triggers component event handler
2. Handler calls a hook (e.g., `useCreateAlert`)
3. Hook calls API client method with typed request
4. API client sends HTTP request with auth header
5. API middleware validates auth, parses body (Zod)
6. Route handler calls service layer
7. Service layer calls ORM for DB operations
8. Response flows back through the same layers

## Extension Points

- **New page**: Add route + page component + API hook + MSW handler
- **New API endpoint**: Add route + controller + service + migration (if schema change)
- **New entity**: Add Prisma model + migration + seed + types + API routes
