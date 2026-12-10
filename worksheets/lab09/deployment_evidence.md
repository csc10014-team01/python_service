# Lab 9 — deployment evidence

| Item | Evidence (link / screenshot / command output) |
|---|---|
| `docker compose up --build` works on a teammate's laptop | Build, health checks, UI and persistence passed at the new checkout on `LAPTOP-25P3HPT4`. Verification on a different physical machine is not yet confirmed. See Part F. |
| `docker compose ps` shows api healthy | API container is healthy; UI container is running. See C3 verification below. |
| UI answers a question inside containers | The UI answered “I lost my student card” and displayed “Thanks for your feedback!” after submitting Helpful feedback. See C3 verification below. |
| CI green on the last PR | CI passed for commit `10667dc`: [GitHub Actions run](https://github.com/csc10014-team01/python_service/actions/runs/48572447403). |
| image tags used for this release (e.g. 0.9) | `study-assistant-api:0.9`, `study-assistant-ui:0.9` |
| where the secrets live (not in the repo!) | File `.env` ở máy local (đã loại trừ khỏi Git và Docker image qua `.gitignore` và `.dockerignore`; Compose nạp vào API qua `env_file: .env`) |
| (if deployed) public / staging URL | Chưa có URL public/staging được xác nhận. |
| Standalone API container healthy & endpoints verified (C1–C2) | <img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/8abef594-840b-47f1-8349-e5e25b12ecf8" /> <br> <img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/fa54ae55-2302-47d4-b96b-cd24eca99af4" /> |

## Chi tiết Command Output (C1–C2: API Docker Image)

### 1. Build API image (`docker build`)
```text
$ docker build -t study-assistant-api:0.9 .
=> [7/9] COPY data/ data/                                                                         0.1s
=> [8/9] RUN pip install --no-cache-dir --no-deps .                                                9.2s
=> [9/9] RUN useradd --create-home appuser && mkdir -p /data && chown appuser /data                0.6s
=> exporting to image                                                                             59.8s
=> => exporting layers                                                                            51.8s
=> => exporting manifest sha256:2c792249c8f7b07d51451f4dfc945fe5fbebee4eed33230ad37c5e95be7d57c2   0.1s
=> => exporting config sha256:3986adbaa0c36e286a5b062e1fbde7cfa17a5c76c46bb5224b0f7670caf20a83     0.1s
=> => naming to docker.io/library/study-assistant-api:0.9                                          0.0s
=> => unpacking to docker.io/library/study-assistant-api:0.9                                       7.6s
```

### 2. Chạy container độc lập và kiểm tra healthcheck (`docker run` & `docker ps`)
```text
$ docker run --rm -d --name api-c1c2 -p 8000:8000 --env-file .env -e DATABASE_URL=sqlite:////data/assistant.db study-assistant-api:0.9
6df1a8a7f918d66db1f1e9fb0ec24a401032c764ea520dd9f827fac84fcd02f8

$ docker ps
CONTAINER ID   IMAGE                     COMMAND                  CREATED          STATUS                    PORTS                                         NAMES
6df1a8a7f918   study-assistant-api:0.9   "uvicorn assistant_a…"   39 seconds ago   Up 38 seconds (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp   api-c1c2
```

### 3. Kiểm tra endpoint `GET /health`
```text
$ curl.exe -i http://localhost:8000/health
HTTP/1.1 200 OK
content-type: application/json

{"status":"ok","version":"1.0.0"}
```

### 4. Kiểm tra endpoint `POST /v1/chat` (dữ liệu KB đóng gói trong image)
```text
$ curl.exe -i -X POST http://localhost:8000/v1/chat -H "Content-Type: application/json" -d '{\"message\": \"I lost my student card\", \"session_id\": \"lab09-check\"}'
HTTP/1.1 200 OK
content-type: application/json

{"answer":"3 Student card replacement: A lost student card can be replaced at Student Affairs (room I.102). The replacement fee is 50,000 VND and the new card is ready in 3 working days.","intent":"rule","sources":[{"id":"S26#3","title":"3 Student card replacement"}],"degraded":false,"escalate":false,"path":"llm","confidence":0.7,"request_id":"925c1a5b2fb5"}
```

## C3 - Compose and UI image (Nhukei)

Branch: `feat/lab09-c3-nhukei`, based on `main` at `ec1f595`.
The shared Lab09 application lives at the repository root in this repository;
run the following commands there, rather than in `lab09/starter/`.

### Configuration

- `compose.yaml` builds `ui` with `Dockerfile.ui` and tags it
  `study-assistant-ui:0.9`.
- The UI uses `ASSISTANT_API_URL=http://api:8000` and publishes port `8501`.
- `depends_on.api.condition: service_healthy` waits for the API healthcheck
  before starting the UI.
- The API stores SQLite at `sqlite:////data/assistant.db` on the named volume
  `assistant-data`, which is retained by `docker compose down`.
- Reviewed `Dockerfile.ui`: Python 3.12 slim, dependencies installed before
  copying `ui/`, non-root `appuser`, Streamlit on `0.0.0.0:8501`.
  `requirements-ui.txt` already supplies Streamlit and httpx; no change needed.
  The UI communicates over HTTP and does not need the backend package or keys.

### Verification on the development host (2026-12-10)

```text
$ .\.venv\Scripts\python.exe scripts/check_lab9.py
19 OK, 0 to fix

$ .\.venv\Scripts\python.exe -m pytest -q tests/test_ui.py tests/test_api.py tests/test_db.py
32 passed, 1 warning
```

An additional host smoke check used Streamlit `AppTest` against a running API
and a temporary SQLite database. Selecting **I lost my student card** displayed
the replacement instructions; pressing **Helpful** stored a rating of `1`,
which the authenticated admin endpoint returned. The same feedback remained
after stopping the API and starting a new app against the same database file.
This checks the UI/API flow on the host; it does not prove Docker networking
or named-volume persistence.

### Docker verification results (2026-12-10)

#### 1. Build, startup and health checks

Commands executed from the repository root:

```powershell
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
Invoke-RestMethod http://localhost:8000/health
(Invoke-WebRequest -UseBasicParsing http://localhost:8501/_stcore/health).StatusCode
```

Both images built successfully:

- `study-assistant-api:0.9`
- `study-assistant-ui:0.9`

Compose created the application network and the named volume
`python_service_assistant-data`. The API container was healthy,
and the UI container was running.

The API health endpoint returned:

```text
status version
------ -------
ok     1.0.0
```

The Streamlit health endpoint returned:

```text
200
```

![Compose startup and health checks](../../docs/lab09/evidence/c3-compose-health.png)

#### 2. UI answer and feedback submission

The UI was opened at `http://localhost:8501`. Selecting
“I lost my student card” returned student card replacement
instructions with source `S26#3`.

After clicking Helpful, the UI displayed:
“Thanks for your feedback!”

![UI answer and feedback confirmation](../../docs/lab09/evidence/c3-ui-feedback.png)

#### 3. Feedback persistence after Compose down/up

The saved feedback was read through the authenticated
`GET /v1/feedback` endpoint. Containers were then removed
and recreated using:

```powershell
docker compose down
docker compose up -d --wait
docker compose ps
```

The named volume was retained; `down -v` was not used.

![Compose container recreation](../../docs/lab09/evidence/c3-compose-restart.png)

After startup, feedback was queried again and compared by
`id`, `request_id` and `rating`.

| Field | Before down/up | After down/up |
|---|---|---|
| id | 2 | 2 |
| request_id | `57cbe7abc21d` | `57cbe7abc21d` |
| rating | 1 | 1 |
| created_at | `2026-12-10T12:39:24.282463` | `2026-12-10T12:39:24.282463` |

The comparison returned exactly one matching record. The feedback
remained available after the containers were recreated, confirming
persistence across Compose down/up with the named volume retained.

![Feedback retained after container recreation](../../docs/lab09/evidence/c3-feedback-persistence.png)

## Part F — Xác minh triển khai từ fresh clone

### Environment

Verification date: 2026-12-10.

| Item | Recorded value |
|---|---|
| Machine | `LAPTOP-25P3HPT4` |
| Checkout directory | `C:\Users\ASUS\python-service-cmai-check` |
| Branch | `feat/lab09-deploy-cmai` |
| Verified commit | `10667dcb9a06f215d47d3a6cfd88a6184f7818c2` |
| Docker Client / Engine | `29.4.3` |
| Docker Desktop | `4.74.0` |
| Docker Compose | `v5.1.4` |
| WSL default version | `2` |
| Compose project | `lab09-cmai-check` |
| API image | `study-assistant-api:0.9` |
| UI image | `study-assistant-ui:0.9` |

Docker Client connected successfully to the Linux Docker Engine.

This run verifies deployment from the new checkout on the machine
identified above. Verification on a different physical machine has
not yet been confirmed by the collected evidence.

![Environment and verified commit](../../docs/lab09/evidence/part-f/environment.png)

### Build, startup and health checks

Commands used:

```powershell
docker compose -p lab09-cmai-check config --quiet
docker compose -p lab09-cmai-check up -d --build --wait
docker compose -p lab09-cmai-check ps
Invoke-RestMethod http://localhost:8000/health
(Invoke-WebRequest -UseBasicParsing http://localhost:8501/_stcore/health).StatusCode
```

Both API and UI images built successfully. Compose showed the API
container as healthy and the UI container as running.

The API health endpoint returned:

```text
status version
------ -------
ok     1.0.0
```

The Streamlit health endpoint returned HTTP 200.

![Build, startup and health checks](../../docs/lab09/evidence/part-f/compose-health.png)

### UI and feedback submission

The UI was opened at `http://localhost:8501`. The question
“I lost my student card” returned student card replacement
instructions with source `S26#3`.

After clicking Helpful, the UI displayed:
“Thanks for your feedback!”

![UI answer and feedback confirmation](../../docs/lab09/evidence/part-f/ui-feedback.png)

### Feedback persistence after container recreation

The saved feedback was read through the authenticated
`GET /v1/feedback` endpoint before recreating the containers.
The admin key was not included in the evidence.

Containers were removed and recreated using:

```powershell
docker compose -p lab09-cmai-check down
docker compose -p lab09-cmai-check up -d --wait
docker compose -p lab09-cmai-check ps
```

The same Compose project was used throughout. `down -v` was not
used, so the named database volume was retained.

The API became healthy and the UI was running after recreation.

![Container removal and recreation](../../docs/lab09/evidence/part-f/compose-restart.png)

The feedback was queried again and compared with the saved record:

| Field | Before down/up | After down/up |
|---|---|---|
| id | 1 | 1 |
| request_id | `a8bfc7f58d43` | `a8bfc7f58d43` |
| rating | 1 | 1 |
| created_at | `2026-12-10T15:13:12.291703` | `2026-12-10T15:13:12.291703` |

Exactly one matching record was found. All four fields remained
unchanged, confirming that the feedback survived container
recreation with the named volume retained.

![Feedback before and after recreation](../../docs/lab09/evidence/part-f/feedback-persistence.png)

### CI evidence

CI passed for the verified commit `10667dc`.

[Open the successful GitHub Actions run](https://github.com/csc10014-team01/python_service/actions/runs/48572447403)

### Earlier blocked attempt

The earlier attempt at `D:\2 - GitHub\python_service` reported
`19 OK, 0 to fix` after installing PyYAML, but Docker CLI was
unavailable and container checks could not run.

The successful Docker results documented above belong to the
subsequent checkout at `C:\Users\ASUS\python-service-cmai-check`.

### Remaining scope

- Verification on a different physical machine remains unconfirmed.
- No public staging deployment is recorded; staging is a bonus.