# Deploy CampaignIQ to Render

CampaignIQ runs as one Docker-based Render Web Service. The existing
multi-stage image builds the React frontend and serves it with FastAPI, so no
separate frontend service or API CORS configuration is needed.

## 1. Prepare the repository

1. Merge the deployment-ready changes into the GitHub repository's `main`
   branch. GitHub Actions runs the backend/model tests, frontend checks, and
   Docker build on pull requests and pushes to `main`.
2. Confirm the latest `main` checks have passed before connecting Render.
3. Keep the GitHub repository public or authorize Render to access it through
   the GitHub integration. No application secrets or deployment tokens are
   required by CampaignIQ.

## 2. Create the Render Web Service

1. Sign in at [Render](https://dashboard.render.com/) using the GitHub account
   that can access the repository.
2. Choose **New → Blueprint** and connect `khaleda-islam/campaign-IQ`.
3. Select the `main` branch and let Render read the repository's `render.yaml`.
4. Review the proposed `campaigniq` Docker Web Service and apply the Blueprint.
   The file selects the Free plan, the repository Dockerfile, `/api/health` as
   the health check, and deploys after CI checks pass.
5. If creating the Web Service manually instead, use the same settings shown
   in `render.yaml`; do not set a separate build or start command.
6. Leave `PORT` unset in the Render environment. Render provides `PORT`
   (default `10000`) for the service; the Dockerfile binds Uvicorn to that
   variable and falls back to `7860` for local runs.
7. Create the service and inspect the first deployment's build and runtime
   logs.

## 3. Require CI checks before auto-deploy

The Blueprint sets `autoDeployTrigger: checksPass`, which tells Render to wait
for GitHub Actions checks before deploying commits from `main`. If you create
the service manually, choose **After CI Checks Pass** in **Settings → Build &
Deploy → Auto-Deploy**. Pull requests do not deploy.

The GitHub Actions workflow itself has read-only repository permissions and
does not receive Render credentials. Deployment authorization is managed by
the Render-GitHub connection. Confirm the selected service branch is `main`,
the workflow runs on that branch, and all required checks are green before
relying on automatic deploys.

## 4. Verify the public service

After Render reports the service as **Live**:

1. Open its `https://<service-name>.onrender.com` URL and confirm the CampaignIQ
   page loads.
2. Open `/api/health` on that same URL and verify the JSON response reports
   `status: "ok"` and `readiness: "ready"`.
3. Submit the synthetic example from the [Quick Start User Guide](Quick-Start-User-Guide.md).
4. Submit an invalid value and confirm the API rejects it with HTTP 422.
5. Record the resulting public URL in the project README only after these
   checks pass.

If a deploy fails, inspect the service's **Events** and **Logs** pages. For a
local check that emulates Render's port, build the image and run:

```powershell
docker build -t campaigniq:local .
powershell -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\smoke-docker.ps1 `
  -Image campaigniq:local `
  -Port 17860 `
  -ContainerPort 10000
```

The script maps host port `17860` to container port `10000` and verifies the
frontend, health endpoint, a valid prediction, and a rejected invalid request.

## Free-plan notes

Render's Free web services provide 0.1 CPU and 512 MB RAM, spin down after
15 minutes without inbound traffic, and may take about a minute to wake on the
next request. Free instance time is limited to 750 hours per workspace each
calendar month. They are intended for hobby and evaluation projects rather
than production workloads. Check Render's [current free-service limits](https://render.com/docs/free)
and account usage before deployment; limits and plan availability can change.
CampaignIQ's bundled model and Python runtime should be monitored against the
free service's memory limit.

## Official Render references

- [Deploy a web service](https://render.com/docs/web-services)
- [Docker on Render](https://render.com/docs/docker)
- [Port binding](https://render.com/docs/web-services#port-binding)
- [Deploy after CI checks pass](https://render.com/docs/deploys#integrating-with-ci)
- [Free service limitations](https://render.com/docs/free)
