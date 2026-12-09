# Lab 9 — deployment evidence

| Item | Evidence (link / screenshot / command output) |
|---|---|
| `docker compose up --build` works on a teammate's laptop | |
| `docker compose ps` shows api healthy | |
| UI answers a question inside containers | |
| CI green on the last PR | |
| image tags used for this release (e.g. 0.9) | `study-assistant-api:0.9` |
| where the secrets live (not in the repo!) | File `.env` ở máy local (đã loại trừ khỏi Git và Docker image qua `.gitignore` và `.dockerignore`; truyền vào container qua `--env-file .env`) |
| (if deployed) public / staging URL | |
| Standalone API container healthy & endpoints verified (C1–C2) | <img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/8abef594-840b-47f1-8349-e5e25b12ecf8" />
 <br> <img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/fa54ae55-2302-47d4-b96b-cd24eca99af4" />
 |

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
