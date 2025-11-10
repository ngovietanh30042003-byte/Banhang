# Project workspace

This workspace includes a Python virtual environment in `.venv`.

Activation (Windows PowerShell):

```powershell
# Activate the venv in PowerShell
.\.venv\Scripts\Activate.ps1
```

Activation (Windows Command Prompt):

```cmd
.\.venv\Scripts\activate.bat
```

Activation (Git Bash / WSL / macOS / Linux):

```bash
source .venv/bin/activate
```

Install dependencies once activated:

```powershell
pip install -r requirements.txt
```

Notes:
- The `.venv` folder is ignored via `.gitignore`.
- VS Code settings are configured to prefer the interpreter inside `.venv`.
