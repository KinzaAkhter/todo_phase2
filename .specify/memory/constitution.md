<!-- SYNC IMPACT REPORT
Version change: N/A → 1.0.0
List of modified principles: N/A (new constitution)
Added sections: All principles and sections based on user input
Removed sections: None (new constitution)
Templates requiring updates:
- .specify/templates/plan-template.md: ✅ reviewed, "Constitution Check" section exists and will need to incorporate new principles
- .specify/templates/spec-template.md: ✅ reviewed, requirements section aligns with new constitution
- .specify/templates/tasks-template.md: ✅ reviewed, task categorization reflects new principles
- .claude/commands/sp.constitution.md: ✅ reviewed, no outdated references
Templates requiring updates: ✅ All templates reviewed and aligned
Follow-up TODOs: None
-->

# Authenticated Full-Stack Todo Web Application (AI / Spec-Driven Development) Constitution

## Core Principles

### Spec-first development (no implementation without an approved spec)
Spec-first development (no implementation without an approved spec). All features must directly map to stated project requirements and every API endpoint must be explicitly defined and secured. This ensures deterministic, reproducible code generation via Claude Code and maintains end-to-end traceability from requirements → spec → plan → tasks → implementation.

### Deterministic, reproducible code generation via Claude Code
Deterministic, reproducible code generation via Claude Code. All code must be generated via spec-driven prompts with no manual coding. This ensures consistency, quality, and adherence to architectural constraints while maintaining security-by-design principles.

### Security-by-design (authentication, authorization, and user isolation)
Security-by-design (authentication, authorization, and user isolation). All API requests require a valid JWT token, JWT verification must occur in FastAPI middleware, token signature verified using shared secret (`BETTER_AUTH_SECRET`), requests without valid tokens must return 401 Unauthorized, and users may only access or modify their own tasks. This ensures robust security at every level of the application.

### Clear separation of concerns (frontend, backend, database, auth)
Clear separation of concerns (frontend, backend, database, auth). The architecture follows specific technology stack requirements: Frontend: Next.js 16+ (App Router), Backend: Python FastAPI, ORM: SQLModel, Database: Neon Serverless PostgreSQL, Authentication: Better Auth (JWT enabled), Spec-driven tooling: Claude Code + Spec-Kit Plus. This ensures maintainable, scalable architecture.

### End-to-end traceability from requirements → spec → plan → tasks → implementation
End-to-end traceability from requirements → spec → plan → tasks → implementation. Each spec must be independently verifiable with no speculative features outside defined specs and environment variables must be used for secrets and credentials. This ensures complete visibility and accountability throughout the development process.

## Architecture and Security Constraints

All features must directly map to stated project requirements. Every API endpoint must be explicitly defined and secured. Authentication must be JWT-based and enforced on all backend routes. User data isolation is mandatory at the database and API layers. No manual coding; all code must be generated via spec-driven prompts. Token signature verified using shared secret (`BETTER_AUTH_SECRET`). Users may only access or modify their own tasks.

## Development Workflow

Follow Agentic Dev Stack strictly: Write spec → Generate plan → Break into tasks → Implement. Each spec must be independently verifiable. No speculative features outside defined specs. Environment variables must be used for secrets and credentials. All development must follow the Agentic Dev Stack workflow for maximum effectiveness and consistency.

## Success Criteria

All basic-level Todo features implemented as a web application. Secure, multi-user task management with enforced ownership. Fully functional REST API consumed by the frontend. Authentication works end-to-end with JWT verification. Project passes spec compliance, security checks, and hackathon evaluation. These criteria ensure the project meets its fundamental objectives.

## Governance

This constitution supersedes all other practices and development approaches. All implementation must verify compliance with these principles. Complexity must be justified against these core principles. All changes to this constitution require explicit documentation, approval, and migration planning. The constitution ensures consistent, high-quality development practices throughout the project lifecycle.

**Version**: 1.0.0 | **Ratified**: 2026-01-09 | **Last Amended**: 2026-01-09