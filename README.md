# ITNB4624 Campus Menu: Python IaC and CI/CD (NURKHAYRIN SOFIYA BINTI MOHD FADZHIL)


## Requirements

- Python 3.10 or newer, installed and available as `python3` (or `python` on Windows).
- Linux, macOS, or Windows PowerShell. GitHub Actions uses Ubuntu.
- A free GitHub repository for the pipeline. No paid cloud service, root access or third-party Python package is needed. `requirements.txt` records that the standard library is sufficient.

The installed Python interpreter is the sole prerequisite: a script cannot install its own interpreter before it starts. No `apt` or `pip` operation is needed, so deployment works without elevated privileges.


## Run locally

```bash
python -m unittest discover -s tests -v
python deploy.py
```

Open the URL printed by `deploy.py` to view the menu. It normally uses `http://127.0.0.1:8765/`; if that port is occupied, it automatically chooses an available port from 8766–8785. Add items, adjust quantities and place a sample order to see the calculated total. Stop the local service with `kill "$(cat .runtime/app.pid)"` on Linux/macOS. Runtime files and logs live under `.runtime/` and are excluded from Git.





