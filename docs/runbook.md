# Runbook — Study Assistant

Run commands from the `python_service/` repository root, which contains
`compose.yaml`, `Dockerfile`, `Dockerfile.ui` and `.env.example`.

## Prerequisites & Configuration

On Windows 11, start Docker Desktop with the WSL 2 backend and Linux containers.
Check that `docker info` shows a server and that the Docker Compose
plugin is available through `docker compose version`. The default deployment needs host ports 8000 and 8501 available.
Use Python 3.12 with the project dependencies installed for the Lab 9 checker.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
git check-ignore .env
docker compose config --quiet
```

Use `LLM_PROVIDER=stub` for local verification without an external LLM key.
Set a unique `API_ADMIN_KEY` to enable authenticated feedback listing and set
`SESSION_SALT` to an environment-specific secret. Set provider credentials in
`.env` if the selected provider requires them. Keep existing values when
updating an environment. Compose loads `.env` into the API and overrides
`DATABASE_URL` to `sqlite:////data/assistant.db`. The UI reaches the API
inside Compose at `http://api:8000`.

For dev/staging/prod parity, promote the same built API and UI images through
all environments. Supply environment-specific application settings through
each host's `.env`. Keep deployment wiring consistent. Never commit `.env`,
copy it into an image, or include its values in logs or screenshots. Store
CI credentials in GitHub Actions secrets when needed.

## Start & Stop

Build and start from source for local verification.

```powershell
docker compose up -d --build --wait
docker compose ps
docker compose logs -f api
```

Press Ctrl+C to exit the log stream. To stop and remove the containers:

```powershell
docker compose down
```

Compose mounts `assistant-data` at `/data` in the API container. A normal
`down` retains the volume. **Never run `docker compose down -v` in production**
because it deletes `assistant-data` and the SQLite data in it. Use the same
Compose project name when starting again so Compose mounts the same volume.

## Healthcheck & Verification

```powershell
python scripts/check_lab9.py
docker compose ps
curl.exe -fsS http://localhost:8000/health
curl.exe -fsS http://localhost:8501/_stcore/health
```

The checker should report `0 to fix`. Compose should show the API as
`healthy` and the UI as `running` (shown as `Up` in the standard table).
The API should return HTTP 200 with `"status":"ok"` and a version field. Open
`http://localhost:8501` and submit “I lost my student card” to verify the
UI can reach the API and display a response.

The API Dockerfile's `HEALTHCHECK` polls `127.0.0.1:8000/health` inside the
container. It expects HTTP 200 and uses a 30-second interval, a 3-second
timeout and a 10-second startup grace period for standalone containers.
Compose overrides it with a 10-second interval, a 3-second timeout and five
retries. Compose waits for `service_healthy` before starting the UI.
The UI image has no container healthcheck. Verify it over HTTP.

For persistence, submit feedback through the UI and record its `id`,
`request_id`, `rating` and `created_at` from `GET /v1/feedback` using the
`X-API-Key` header. Run `docker compose down`, then `docker compose up -d --wait`,
using the same Compose project name. Query the saved feedback again
and compare its `id`, `request_id`, `rating` and `created_at`.
Wait for the API to become healthy and query the same record again.
Record the matching fields and keep the admin key out of the evidence.

## Release & Rollback Procedure

1. Use the verified commit on `main` after CI and the deployment checks pass.
2. Build and tag both images from that commit. Publish the pair to the team
   registry if deploying to another host. Record both tags and digests and
   keep the previous known-good pair available.
3. On each deployment host, make the same images available under the image
   references used by Compose. For the local references below, use
   `docker image save` / `docker image load` or pull the registry images and
   tag them locally. Install that host's `.env` and deploy the prebuilt pair.
4. Run the health and UI checks on the target host. Tag the verified release
   commit and push the Git tag.

```powershell
docker build -t study-assistant-api:0.9 .
docker build -f Dockerfile.ui -t study-assistant-ui:0.9 .
docker compose up -d --no-build --pull never --wait
git tag -a v0.9-deploy -m "Lab 9 deployment"
git push origin v0.9-deploy
```

If the release crashes or `/health` fails after startup, capture
`docker compose ps -a` and `docker compose logs --tail 100 api ui`. Confirm
the previous API/UI pair is available and compatible with the current
SQLite schema. Stop writes and take a consistent SQLite backup before a
rollback that could affect the schema.

The `0.8` image references below are examples. Replace them with the
actual previous, verified API/UI image pair available on the deployment
host. Record the selected references in the deployment evidence.

Keep the same Compose project name, environment configuration and
database volume when rolling back.

```yaml
services:
  api:
    image: study-assistant-api:0.8
  ui:
    image: study-assistant-ui:0.8
```

```powershell
docker image inspect study-assistant-api:0.8 study-assistant-ui:0.8 --format '{{.Id}}'

if ($LASTEXITCODE -ne 0) {
    throw 'Previous API/UI images are unavailable. Stop and prepare the verified image pair first.'
}

docker compose -f compose.yaml -f compose.rollback.yaml config --images

docker compose -f compose.yaml -f compose.rollback.yaml up -d --no-build --pull never --wait

docker compose -f compose.yaml -f compose.rollback.yaml ps

curl.exe -fsS http://localhost:8000/health
curl.exe -fsS http://localhost:8501/_stcore/health
```

Recheck chat and saved feedback, then record the restored pair and incident
in the deployment evidence. Keep using the rollback override for subsequent
Compose commands until the corrected release is ready.

## Start without Docker

```text
pip install -r requirements.txt
pip install -e .
uvicorn assistant_api.main:create_app --factory
streamlit run ui/app.py
```

Run Uvicorn and Streamlit in separate terminals. Set the UI's
`ASSISTANT_API_URL` to `http://localhost:8000` in its terminal.

## Common problems

| Symptom | Action |
|---|---|
| UI cannot reach the API | Check `docker compose ps` and `docker compose logs api`. In Compose, the UI must use `http://api:8000`. |
| Answers lack knowledge base content | Check that the API image includes `data/kb/` via `COPY data/ data/`. |
| `/v1/chat` returns 500 | Check API logs and compare local configuration with `.env.example`. |

[Deployment evidence](../worksheets/lab09/deployment_evidence.md) · [H1 failed release](../worksheets/lab09/failed_release.md)
