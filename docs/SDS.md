# SDS — Google Drive Image Proxy (Python) · img.somer.hu

## 1) Overview & Goal

A public, read-only image proxy and resizer that serves images stored in Google Drive (including Shared Drives) by file ID. The service exposes stable, cacheable URLs under `img.somer.hu` and supports proportional downscaling and cover-fit cropping without upscaling. It is deployed on DigitalOcean App Platform (Python).

## 2) Scope

* Fetch image files from specific Google Drive folders or Shared Drives via a Service Account (SA).
* Stream originals and generate resized variants on demand.
* Basic URL rewriting from full Drive links to ID-based routes.
* Production-grade HTTP caching and conditional requests.

## 3) Non-Goals (v1)

* End-user authentication/authorization.
* Format negotiation by `Accept` header (e.g., AVIF/WebP output).
* Processing of animated formats (GIF/WebP) or vector images (SVG).
* Persistent internal storage or CDN management (handled externally if needed).

## 4) Users & Use Cases

* Internal websites and tools that need stable, fast, cached access to Drive-hosted images.
* CMS/automation pipelines that only know the Drive file ID or full link.
* Social/marketing sites consuming fixed dimensions (thumbnails, previews, hero crops).

## 5) Functional Requirements

### Endpoints

* `GET /{id}/`
  Streams the original file from Google Drive.
* `GET /{id}/{w}/{h}`
  Cover-fit resize to width `w` and height `h`, crops to fill, no distortion, no upscaling.
* `GET /{id}/w/{w}`
  Width-constrained proportional downscale (no upscaling).
* `GET /{id}/h/{h}`
  Height-constrained proportional downscale (no upscaling).
* `GET /byurl/{encodedDriveUrl}`
  Extracts the file ID from a URL-encoded Google Drive link and redirects (302) to `/{id}/`.

### Input Rules

* `w` and `h` are positive integers within [1, 10 000].
* When original dimensions are smaller than requested, do not upscale; use original bounds.
* Only process supported raster formats for resizing (see §8).

## 6) Image Processing Rules

* Originals are streamed byte-for-byte.
* Cover-fit (`/{w}/{h}`): crop to fill target rectangle without distortion; center/entropy crop.
* Inside-fit (`/w/{w}`, `/h/{h}`): preserve aspect ratio and constrain by the specified edge.
* Default output format for processed images is JPEG with visually lossless quality and typical web optimizations.
* Non-resizable formats (e.g., SVG, animated GIF/WebP) return originals only; any resize request returns 415.

## 7) Google Drive Access

### Auth Model

* Service Account (SA) with Drive API enabled.
* Target folders or Shared Drives are shared with the SA as **Viewer**.
* No end-user OAuth flows.

### Required Operations

* Metadata read for each file (id, mimeType, md5Checksum, size, modifiedTime, parents, driveId).
* Media download stream for originals (enforced max size).

## 8) Security & Access Control

* **Parent allowlist**: Only serve files whose parent folder(s) or driveId are included in a configurable allowlist. Others → 403.
* **MIME allowlist**:

  * Resizing allowed for: `image/jpeg`, `image/png`, `image/webp`.
  * Originals can be streamed for additional safe image types (e.g., GIF, SVG) but resize requests return 415.
* **Maximum original size**: Reject files larger than a configured byte limit with 413.
* **Rate limiting** (optional v1, recommended v1.1): IP-based throttle to prevent abuse.
* **CORS**: Not required for typical image consumption; remain disabled unless needed.

## 9) Caching & Performance

* **ETag**: Prefer Drive `md5Checksum`. If absent, compute a stable hash over `(id, modifiedTime, size)`.
* **Cache-Control**: `public, max-age=86400, stale-while-revalidate=86400`.
* **Conditional GET**: Respect `If-None-Match` and return 304 when appropriate.
* **Metadata cache**: In-memory TTL cache (e.g., 5–15 minutes) to reduce Drive API calls.
* **No persistent local storage**: The service is stateless; rely on HTTP/CDN caches for scale.

## 10) Error Handling

* 400: Invalid parameters (bad/missing ID, invalid dimensions, malformed link).
* 403: File’s parent/drive not on the allowlist.
* 404: File not found or SA lacks access.
* 413: File exceeds configured maximum size.
* 415: Unsupported MIME type for resizing.
* 500: Unhandled/internal errors (logged with correlation data).

