# Runbook — Study Assistant

## Lab09 setup status

Run every command below from the repository root (`python_service/`).
These are operating instructions for the completed C1-C4 tasks. The setup commit
only provides the templates: complete C1/C2 in `Dockerfile`, C3 in `compose.yaml`
and C4 in the existing root `.github/workflows/ci.yml` before deployment.
See [Lab09 setup and handoff](lab09/setup.md) for the initial verification status.

## Start (local, with Docker)
```
if [ ! -e .env ]; then cp .env.example .env; fi
# Edit local values, including API_ADMIN_KEY; never commit .env.
docker compose up --build     # UI http://localhost:8501, API http://localhost:8000/docs
docker compose logs -f api    # follow API logs
docker compose down           # stop (the database volume is kept)
```

## Start (without Docker)
```
pip install -r requirements.txt && pip install -e .
uvicorn assistant_api.main:create_app --factory       # terminal 1
streamlit run ui/app.py                               # terminal 2
```

## Health
| Check | Command | Healthy |
|---|---|---|
| API alive | `curl localhost:8000/health` | `{"status":"ok"}` |
| Containers | `docker compose ps` | `api` is `healthy`, `ui` is `running` |

## Common problems
| Symptom | Likely cause | Action |
|---|---|---|
| UI says backend not reachable | API container not healthy, or wrong `ASSISTANT_API_URL` | `docker compose ps`, `docker compose logs api` |
| every answer "I don't know" | knowledge base not in the image | check `data/kb/` is copied (`COPY data/ data/`) |
| 500 on `/v1/chat` | bad `.env` value | `docker compose logs api`; compare with `.env.example` |

## Release and rollback
1. Merge to `main` only when CI is green.
2. After team verification, tag the release: `git tag -a v0.9-deploy -m "Lab 9 deployment" && git push origin v0.9-deploy`.
3. Build images with the tag: `docker build -t study-assistant-api:0.9 .`
4. **Rollback:** select a previously built and verified API/UI image pair in Compose and run `docker compose up -d --no-build`. Record the actual tags in the deployment evidence; do not assume an older image already exists. Alternatively, `git revert` the bad commit, let CI verify it, then rebuild and deploy.

The Compose database volume at `/data` is separate from the local `assistant.db`.
`docker compose down` keeps it; `docker compose down -v` deletes it.
Do not delete the volume when checking that feedback survives a restart.

Deployment evidence: `lab09/worksheets/deployment_evidence.md`.
H1 failed release: `lab09/worksheets/failed_release.md`.

## Secrets
- `.env` on the machine that runs the service; GitHub **Actions secrets** for CI.
- Never in the image, the repository, logs or screenshots.
