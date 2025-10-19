# pyalex installed

A Python virtual environment `.venv` was created in this workspace and `pyalex` (v0.18) was installed.

How to activate and use:

PowerShell (Windows):

```powershell
# activate the venv
.\.venv\Scripts\Activate.ps1

# run Python
python -c "import pyalex; print(pyalex.__version__)"
```

Command Prompt (cmd.exe):

```cmd
.venv\Scripts\activate.bat
python -c "import pyalex; print(pyalex.__version__)"
```

If PowerShell blocks activation due to execution policy, you can run the venv python directly:

```powershell
.venv\Scripts\python.exe -c "import pyalex; print(pyalex.__version__)"
```

Files created:
- `.venv/` (virtual environment)
- `requirements.txt` (frozen packages)

