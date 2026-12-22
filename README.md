# Assignment Submission Portal — Containerised CI/CD (CSC418 DevOps Lab Final)

Student: **Obaid ur Rehman** (`FA23-BSE-055`)  
Course: **CSC418 DevOps** — COMSATS University Islamabad, Attock Campus  
Teacher: **Mr. Muhammad Kamram**

This repository contains the Flask Assignment Submission Portal containerised with **Docker** and **Docker Compose**, with an automated **Jenkins CI/CD pipeline** that builds, tests inside containers, pushes to Docker Hub, deploys locally with a named volume, and verifies container health.

---

## Configuration (Environment Variables)

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATA_DIR` | `data` (`/data` in Docker) | Directory containing `submissions.json` |
| `PORT` | `5000` | Port Flask binds to on `0.0.0.0` |
| `FLASK_DEBUG` | `false` | Enables Flask debug mode only when set to `true` |

Health endpoint: `GET /health` → returns HTTP `200` with `{"status": "ok", "data_file": "..."}`.

---

## Method 1: Dockerfile (`docker build` / `docker run`)

```powershell
# Build the image
docker build -t assignment-portal:local .

# Run the portal with a named volume for persistence
docker run -d --name assignment-portal `
  -p 5000:5000 `
  -e DATA_DIR=/data `
  -e PORT=5000 `
  -v fa23-bse-055-portal-data:/data `
  assignment-portal:local

# Run the automated tests inside a temporary container (isolated storage)
docker run --rm -e DATA_DIR=/tmp/test-data assignment-portal:local `
  pytest -v --basetemp=/tmp/pytest_tmp

# Prove persistence
# 1. Open http://localhost:5000 and save a submission
# 2. Remove the container:
docker rm -f assignment-portal
# 3. Start a new container using the same image and named volume:
docker run -d --name assignment-portal -p 5000:5000 -v fa23-bse-055-portal-data:/data assignment-portal:local
# 4. Reload http://localhost:5000 — the saved submission is still listed.
```

---

## Method 2: Docker Compose (`compose.yaml`)

```powershell
# Start the portal (builds from Dockerfile if needed)
docker compose -f compose.yaml up -d --build portal

# Run the automated tests inside the Compose test service
docker compose -f compose.yaml run --rm tests

# Prove persistence across down / up
docker compose -f compose.yaml down
docker compose -f compose.yaml up -d portal
```

> **Note:** `docker compose down` stops and removes containers and networks, but **preserves** the named volume (`fa23-bse-055-portal-data`).  
> `docker compose down -v` **also deletes** the named volume and permanently removes all saved submissions.

Inspect the named volume:

```powershell
docker volume ls
docker volume inspect fa23-bse-055-portal-data
```

---

## Jenkins Controller & Agent Setup (`docker-compose.yml`)

The Jenkins Controller and Agent run separately using `docker-compose.yml`. The Agent image (`Dockerfile.agent`) includes the Docker CLI, Compose plugin, and mounts `/var/run/docker.sock` so the pipeline can run Docker builds, containerised tests, Docker Hub pushes, and Compose deployments.

```powershell
# Start controller
docker compose -f docker-compose.yml up -d controller

# Build and start agent (requires JENKINS_SECRET)
$env:JENKINS_SECRET="<secret-from-jenkins-node-page>"
docker compose -f docker-compose.yml --profile agent up -d --build agent
```

---

## Jenkins Pipeline Stages (`Jenkinsfile`)

1. **Checkout** — Checks out source from GitHub and tags image with `<short-sha>-<build-number>`.
2. **Docker Check** — Prints `docker version` and `docker compose version`.
3. **Build** — Builds the portal image from `Dockerfile`.
4. **Test with Docker** — Runs `pytest` inside a container from the built image (`DATA_DIR=/tmp/test-data`), copies JUnit XML out, and removes the temporary container.
5. **Test with Compose** — Runs the same tests via the `tests` service in `compose.yaml`, copies JUnit XML out, and removes the temporary container.
6. **Push to Docker Hub** *(Bonus 1)* — Logs in using Jenkins credential `dockerhub-creds` (`--password-stdin`, never printed), tags with commit SHA and `latest`, pushes, and logs out.  
   Image URL: https://hub.docker.com/r/malik365/assignment-portal/tags
7. **Deploy** — Runs `docker compose -f compose.yaml up -d --no-build portal` attached to `fa23-bse-055-portal-data`.
8. **Health Check** *(Bonus 2)* — Waits for container health status `healthy` and verifies HTTP `200` on `GET /health`; fails the build if unhealthy.
9. **Post Actions** — Always publishes JUnit reports (`reports/*.xml`) and removes temporary test containers.
