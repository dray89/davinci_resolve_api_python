# DaVinci Resolve Python Automation Scripts

A modular Python toolkit for automating DaVinci Resolve Studio workflows via the official DaVinci Resolve Scripting API (`DaVinciResolveScript`). It handles headless startup, typed Python configuration, structured queue-based logging, project and folder registry tracking (JSON + Excel export), media pool/timeline/render wrappers, and a standalone connection starter package.

## Features

- **Headless Mode & Connection Management** (`headless_mode.py`, `initialize_resolve.py`): Launches DaVinci Resolve in headless mode when not already running, cleans up the subprocess on exit, and connects via a singleton `ScriptApp` with polling and timeout handling.
- **Python-Based Typed Configuration** (`config_manager.py`): Loads `.py` configuration files dynamically and validates attributes against dataclass type hints across initialization, project, timeline, and render domains.
- **Project Lifecycle & Folder Registry** (`manage_projects.py`, `project.py`, `database_manager.py`, `constants.py`): Creates and loads local or cloud projects, applies project settings, tracks folder/project trees in `registry.json`, detects changes with `DeepDiff`, and exports registries to Excel (`.xlsx`).
- **Structured Async Logging** (`davinci_logger.py`): Queue-based logging (`QueueHandler` / `QueueListener`) with console output, rotating log files, optional JSON formatting, system info capture, and DaVinci-specific event enums (`DVREventType`).
- **Media, Timeline, Render & Gallery Wrappers** (`media.py`, `timeline.py`, `render.py`, `gallery.py`): Python wrappers over Resolve's media pool, timeline, render job/preset, and gallery APIs.
- **Basic Connection Package** (`Basic package/`): A lightweight, self-contained package (`Basic package.zip` included) for just loading config, initializing logging, launching Resolve in headless mode, and establishing an API connection.

## System Requirements

- **Python 3.10+** (64-bit) recommended (`str | None` union type hints are used in `config_manager.py`)
- **DaVinci Resolve Studio** (external scripting API access)
- **OS**: Windows, macOS, or Linux

## Dependencies

Install the third-party Python packages used across the full suite:

```bash
pip install easydict psutil deepdiff openpyxl
```

For only the standalone `Basic package/`, its `requirements.txt` requires:

```bash
pip install -r "Basic package/requirements.txt"
```

*(Installs `easydict` and `psutil`. `misc/check_and_resize.py` additionally uses `Pillow` (`PIL`).)*

## Environment Variable Setup

Configure these environment variables so Python can locate `DaVinciResolveScript` and the Resolve binary, then restart your terminal.

### Windows
```powershell
RESOLVE_SCRIPT_API=%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting
RESOLVE_SCRIPT_LIB=C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll
PYTHONPATH=%PYTHONPATH%;%RESOLVE_SCRIPT_API%\Modules\
DAVINCI_RESOLVE_PATH=C:\Program Files\Blackmagic Design\DaVinci Resolve\Resolve.exe
```

### macOS
```bash
export RESOLVE_SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"
export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
export PYTHONPATH="$PYTHONPATH:$RESOLVE_SCRIPT_API/Modules/"
export DAVINCI_RESOLVE_PATH="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/MacOS/Resolve"
```

### Linux
```bash
export RESOLVE_SCRIPT_API="/opt/resolve/Developer/Scripting"
export RESOLVE_SCRIPT_LIB="/opt/resolve/libs/Fusion/fusionscript.so"
export PYTHONPATH="$PYTHONPATH:$RESOLVE_SCRIPT_API/Modules/"
export DAVINCI_RESOLVE_PATH="/opt/resolve/bin/resolve"
```

*(On some Linux distributions, replace `/opt/resolve` with `/home/resolve`.)*

## Usage

### 1. Create a Python Configuration File

Create a `.py` config file (e.g., `my_config.py`) defining the parameters you need:

