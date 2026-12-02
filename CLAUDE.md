# Working in this repository

This project finds UK businesses with weak or missing websites and builds website demos to pitch them.
The workflow is the repository-local skill at `.claude/skills/website-rebuilder/SKILL.md`. Follow it.

- First command in a new session: `bash scripts/setup.sh` (pinned packages, reuses the pre-installed Chromium).
- Real prospect data goes in `prospects/` only. It is git-ignored. Never commit it, and never commit credentials.
- Never invent business facts. Never publish, deploy or contact a business without the user's approval.
- `examples/brackenfold-roofing/` is a fictional business used as the end-to-end test.
- Work on a feature branch, not `main`.
- Every finished build is delivered as a Netlify-ready zip: `bash scripts/netlify_zip.sh <site_dir> <out.zip>`, after the checks pass. Send the zip to the user. Do not deploy it yourself.

Run the end-to-end test: `bash scripts/test_example.sh`
