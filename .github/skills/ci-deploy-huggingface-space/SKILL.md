---
name: ci-deploy-huggingface-space
description: Use when configuring CampaignIQ GitHub Actions for automated tests and Docker builds, or securely deploying passing changes to its Hugging Face Docker Space.
---

# CI and Hugging Face Space Deployment

## Workflow

1. Read the architecture and technology-stack documents. Inspect existing workflows, test commands, Docker configuration, Space metadata, and the requested user story.
2. Make pull-request CI run frontend/backend checks and a Docker build without requiring deployment credentials.
3. Use minimal workflow permissions and trusted, maintained action versions; pin versions deliberately according to repository policy.
4. Configure deployment only for the designated trusted branch and only after required checks pass. Do not use pull-request events as a deployment trigger.
5. Store the Hugging Face write token in GitHub Actions as `HF_TOKEN` (or the explicitly documented secret name) with the minimum permissions required for the Space.
6. Never expose the token to fork pull requests, echo it, include it in artifacts, pass it to frontend build variables, or bake it into the image.
7. Use a protected GitHub environment for deployment approval where appropriate. Keep repository/Space identifiers as non-secret configuration.
8. Verify workflow syntax and tests/build locally or through CI as available. After a requested authorized deployment, inspect the workflow and Space result; do not claim success until verified.
9. Document required repository configuration and report what still requires a human secret or platform action.

## Guardrails

- Never ask the user to paste a deployment token into source code or commit it.
- Never deploy untrusted code or a revision whose required checks failed.
- Do not create or modify cloud resources or perform a deployment unless the user explicitly requested that external action and authorization is available.
- Do not hide failed workflow steps, use overly broad token permissions, or disable security checks to force a green result.
- Confirm current Hugging Face Space port and deployment behavior rather than relying on assumptions.
