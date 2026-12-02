---
name: build-and-test-docker-app
description: Use when creating or changing CampaignIQ's Docker build, combining the production React bundle with FastAPI, or locally smoke-testing the complete container.
---

# Build and Test the CampaignIQ Docker Application

## Workflow

1. Inspect the repository structure, frontend build scripts, backend dependencies, model artifact location, and Hugging Face Space configuration. Do not assume planned files already exist.
2. Use a multi-stage build when appropriate: build the frontend in a Node stage and copy its production assets into the Python runtime image.
3. Install only runtime dependencies in the final image. Exclude local environments, caches, development dependencies, unnecessary training datasets, and secrets.
4. Ensure FastAPI serves the static frontend and API on the same origin, with API routes taking precedence over the frontend fallback.
5. Bind the server to `0.0.0.0` and use the Space's configured port (commonly `7860`, but verify current Space settings).
6. Build the image locally if Docker is available. Start it and verify the frontend root, `/api/health`, and a synthetic valid/invalid prediction request.
7. Confirm no dependency on files outside the image and inspect failures rather than masking them.
8. Update setup/deployment documentation and report exact build and smoke-test results.

## Guardrails

- Do not place tokens or private configuration in Docker build arguments, image layers, or frontend assets.
- Do not include real customer data or unnecessary datasets in the runtime image.
- Do not claim the image or deployment was tested when Docker or required artifacts were unavailable.
- Avoid unrelated base-image, dependency, or application refactors.