## 11) Observability

* Health endpoint: `/healthz` returns a minimal JSON confirming liveness.
* Structured request/response logging at INFO; errors at WARN/ERROR with request ID.
* Metrics endpoint is optional (future); logs are sufficient for v1.

## 12) Configuration (Environment Variables)

* `PORT`: HTTP port (default 80 on App Platform).
* `GCP_SA_JSON`: Complete Service Account JSON (as a single secret env var).
* Parent allowlist removed: the service will serve any Drive file the service account can access. Use Drive sharing to restrict access if needed.
* `MAX_ORIGINAL_BYTES`: Maximum original file size in bytes (e.g., 26214400 for 25 MiB).
* `BASE_URL`: External base URL (e.g., `https://img.somer.hu`).
* `LOG_LEVEL`: `INFO` or `DEBUG`.

## 13) Deployment (DigitalOcean App Platform)

* **Environment**: Python.
* **Process**: ASGI (FastAPI) served by Uvicorn.
* **Run command**: Uvicorn serving the FastAPI app bound to `0.0.0.0:${PORT}`.
* **Port**: 80.
* **Domain**: Attach `img.somer.hu` and preserve path prefix.
* **Secrets**: Store `GCP_SA_JSON` as an encrypted secret. Configure other env vars per §12.
* **Scaling**: 1–3 containers to start; horizontal scaling as needed. No persistent volumes.
* **Build**: Python buildpack with `requirements.txt`. If system image libs are required (e.g., libwebp), provide a Docker image instead.

## 14) Data Flow (Textual)

1. Client requests a URL under `img.somer.hu`.
2. Service validates path, extracts Drive file ID (or redirects via root encoded path).
3. Service fetches cached metadata (or queries Drive if absent).
4. Whitelist and MIME checks are applied; size limit enforced on download.
5. For original: stream bytes; for resized: load into memory, process, return optimized JPEG.
6. Response includes proper `Content-Type`, `ETag`, and `Cache-Control` headers.
7. Subsequent conditional requests may return 304; downstream CDN/browser caches apply.

## 15) Acceptance Criteria

* Original endpoint (`/id/{id}/`) returns the exact Drive file with correct `Content-Type` and caching headers.
* Cover-fit endpoint (`/{id}/{w}/{h}`) produces the target rectangle without distortion or upscaling; subject is reasonably centered/cropped.
* Inside-fit endpoints (`/w/{w}`, `/h/{h}`) maintain aspect ratio, never upscale, and meet the edge constraint.
* `/{encodedDriveUrl}` reliably extracts ID patterns from standard Drive URLs and redirects to `/id/{id}/`.
* ETag/conditional requests function correctly (304 on match).
* Files outside the allowlist are rejected with 403.
* Non-resizable MIME resize requests return 415; oversize originals return 413.
* P95 end-to-first-byte for cached metadata paths ≤ 250 ms under normal load (network permitting).

## 16) Risks & Mitigations

* **Drive rate limits**: Use metadata TTL cache; encourage CDN caching; consider exponential backoff on API errors.
* **Large images**: Enforce `MAX_ORIGINAL_BYTES`; consider range requests in future.
* **Animated or vector formats**: Restrict to original streaming; document 415 behavior for resize attempts.
* **Security misconfiguration**: Enforce parent/drive allowlist; keep SA JSON only in secrets; least-privilege sharing on Drive.

## 17) Future Enhancements

* Output format negotiation (WebP/AVIF) via `Accept` header and query params.
* Time-limited signed URLs for private distributions.
* Drive push notifications / PubSub to proactively invalidate metadata cache.
* Range requests and streaming transforms for very large sources.
* Smart cropping heuristics (entropy/saliency) tuning; face-aware cropping if needed.

## 18) Compliance & Licensing

* Ensure rights to publicly serve the whitelisted Drive folders/Shared Drives.
* Service Account has Viewer access only to the minimum required scope and locations.
* All third-party libraries must be under permissive licenses compatible with deployment.

## 19) Glossary

* **Cover fit**: Resize to fill a target rectangle; crop overflow; no distortion.
* **Inside fit**: Resize to fit entirely within the target bound; no cropping; preserves aspect.
* **ETag**: Validator used for conditional caching (304 responses).
* **SA (Service Account)**: Google Cloud identity used for server-to-server access.
