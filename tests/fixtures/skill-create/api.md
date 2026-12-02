# Synthetic documented API

- POST /jobs with JSON {"input_id": "..."}; 202 returns {"job_id": "..."}. The server owns execution; idempotency is not guaranteed.
- GET /jobs/{job_id} returns status and optional artifact_id.
- 401 means unauthorized; 429 means retry later. Provider auth is injected by the caller.
- No API host is supplied. Use a mock only.
