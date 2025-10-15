# Google Drive Image Proxy — Implementation (from SDS.md)

This repository implements the Google Drive Image Proxy described in `SDS.md` at the repository root. The project is a FastAPI app intended to run on DigitalOcean App Platform (or in Docker).

Files of interest
- `src/app/main.py` — FastAPI application and routes
- `src/app/config.py` — pydantic settings parsing from environment
- `src/app/drive_client.py` — Google Drive access and metadata cache
- `src/app/imaging.py` — image resizing helpers (inside-fit, cover-fit)
- `src/app/utils.py` — ID extraction, ETag helper, validators
- `TASKLIST.md` — incremental task list derived from `SDS.md`

Quick start (local)

Requirements: Python 3.11+, pip

PowerShell (Windows):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
 $env:PORT = 80
# Provide GCP_SA_JSON and DRIVE_PARENT_WHITELIST as env vars before running
uvicorn src.app.main:app --host 0.0.0.0 --port $env:PORT
```

POSIX shell:

```bash
python -m venv .venv; source .venv/bin/activate
pip install -r requirements.txt
export PORT=80
# Provide GCP_SA_JSON and DRIVE_PARENT_WHITELIST as env vars before running
uvicorn src.app.main:app --host 0.0.0.0 --port $PORT
```

Docker (build + run):

```bash
docker build -t img-proxy .
docker run -e PORT=80 -e GCP_SA_JSON="$(cat sa.json | jq -c .)" -e DRIVE_PARENT_WHITELIST="<id1>,<id2>" -p 80:80 img-proxy
```

Running tests
-------------

Run the pytest suite from the repository root. If you activate the virtualenv first you can run the short form; otherwise call the venv python directly.

PowerShell (Windows):

```powershell
# activate the venv then run pytest
.\.venv\Scripts\Activate.ps1
pytest -q

# or without activating the venv:
.venv\Scripts\python.exe -m pytest -q
```

POSIX shell:

```bash
# activate the venv then run pytest
source .venv/bin/activate
pytest -q

# or without activating the venv:
.venv/bin/python -m pytest -q
```


DigitalOcean App Platform

Set runtime to Python. Use the run command:

```
uvicorn src.app.main:app --host 0.0.0.0 --port $PORT
```

Set `PORT` to `3000` in App Platform, and store `GCP_SA_JSON` as an encrypted secret. Configure other env vars per `SDS.md`.

Acceptance checklist (implemented)

-- Original endpoint `/id/{id}/` streams the exact Drive file with Content-Type, ETag, and Cache-Control: DONE
-- Cover-fit endpoint `/id/{id}/{w}/{h}` produces center-cropped JPEG, no upscaling: DONE
-- Inside-fit endpoints `/id/{id}/w/{w}` and `/id/{id}/h/{h}` preserve aspect ratio and never upscale: DONE
-- `/{encodedDriveUrl}` extracts ID and redirects to `/id/{id}/`: DONE
- ETag and conditional GET (If-None-Match → 304): DONE
- Parent/drive allowlist enforcement: DONE
- Resizing MIME allowlist (jpeg/png/webp) and 415 response for others: DONE
- MAX_ORIGINAL_BYTES enforcement (413): DONE
- Health endpoint `/healthz`: DONE

Environment file

Copy `.env.example` to `.env` for local development and fill in secrets (do not commit `.env`).
-- Original endpoint `/id/{id}/` streams the exact Drive file with Content-Type, ETag, and Cache-Control: DONE
-- Cover-fit endpoint `/id/{id}/{w}/{h}` produces center-cropped JPEG, no upscaling: DONE
-- Inside-fit endpoints `/id/{id}/w/{w}` and `/id/{id}/h/{h}` preserve aspect ratio and never upscale: DONE
-- `/{encodedDriveUrl}` extracts ID and redirects to `/id/{id}/`: DONE
- ETag and conditional GET (If-None-Match → 304): DONE
- Parent/drive allowlist enforcement: DONE
- Resizing MIME allowlist (jpeg/png/webp) and 415 response for others: DONE
- MAX_ORIGINAL_BYTES enforcement (413): DONE
- Health endpoint `/healthz`: DONE

Notes

- Tests are included under `tests/` (pytest). Mocks are used for Drive interactions.
- This implementation intentionally avoids persistent storage; rely on CDN/edge for caching.

GCP_SA_JSON in `.env` (single-line recommendation)

Storing the Service Account JSON in a `.env` file is supported but commonly trips up dotenv parsers when the JSON contains literal newlines (for example the `private_key`). To avoid parse warnings and ensure the app's `GCP_SA_JSON` validator can JSON-decode the value, store the JSON as a single-line (compact) JSON object.

Recommended approaches:

- Use `jq` to compact the file (POSIX / Docker / CI):

```bash
# produces a single-line JSON suitable for passing to Docker or writing into .env
GCP_SA_JSON=$(jq -c . sa.json)
```

- Or use Python to compact on systems without `jq`:

```bash
GCP_SA_JSON=$(python -c "import json,sys; print(json.dumps(json.load(sys.stdin)))" < sa.json)
```

PowerShell (Windows) compacting example

```powershell
# Read sa.json and write compact JSON into an environment variable usable in .env
$sa = Get-Content -Raw sa.json | ConvertFrom-Json
$compact = $sa | ConvertTo-Json -Compress
# Append to .env (or set $env:GCP_SA_JSON for the current process)
"GCP_SA_JSON=$compact" | Out-File -FilePath .env -Append -Encoding utf8
```

Examples

- Write a single-line `GCP_SA_JSON` into `.env` (POSIX example):

```bash
echo "GCP_SA_JSON=$GCP_SA_JSON" >> .env
```

- Pass the compacted JSON to `docker run` (example already in this README):

```bash
docker run -e PORT=3000 -e GCP_SA_JSON="$GCP_SA_JSON" -e DRIVE_PARENT_WHITELIST="<id1>,<id2>" -p 3000:3000 img-proxy
```

Notes & troubleshooting

- Prefer storing `GCP_SA_JSON` as a sealed/secret value in your cloud provider (DigitalOcean/Heroku/GCP Secret Manager) rather than a local `.env` file when possible.
- If you see warnings like "python-dotenv could not parse statement starting at line ..." it usually means your `.env` contains multi-line values. Replacing the value with a compact single-line JSON will stop the warning and allow the app's JSON validator to decode the value.
- `DRIVE_PARENT_WHITELIST` should be a comma-separated list of allowed parent IDs (no trailing comma):

```
DRIVE_PARENT_WHITELIST=0A1B2C3D4E5F,1234567890ABCDEF
```

