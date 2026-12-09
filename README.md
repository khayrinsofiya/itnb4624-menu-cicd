# ITNB4624 Campus Menu: Python IaC and CI/CD

This project folder contains a small menu web app, a Python deployment script, automated tests and a GitHub Actions workflow. It is designed for the ITNB4624 group assignment and individual project demonstration. The code is included in the ZIP; a real GitHub repository must still be created by the group.

**On Windows:** extract the ZIP, open the project folder and double-click `start_windows.bat`. The launcher starts the app and opens the correct browser address. The default port is 8765; if it is occupied, the script chooses another one. See `OPEN_ME_FIRST.txt` for the two-minute walkthrough.

![Campus Menu desktop preview](PREVIEW.png)

Start with `ITNB4624_Complete_Explanation_EN_BM.pdf` for a bilingual explanation of the whole project. `COMPLETE_USER_GUIDE.md` gives a longer English walkthrough, `ITNB4624_Group_Assignment_Report.docx` is the written submission draft, `RUBRIC_EVIDENCE.md` maps the criteria to evidence, and `ITNB4624_Individual_Demo_Slides.pptx` with `DEMO_GUIDE.md` supports the individual presentation.

## Requirements

- Python 3.10 or newer, installed and available as `python3` (or `python` on Windows).
- Linux, macOS, or Windows PowerShell. GitHub Actions uses Ubuntu.
- A free GitHub repository for the pipeline. No paid cloud service, root access or third-party Python package is needed. `requirements.txt` records that the standard library is sufficient.

The installed Python interpreter is the sole prerequisite: a script cannot install its own interpreter before it starts. No `apt` or `pip` operation is needed, so deployment works without elevated privileges.

## Start from the downloaded ZIP

Extract `ITNB4624_Coursework_Package.zip`, open a terminal, and enter its `itnb4624-menu-devops` folder. On Linux or macOS, for example:

```bash
unzip ~/Downloads/ITNB4624_Coursework_Package.zip -d ~/itnb4624-work
cd ~/itnb4624-work/itnb4624-menu-devops
```

The bilingual PDF has separate installation and extraction instructions for Windows with WSL, macOS and Ubuntu. Native Windows PowerShell also works with this version of `deploy.py`. You can run the app before creating a GitHub repository.

## Run locally

```bash
python3 -m unittest discover -s tests -v
python3 deploy.py
python3 deploy.py  # safe repeat: reports "Already running"
curl http://127.0.0.1:8765/health
curl http://127.0.0.1:8765/api/menu
curl -H 'Content-Type: application/json' -d '{"items":[1,3]}' http://127.0.0.1:8765/api/orders
```

Open the URL printed by `deploy.py` to view the menu. It normally uses `http://127.0.0.1:8765/`; if that port is occupied, it automatically chooses an available port from 8766–8785. Add items, adjust quantities and place a sample order to see the calculated total. Stop the local service with `kill "$(cat .runtime/app.pid)"` on Linux/macOS. Runtime files and logs live under `.runtime/` and are excluded from Git.

In **Windows PowerShell**, you can also choose a specific port yourself:

```powershell
$env:MENU_APP_PORT = '8766'
python3 deploy.py
```

Open the URL printed by the script, `http://127.0.0.1:8766/` for this explicit example. PowerShell's `curl` is an alias for `Invoke-WebRequest`; to inspect the API response, use `curl.exe http://127.0.0.1:8766/health`. Always use the exact URL printed by deploy.

## Provisioning design

`deploy.py` checks the Python version and source files, validates the chosen port, creates `.runtime/`, writes the desired configuration only when it changes, starts the app, and waits for a health check. A repeat run detects the healthy app and avoids a duplicate process. If the default port is occupied, it selects another port; an explicitly requested occupied port returns a clear error. The application binds to localhost, so the deployment is for a lab machine or GitHub runner, not a public production host. A production host would require a persistent runner or server plus service supervision and network controls.

## CI/CD flow

Every push triggers `.github/workflows/ci-cd.yml`: checkout → Python setup → syntax check → unit/integration tests → `python deploy.py` → health check. GitHub Actions stops the job after a failed test, so deployment cannot run. `workflow_dispatch` also permits a manual live trigger. GitHub-hosted runners are temporary: the deploy step proves the script works in the pipeline, but its web server ends when the job ends.

For the required failure demonstration, temporarily change the expected total in `tests/test_menu.py` from `1850` to `1851`, commit and push it, and show the failed Test step and skipped Deploy step. Revert that one change, commit and push again, and show the successful run. The assessor requires a live run; screenshots or a prerecorded video do not replace it.

## Group evidence and submission

Each member should make genuine commits under their own GitHub account. A practical division is application and tests, IaC and error handling, pipeline and integration, and documentation and review. Each member must understand the whole project and explain their own work. Do not invent commit authors or Git history. Add the actual repository URL and names to the report before submission. Submit through Turnitin as required by the course document and check the stated 20% similarity limit. The group assignment is listed for 27 November 2026 and the final demonstration for 11 December 2026; confirm the exact upload slot in the course portal.
