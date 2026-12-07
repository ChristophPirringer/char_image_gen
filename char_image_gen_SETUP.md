# Character Image Generator — Setup Guide

This guide documents how to set up and run the `char_image_gen` project on Windows using VS Code and PowerShell.

It covers:

- one-time installation and project setup;
- what to do whenever you start a new development session;
- how to run the current layout-guide script;
- how to save and push work to GitHub;
- fixes for common setup problems.

The project is being developed incrementally. Some folders are currently empty, and not every planned feature is implemented yet.

---

## 1. Project overview

The project is a Python tool for generating **128 × 128 front-facing, upper-torso pixel-art portraits** by assembling reusable graphical components.

The intended design is:

- characters are assembled from separate layers and assets;
- facial traits can be selected independently, so family members can share inherited features;
- natural, acquired and cultural markings are separate features;
- clothing is composed from compatible garment layers;
- accessories use equipment slots and conflict rules;
- the initial race scope is the seven D&D 3.5 Player's Handbook core races: human, dwarf, elf, gnome, half-elf, half-orc and halfling;
- the architecture should allow additional ancestries to be added later;
- Python and Pillow assemble portraits; AI may help create individual reusable assets, but it does not generate complete portraits at runtime.

### Main tools

| Tool | Purpose |
|---|---|
| Python | Character-generation logic |
| VS Code | Code editor and integrated terminal |
| Pillow | Image creation, processing and composition |
| Pixelorama | Creating, inspecting and editing pixel-art assets |
| Git and GitHub | Version control and remote backup |

---

## 2. One-time setup

These steps are normally needed only once per computer.

### 2.1 Install Python

Install Python 3.13.x for Windows. The Python launcher (`py`) is useful for creating virtual environments.

Verify the installation in a PowerShell terminal:

```powershell
py --version
python --version
```

The development environment used when this guide was written has Python 3.13.8.

### 2.2 Install Git

Install Git for Windows:

https://git-scm.com/downloads/win

Verify:

```powershell
git --version
```

Configure the identity used in commit history (use your own name and GitHub-associated email):

