# Lab 9 — deployment evidence

| Item | Evidence (link / screenshot / command output) |
|---|---|
| `docker compose up --build` works on a teammate's laptop | |
| `docker compose ps` shows api healthy | `api-c1c2` (`study-assistant-api:0.9`): `Up 38 seconds (healthy)` on port `8000`; `GET /health` -> `{"status":"ok","version":"1.0.0"}` (chi tiết output bên dưới) |
| UI answers a question inside containers | |
| CI green on the last PR | |
| image tags used for this release (e.g. 0.9) | `study-assistant-api:0.9` |
| where the secrets live (not in the repo!) | File `.env` ở máy local (đã loại trừ khỏi Git và Docker image qua `.gitignore` và `.dockerignore`, nạp vào container bằng `--env-file .env`) |
| (if deployed) public / staging URL | |

## Chi tiết Command Output (C1–C2: API Docker Image)

* **`docker ps`:**
```text
CONTAINER ID   IMAGE                     COMMAND                  CREATED          STATUS                    PORTS                                         NAMES
6df1a8a7f918   study-assistant-api:0.9   "uvicorn assistant_a…"   39 seconds ago   Up 38 seconds (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp   api-c1c2