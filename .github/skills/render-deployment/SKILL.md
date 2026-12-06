---
name: render-deployment
description: Use when configuring CampaignIQ's Render Docker Web Service, CI-gated deployment, or Render setup documentation.
---

# CI and Render Deployment

## Workflow

1. Read the architecture and technology-stack documents. Inspect existing workflows, test commands, Docker configuration, Render Blueprint, and the requested user story.
2. Make pull-request CI run frontend/backend checks and a Docker build without requiring deployment credentials.
3. Use minimal workflow permissions and trusted, maintained action versions; pin versions deliberately according to repository policy.
4. Configure Render to deploy only the designated trusted branch after GitHub Actions checks pass. Do not deploy from pull-request events.
5. Use Render's GitHub integration for deployment authorization; do not create or store a Render token in GitHub Actions or the repository.
6. Keep the Render Blueprint and service configuration free of credentials.
7. Verify workflow and Blueprint syntax plus tests/build locally or through CI as available. After a requested authorized deployment, inspect Render's service health and logs; do not claim success until verified.
8. Document required repository and Render dashboard configuration and report remaining manual setup steps.

## Guardrails

- Never ask the user to paste a deployment token into source code or commit it.
- Never deploy untrusted code or a revision whose required checks failed.
- Do not create or modify cloud resources or perform a deployment unless the user explicitly requested that external action and authorization is available.
- Do not hide failed workflow steps, use overly broad token permissions, or disable security checks to force a green result.
- Confirm current Render plan limits, port behavior, and CI integration rather than relying on assumptions.
