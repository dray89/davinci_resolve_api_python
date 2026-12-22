# Setup Instructions

## System Requirements

- **Python 3.6+ (64-bit)**
- DaVinci Resolve Studio

## Required Python Packages

**Package Dependencies:**
- `DaVinciResolveScript`

## Environment Variable Setup

These environment variables are **required** for DaVinci Resolve scripting:

### Windows
Add to System Environment Variables:

    RESOLVE_SCRIPT_API=%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting
    RESOLVE_SCRIPT_LIB=C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll
    PYTHONPATH=%PYTHONPATH%;%RESOLVE_SCRIPT_API%\Modules\
    DAVINCI_RESOLVE_PATH=C:\Program Files\Blackmagic Design\DaVinci Resolve\Resolve.exe

### macOS

    export RESOLVE_SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"
    export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
    export PYTHONPATH="$PYTHONPATH:$RESOLVE_SCRIPT_API/Modules/"
    export DAVINCI_RESOLVE_PATH="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/MacOS/Resolve"

### Linux

    export RESOLVE_SCRIPT_API="/opt/resolve/Developer/Scripting"
    export RESOLVE_SCRIPT_LIB="/opt/resolve/libs/Fusion/fusionscript.so"
    export PYTHONPATH="$PYTHONPATH:$RESOLVE_SCRIPT_API/Modules/"
    export DAVINCI_RESOLVE_PATH="/opt/resolve/bin/resolve"

**Note:** For some Linux distributions, use /home/resolve instead of /opt/resolve

## Installation Steps

1. **Install system Python 3.6+ (64-bit)**
2. **Set environment variables** (see OS-specific instructions above)
3. **Restart terminal/command prompt** to apply environment variables
4. **Extract automation package** to your desired directory
5. **Install Python dependencies:**

    pip install -r requirements.txt

6. **Test connection:**

    python connect_to_resolve.py --config_file_path ./your_config.py
