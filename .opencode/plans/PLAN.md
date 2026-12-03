# LiteLLM API gateway release plan

Deliver a self-hosted gateway for organizations with multiple teams: a React/TypeScript console, Python/FastAPI management and inference APIs using the LiteLLM SDK, PostgreSQL with Alembic migrations, and Redis rate limits. Use OIDC for people and revocable digest-backed keys for applications. Serve the console and APIs behind one TLS endpoint using Docker Compose on Linux.

Support model listing, streaming and non-streaming chat, and embeddings only for tested provider/model combinations. Baseline providers are OpenAI and Anthropic for chat and OpenAI for embeddings. Cost estimates are not invoices. Payment processing, hard dollar caps, arbitrary upstream URLs, and multi-region HA are outside v1.

| Task | Depends on | Deliverable and release check |
| --- | --- | --- |
| GW-01 Release contract | — | Pin and verify the SDK license, endpoint/model matrix, role matrix, streaming and error contracts, load and recovery targets. |
| GW-02 Bootstrap | GW-01 | Build backend, migration and CI entry points. Start a fresh database and run tests against PostgreSQL, Redis and a mock provider. |
| GW-03 Management API | GW-02 | Implement OIDC, team membership, provider secret references, aliases, grants, key lifecycle and audit records. Test cross-team denial and revocation. |
| GW-04 Console | GW-01 | Build operator and member flows, one-time key display, usage and playground. Verify loading, empty and denied states with browser tests. |
| GW-05 Inference | GW-03 | Verify SDK-client requests, SSE, disconnect, timeout and provider failures. Reject unsupported overrides. Do not retry ambiguous dispatches. |
| GW-06 Usage and limits | GW-05 | Enforce team rate limits atomically. Attribute request outcomes and provider usage; mark missing counts unknown. Test concurrency and interruption. |
| GW-07 Integration | GW-04, GW-06 | Complete browser-to-client-to-ledger lifecycle, revoke a key and confirm denial; check tenant isolation and live provider compatibility. |
| GW-08 Operations | GW-07 | Verify single-host install, TLS, readiness, secret injection, redacted telemetry, alerts, load, backup restoration and upgrade rollback. |
| GW-09 Release docs | GW-08 | Have a second operator exercise setup and recovery guides. Publish exact commands, supported combinations and verified limitations. |

Use `apps/web/`, `services/api/`, `contracts/`, `infra/`, `tests/`, `docs/`, and `.github/workflows/`. Push this plan and progress record first, then push each tested and reviewed task. Do not claim live or operational checks based solely on mocks.
