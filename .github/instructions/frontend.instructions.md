---
applyTo: "src/frontend/**/*.ts,src/frontend/**/*.tsx,src/frontend/**/*.css"
---

# Frontend Instructions

- Follow existing React, TypeScript, Vite, styling, and test conventions in the repository.
- Keep form fields aligned with the documented feature contract and backend request schema; do not invent model inputs.
- Use explicit types for API requests and responses. Prefer the same-origin `/api` route in production.
- Provide accessible labels, keyboard-operable controls, and clear required-field and validation messages.
- Represent loading, success, validation, network, and server-error states explicitly.
- Do not place model inference, private credentials, or personal customer data in the browser.
- Add focused tests for behavior changed and run the relevant frontend tests and production build when available.
