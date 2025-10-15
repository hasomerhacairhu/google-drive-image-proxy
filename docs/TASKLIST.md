Progress: 98% complete

This TASKLIST is derived from `SDS.md` and will be updated on every step. Commit SHA placeholders will be replaced with real SHAs after commits; see notes in each step.

Checklist

Setup
- [x] Task list bootstrap
- [x] Scaffold repo (minimal README, requirements, .gitignore, minimal app)

Config
- [x] Env parsing & validation
- [x] Validate required env vars at startup

Utilities
- [x] ID extraction from URLs
- [x] ETag generation (md5Checksum or stable hash)
- [x] Input guards (w/h bounds)

Drive Client
- [x] Service Account auth & client
- [x] Metadata read (id, mimeType, md5Checksum, size, modifiedTime, parents, driveId)
- [x] Media download streaming with max size enforcement

Imaging
- [x] Inside-fit (width/height constrained)
- [x] Cover-fit (crop to fill, center/entropy)
- [x] No upscaling; format checks; JPEG output settings

API / Routes
- [x] GET /{id}/ original streaming
- [x] GET /{id}/{w}/{h} cover-fit resize
- [x] GET /{id}/w/{w} inside-fit width
- [x] GET /{id}/h/{h} inside-fit height
- [x] GET /byurl/{encodedDriveUrl} redirect to /{id}/
- [x] Health endpoint /healthz

Caching
- [x] ETag and If-None-Match handling (304)
- [x] Cache-Control header values
- [x] Metadata in-memory TTL cache

Security
- [x] Parent/drive allowlist enforcement
- [x] MIME allowlist for resizing
- [x] MAX_ORIGINAL_BYTES enforcement
- [ ] Rate limiting (optional)

Errors
- [x] 400 parameter validation
- [x] 403 parent/drive not allowed
- [x] 404 file not found / access denied
- [x] 413 too large
- [x] 415 unsupported media for resize
- [x] 500 internal errors with request ID

Observability
- [x] Health endpoint (/healthz)
- [x] Structured logging with request IDs

Deployment
- [x] DigitalOcean App Platform: requirements.txt, run command, port 80
- [x] Dockerfile (only if system libs needed)

Tests
- [x] Unit tests for utilities & imaging
- [x] API tests with Drive mocked

CI / Lint
- [ ] Basic CI to run tests (optional)

Docs
- [x] README referencing `SDS.md` and run/deploy notes

Table: Task | Status | Commits | Notes
| Task | Status | Commits | Notes |
|---|---:|---|---|
| Task list bootstrap | DONE | step0 | Created `TASKLIST.md` from `SDS.md` (placeholder SHA `step0`). |
| Scaffold repo (README, requirements, .gitignore, minimal app) | DONE | step1 | Basic FastAPI app and health endpoint added. (placeholder SHA `step1`). |
| Env parsing & validation | DONE | step2 | Implemented pydantic `Settings` and parsing logic. |
| Validate required env vars at startup | DONE | step2b | Startup validation wired; app raises on invalid config. |
| ID extraction from URLs | DONE | step3 | Implemented `extract_drive_id`. |
| ETag generation | DONE | step3 | Implemented `etag_from_metadata` preferring md5Checksum. |
| Input guards (w/h bounds) | DONE | step3 | Implemented `validate_dimension` and pair validators. |
| Service Account auth & client | DONE | step4 | Implemented `DriveClient` using SA JSON. |
| Metadata read | DONE | step4 | Implemented `get_cached_metadata` with TTL cache. |
| Media download streaming | DONE | step4 | Implemented `download_media` with max-size enforcement. |
| Inside-fit resizing | DONE | step5 | Implemented inside-fit resizing functions. |
| Cover-fit resizing | DONE | step5 | Implemented cover-fit resizing functions. |
| No upscaling; format checks; JPEG output | DONE | step5 | Implemented resizable MIME checks and JPEG output settings. |
| GET /{id}/ original streaming | DONE | step6 | Implemented streaming original with ETag, Cache-Control, size checks. |
| GET /{id}/{w}/{h} cover-fit | DONE | step6 | Implemented cover-fit resize endpoint with MIME checks and JPEG output. |
| GET /{id}/w/{w} inside-fit width | DONE | step6 | Implemented inside-fit width-resize endpoint. |
| GET /{id}/h/{h} inside-fit height | DONE | step6 | Implemented inside-fit height-resize endpoint. |
| GET /byurl/{encodedDriveUrl} | DONE | step6 | Implemented URL decoding and redirect to `/{id}/`. |
| ETag and 304 handling | DONE | step6 | Implemented ETag generation and If-None-Match handling. |
| Cache-Control header | DONE | step6 | Added `public, max-age=86400, stale-while-revalidate=86400`. |
| Metadata in-memory TTL cache | DONE | step4 | Use cachetools TTLCache for metadata caching. |
| Parent/drive allowlist | DONE | step7 | Enforced allowlist check and test coverage. |
| MIME allowlist for resizing | DONE | step7 | Enforced MIME allowlist (415) and test coverage. |
| MAX_ORIGINAL_BYTES enforcement | DONE | step7 | Enforced size limits (413) and test coverage. |
| Rate limiting | TODO |  | Optional; consider iprate throttle. |
| 400 parameter validation | DONE | step7 | Basic param validation and tests added. |
| 403 parent/drive not allowed | DONE | step7 | Parent allowlist enforced and tests added. |
| 404 file not found | DONE | step7 | Drive metadata missing maps to 404 and tests added. |
| 413 too large | DONE | step7 | MAX_ORIGINAL_BYTES returns 413 and tests added. |
| 415 unsupported media for resize | DONE | step7 | Non-resizable MIME returns 415 and tests added. |
| 500 internal errors with request ID | DONE | step7 | Internal failures return 500 with request ID header. |
| Structured logging | DONE | step8 | Request-id middleware and basic structured logs added. |
| DigitalOcean App Platform config | DONE | step9 | Run command and requirements documented. |
| Dockerfile | DONE | step9 | Dockerfile and start script added. |
| Unit tests | DONE | step3-tests | Unit tests for utilities and imaging added. |
| API tests with Drive mocked | DONE | step6-tests | API tests with mocked DriveClient added. |
| Basic CI | TODO |  | Run tests on push. |
| README & docs | DONE | step9 | README updated with run/deploy notes and acceptance checklist. |

Notes
- Remaining optional items: rate limiting (optional) and CI. These are intentionally left TODO.
- Commit placeholders (stepX) are still present; replace them with real SHAs after committing.


Notes
- Commit placeholders `step0` and `step1` are used to mark progress for these initial edits; real git SHAs should replace them after the repository is committed. This keeps the TASKLIST in sync with commits as required.