```python
# InitializationConfig
HEADLESS_MODE = True
CREATE_NEW_PROJECT = True
PROJECT_REGISTRY_DIR = None  # Defaults to logger copy path

# ProjectConfig
PROJECT_NAME = "MyAutomatedProject"
CLOUD_PROJECT = False
PROJECT_PRESET = None
APPLY_SETTINGS = True
GALLERY_STILLS_LOCATION = r"C:\Resolve\GalleryStills"
CACHE_DIR = r"C:\Resolve\Cache"
PROJECT_LOCATION = r"C:\Resolve\Media"
CREATE_FOLDERS = False
FOLDER_STRUCTURE = None
```

### 2. Run Project Automation

```bash
python project_automation.py --config_file_path path/to/my_config.py
```

This loads `InitializationConfig` and `ProjectConfig`, then routes to `ProjectCreationManager` (when `CREATE_NEW_PROJECT = True`) or `ProjectManager` (when `CREATE_NEW_PROJECT = False`).

### 3. Connection-Only Script (`Basic package/`)

From inside `Basic package/`:

```bash
python connect_to_resolve.py --config_file_path ./your_config.py
```

Or in a Python terminal:

```python
from scripts.config_manager import InitializationConfig
from scripts.initialize_resolve import ScriptApp

config = InitializationConfig("./your_config.py")
resolve = ScriptApp(config=config)
```

*(Note: The root-level `connect_to_resolve.py` uses `from scripts...` imports and references `ProjectConfig` without importing it; use `Basic package/connect_to_resolve.py` for standalone connection tests.)*

## Repository Structure

```text
.
├── project_automation.py     # Main CLI entry point for project creation/management workflows
├── connect_to_resolve.py     # Connection script (see note above)
├── config_manager.py         # Config base class + Initialization, Project, Timeline, Render dataclasses
├── initialize_resolve.py     # Singleton ScriptApp connecting to DaVinciResolveScript API
├── headless_mode.py          # DavinciResolve singleton for headless launch & subprocess cleanup
├── davinci_logger.py         # Queue-based async logger, JSON formatter, and ExceptionManager
├── manage_projects.py        # ProjectManager base class for Resolve project operations
├── project.py                # ExistingProjectManager and ProjectCreationManager
├── database_manager.py       # ProjectRegistryManager (JSON persistence, DeepDiff, Excel export)
├── constants.py              # Enums and TypedDict schemas for registry and Excel exports
├── media.py                  # Media pool helper wrapper
├── timeline.py               # TimelineManager and Timeline wrapper
├── render.py                 # ProjectRenderManager and Render wrapper
├── gallery.py                # Gallery stills and PowerGrade album wrapper
├── utilities.py              # OS detection and filesystem/path helper functions
├── fusion.py                 # Early Fusion API wrapper
├── ui_manager.py             # Early UIManager wrapper & Fairlight stub
├── user_interface_manager.py # Early bmd UI dispatcher wrapper
├── folder_manager.py         # Empty placeholder module
├── logs/                     # Runtime log output directory
├── Basic package/            # Standalone connection-only distribution package
│   ├── connect_to_resolve.py
│   ├── requirements.txt
│   ├── README.md
│   ├── config/
│   ├── logs/
│   └── scripts/
├── Basic package.zip         # Packaged archive of Basic package/
└── misc/                     # Supporting utilities
    ├── DavinciResolveDetector.py  # Cross-platform process & install detector
    ├── check_and_resize.py        # Screenshot dimension checker/resizer (Pillow)
    ├── markdown_to_html.py        # Markdown-to-HTML helper
    └── styles.css                 # Stylesheet for HTML output
```

## Notes

- `fusion.py`, `ui_manager.py`, and `user_interface_manager.py` are partial/early wrappers over Resolve's Fusion and UI APIs.
- `folder_manager.py` is currently empty.
- Logs and `registry.json` are generated inside the configured log directory (defaulting to an OS-specific path or `logs/`).
