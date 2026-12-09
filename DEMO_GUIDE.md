# Individual live demonstration guide (5–7 minutes)

1. **0:00–0:45 — Context.** State your actual contribution. Define IaC and explain why the repository keeps app, deployment and pipeline together.
2. **0:45–1:45 — Pipeline.** Open the real GitHub Actions workflow. Explain push trigger, checkout, Python setup, syntax check, tests, deploy and health check. Point to `python deploy.py` in the deploy step.
3. **1:45–3:15 — Failure gate.** Change `1850` to `1851` in the first test, commit and push live. Open the new workflow run. Show Test failing and Deploy not running. Explain that the job stops at the failed test.
4. **3:15–5:00 — Recovery.** Restore `1850`, commit and push live. Follow the new run through a passing Test, Deploy and health check.
5. **5:00–6:30 — IaC and Q&A.** Explain prerequisites, generated config, health check, repeat run behaviour, port collision and the temporary nature of a GitHub-hosted runner. Answer questions using your real contribution and commits.

Prepare your repository and screen sharing before the scheduled slot. The failure and recovery pushes must be genuine and performed live. Do not claim someone else's commits. Keep the actual commit IDs and workflow run URLs for discussion.