```powershell
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

You only need to configure this once per computer. Check the settings with:

```powershell
git config --global --list
```

### 2.3 Install VS Code and its Python extension

Install Visual Studio Code:

https://code.visualstudio.com/

In VS Code, open Extensions (`Ctrl+Shift+X`) and install Microsoft's **Python** extension.

### 2.4 Install Pixelorama

Download the Windows 64-bit installer from the official releases page:

https://github.com/Orama-Interactive/Pixelorama/releases

On the latest stable release, expand **Assets** and choose the Windows 64-bit installer. Do not download the source-code archive; the installer is the ready-to-run application.

Pixelorama is used to create and inspect assets. Python does not need Pixelorama to run the image-generation scripts.

### 2.5 Get the project

If the project is already on this computer, use the existing `char_image_gen` folder and skip cloning.

For a new computer, clone the GitHub repository. Replace the placeholder with your GitHub username:

```powershell
cd $HOME\Downloads
git clone https://github.com/YOUR_GITHUB_USERNAME/char_image_gen.git
cd char_image_gen
```

Open the project root folder in VS Code:

```powershell
code .
```

If the `code` command is not available, use **File → Open Folder** in VS Code and select `char_image_gen`.

### 2.6 Create the virtual environment

Run this from the project root (the folder containing `.gitignore` and `README.md`):

```powershell
py -m venv .venv
```

This creates a project-specific Python environment in `.venv`. Do not add `.venv` to Git; it should remain excluded by `.gitignore`.

### 2.7 Activate the virtual environment in PowerShell

Run:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the script with an execution-policy error, allow scripts **only for the current terminal process**:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

If prompted, enter `Y`. Then activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

This is a temporary setting for that PowerShell process. It is not a permanent system-wide policy change. If a new terminal blocks activation again, repeat the process-scoped command in that terminal.

When activated, the terminal prompt should begin with `(.venv)`, for example:

```text
(.venv) PS C:\Users\YourName\Downloads\char_image_gen>
```

### 2.8 Install project dependencies

With `(.venv)` active, install Pillow into that environment:

```powershell
python -m pip install Pillow==13.0.0
```

Use `python -m pip` rather than plain `pip`. This makes sure the package is installed into the same Python environment that runs the project.

Verify Pillow:

```powershell
python -c "from PIL import Image, ImageDraw; print(Image.__version__)"
```

Expected version for the current project setup:

```text
13.0.0
```

### 2.9 Select the VS Code Python interpreter

In VS Code:

1. Press `Ctrl+Shift+P`.
2. Run **Python: Select Interpreter**.
3. Select the interpreter inside this project's `.venv` folder. Its path should end with:

   ```text
   char_image_gen\.venv\Scripts\python.exe
   ```

This helps VS Code use the same environment as the integrated terminal.

### 2.10 Verify the environment

With the virtual environment active, run:

```powershell
python --version
python -m pip --version
python -c "import sys; print(sys.executable)"
python -c "from PIL import Image; print(Image.__version__)"
```

The Python executable path should point inside `char_image_gen\.venv\Scripts\python.exe`.

---

## 3. Every time you start working

You do **not** need to reinstall Python, Git, Pillow or Pixelorama each time.

### 3.1 Open the project

Open VS Code and open the `char_image_gen` project folder.

### 3.2 Open a new terminal

In VS Code, choose **Terminal → New Terminal**.

Make sure the terminal is at the project root. Check with:

```powershell
Get-Location
```

The path should end in `char_image_gen`.

If it does not, change to the project folder. For example:

```powershell
cd C:\Users\YourName\Downloads\char_image_gen
```

Use your actual Windows user-folder name in the path.

### 3.3 Activate the virtual environment

Each new PowerShell terminal needs its own activation:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks it, run this in the same terminal first:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then run the activation command again.

Check that `(.venv)` appears at the start of the terminal prompt.

### 3.4 Check Git before editing

Run:

```powershell
git status
```

This shows changed, new and deleted files. It is a useful habit to check this at the beginning and end of a work session.

---

## 4. Run the current layout-guide generator

The first Python script creates a 128 × 128 transparent PNG with approximate anatomical regions and facial alignment guides.

From the project root, with `(.venv)` active, run:

```powershell
python .\src\portrait_engine\create_layout_guide.py
```

Expected terminal output:

```text
Portrait layout guide created successfully!
Location: ...\assets\guides\portrait_layout_guide.png
Dimensions: 128 x 128
```

The generated image should be saved here:

```text
assets\guides\portrait_layout_guide.png
```

Check that it exists:

```powershell
Test-Path .\assets\guides\portrait_layout_guide.png
```

Expected result:

```text
True
```

Open the PNG in Pixelorama or another image viewer to inspect it. The guide is a reference image only; it should not be included in a finished character portrait.

### Open the editable Pixelorama template

The master editable template is:

```text
projects\portrait_template.pxo
```

Open Pixelorama and use **File → Open** to open that file. The guide PNG is a separate file under `assets\guides`.

---

## 5. Git and GitHub routine

Git tracks the source code, project configuration, editable Pixelorama projects and approved reusable assets. The virtual environment and generated output folder should not be committed.

### Before or after a meaningful change

Check what changed:

```powershell
git status
```

Stage the changes:

```powershell
git add .
```

Create a commit with a short description of the change:

```powershell
git commit -m "Describe the change"
```

Push the commit to GitHub:

```powershell
git push
```

Example commit messages:

```text
Add initial portrait layout guide
Add human head anatomy assets
Implement asset catalogue loader
Implement portrait layer compositor
Add ancestry compatibility rules
```

You do not need to commit after every small edit. Commit after a working milestone or a meaningful set of changes.

### Check the configured remote

The GitHub remote was already configured for this project. To verify it:

```powershell
git remote -v
```

It should show the `origin` GitHub repository for fetch and push.

---

## 6. Current project structure

The project is being expanded gradually. The important current locations are:

```text
char_image_gen/
│
├── assets/
│   ├── guides/
│   │   └── portrait_layout_guide.png   # generated by the current script
│   └── ...                             # reusable art assets will go here
│
├── projects/
│   └── portrait_template.pxo           # editable Pixelorama template
│
├── src/
│   └── portrait_engine/
│       ├── __init__.py
│       └── create_layout_guide.py
│
├── tests/
├── .venv/                              # local Python environment; not committed
├── .gitignore
└── README.md
```

Some planned directories may be empty. Git does not track empty directories, so they may not appear in a fresh clone until files are added to them.

---

## 7. Troubleshooting

### Problem: PowerShell says script execution is disabled

Error mentions `PSSecurityException` or says `Activate.ps1` cannot be loaded.

Run this in the affected terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

The `Process` scope is temporary and applies only to that terminal process.

### Problem: `ModuleNotFoundError: No module named 'PIL'`

Pillow is not installed in the Python environment currently running the script.

1. Activate `.venv` and confirm `(.venv)` appears in the prompt.
2. Install Pillow into that environment:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Verify:

   ```powershell
   python -c "from PIL import Image; print(Image.__version__)"
   ```

Do not assume that installing Pillow globally makes it available inside `.venv`. Each Python environment has its own packages.

### Problem: A script runs but prints nothing

Check that the file is not empty and that your edits have been saved with `Ctrl+S`:

```powershell
Get-Item .\src\portrait_engine\create_layout_guide.py | Select-Object FullName, Length
```

If `Length` is `0`, the file is empty. Open it in VS Code, paste or restore its code, save it, and run it again.

### Problem: A file cannot be found

Check the current directory:

```powershell
Get-Location
```

Run project commands from the `char_image_gen` root folder. Use the relative paths shown in this guide.

### Problem: The script succeeds but the PNG is missing

Check the expected path:

```powershell
Test-Path .\assets\guides\portrait_layout_guide.png
```

If it returns `False`, copy the full terminal output and any traceback when asking for help.

### Problem: VS Code uses the wrong Python

Press `Ctrl+Shift+P`, select **Python: Select Interpreter**, and choose the interpreter inside `.venv`. In the terminal, verify with:

```powershell
python -c "import sys; print(sys.executable)"
```

The path should contain `.venv\Scripts\python.exe`.

---

## 8. Quick-start checklist

Use this checklist whenever you return to the project:

- [ ] Open `char_image_gen` in VS Code.
- [ ] Open a new PowerShell terminal.
- [ ] Confirm the terminal is in the project root with `Get-Location`.
- [ ] Activate the virtual environment using the full command shown below.
- [ ] If activation is blocked, run the process-scoped execution-policy command and activate again.
- [ ] Confirm the prompt starts with `(.venv)`.
- [ ] Run `git status` before making changes.
- [ ] Run scripts with `python` from the active virtual environment.
- [ ] Commit and push meaningful completed changes.

The activation command, written in full, is:

```powershell
.\.venv\Scripts\Activate.ps1
```

---

## 9. Current development environment

The project was initially set up with:

| Component | Version / status |
|---|---|
| Operating system | Windows |
| Shell | PowerShell in VS Code |
| Python | 3.13.8 |
| pip | 26.3 |
| Pillow | 13.0.0 installed in `.venv` |
| Pixelorama | Installed; English interface |
| Git | Installed and connected to GitHub |
| Virtual environment | `.venv` |

Versions may change as the project develops. If a dependency is upgraded, update the project's dependency list and this section as appropriate.
