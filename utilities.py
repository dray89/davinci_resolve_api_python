from pathlib import Path
import os
import platform
# utilities.py
import sys
from tkinter import E
import traceback
import inspect
from typing import Dict, Any, Optional, Union
from enum import Enum
# Add these imports to the top of your file
import platform
import subprocess
import shutil
import psutil
from datetime import datetime
from pathlib import Path
import platform

def _make_directory(self, path_to_file: str = "/path/to/project_registry.csv") -> bool:
    """Checks if a directory exists and creates it if it does not exist"""
    if not check_if_path_exists(os.path.dirname(path_to_file)):
        try:
            os.makedirs(os.path.dirname(path_to_file), exist_ok=True)
        except Exception as e:
            self.dvr_logger.error(f"Error creating directory for registry at path {path_to_file}: {e}")
            return False
        return True


def is_datetime_like(date_string, date_format):
    try:
        datetime.strptime(date_string, date_format)
        return True
    except ValueError:
        return False

def check_if_path_exists(path: str):
    '''
    Using isdir and isfile to simplify error handling in case of bad input (It will return false instead of an exception.)
    '''
    result = os.path.isdir(path) or os.path.isfile(path)
    return result

def is_python_file(file_path: os.PathLike) -> bool:
    """Check if file has .py extension (case insensitive)."""
    return Path(file_path).suffix.lower() == '.py'

def get_file_extension(file_path: os.PathLike) -> str:
    """Get file extension including the dot."""
    return Path(file_path).suffix.lower()

def has_extension(file_path: os.PathLike, extensions: list) -> bool:
    """Check if file has one of the specified extensions."""
    file_ext = get_file_extension(file_path)
    return file_ext in [ext.lower() for ext in extensions]

def _update_instance_variable(self, var_name: str =None, value: Any = None, change_dict: Optional[dict]=None):
    '''
    Update instance variable if it exists.
    var_name: Name of the instance variable to update.
    value: New value to set for the instance variable.
    change_dict: Optional dictionary of variable names and values to update multiple variables at once.
    '''

    if not change_dict:
        change_dict = {var_name: value}

    for var_name, value in change_dict.items():
        if hasattr(self, var_name):
            setattr(self, var_name, value)
            return getattr(self, var_name) == value

def to_dict(self, class_obj: Any) -> dict:
    """Optional: Return config as a dictionary"""
    return {
        k: v for k, v in class_obj.__dict__.items()
        if not k.startswith("_")
    }

class OperatingSystem:
    def __init__(self):
        self.operating_system = self._get_operating_system() #Windows, Linux, Darwin
        self.davinci_resolve_path = self._get_path_from_env_var() # Path to DaVinci Resolve executable
        self.resolve_process_name = self._get_resolve_process_name() # Expected process name for DaVinci Resolve

    def _get_operating_system(self):
        '''
        Operating System: windows, linux, darwin (macOS)
        '''
        operating_system = platform.system().lower()
        return operating_system
    
    def _get_resolve_process_name(self) -> str:
        """
        Get the executable file name for the Davinci Resolve Program to launch it in Headless mode
        - or -
        Get expected DaVinci Resolve file name based on current OS
        """
        try:
            name = os.path.basename(self.davinci_resolve_path)
            return name
        except Exception as e:
            pass 
        
        system = self.operating_system
        if system == 'windows':
            return 'Resolve.exe'
        elif system == 'darwin':  # macOS
            return 'DaVinci Resolve'
        else:  # Linux and others
            return 'resolve'
    
    @staticmethod
    def _discover_resolve_path_windows() -> str | None:
        """Finds DaVinci Resolve's installation path from the Windows Registry."""
        # This function is for Windows-only, so we guard the import
        import winreg
        
        try:
            # HKEY_LOCAL_MACHINE is the standard place for application installation info
            hkey = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE, 
                r"SOFTWARE\Blackmagic Design\DaVinci Resolve"
            )
            # Query the value that stores the installation directory
            install_dir = winreg.QueryValueEx(hkey, "InstallDir")[0]
            winreg.CloseKey(hkey)
        
            if install_dir:
                exe_path = os.path.join(install_dir, "Resolve.exe")
                if check_if_path_exists(exe_path):
                    return exe_path

        except FileNotFoundError:
            # This error occurs if the registry key doesn't exist
            return None
        except Exception:
            # Catch any other potential registry errors
            return None
        return None

    @staticmethod
    def _discover_resolve_path_macos() -> str | None:
        """Finds DaVinci Resolve's path using Spotlight (mdfind)."""
        try:
            # Command to find the DaVinci Resolve.app bundle
            cmd = [
                'mdfind',
                "kMDItemDisplayName == 'DaVinci Resolve' && kMDItemKind == 'Application'"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            app_path = result.stdout.strip().split('\n')[0] # Get the first result
        
            if app_path:
                # The actual executable is deep inside the .app bundle
                exe_path = os.path.join(app_path, "Contents/MacOS/Resolve")
                if check_if_path_exists(exe_path):
                    return exe_path
        except (subprocess.CalledProcessError, FileNotFoundError, IndexError):
            # Errors can occur if mdfind fails or returns nothing
            return None
        except Exception as e:
            return None

        return None

    @staticmethod
    def _discover_resolve_path_linux() -> str | None:
        """Finds DaVinci Resolve on Linux by checking the PATH and .desktop files."""
        # 1. Is 'resolve' in the system's PATH?
        path = shutil.which('resolve')
        if path:
            return path

        # 2. If not, parse the .desktop file (common for GUI apps)
        desktop_file_paths = [
            '/usr/share/applications/com.blackmagicdesign.resolve.desktop',
            os.path.expanduser('~/.local/share/applications/com.blackmagicdesign.resolve.desktop')
        ]
        for file_path in desktop_file_paths: 
            if check_if_path_exists(file_path):
                try:
                    with open(file_path, 'r') as f:
                        for line in f:
                            if line.startswith('Exec='):
                                # The path is the value after 'Exec=', minus potential arguments
                                return line.split('=')[1].strip().split(' ')[0]
                except Exception:
                    continue # Ignore errors and try the next file
        return None

    def _get_local_app_data_folder(self) -> str:
        """Get proper local app data folder following OS conventions."""
        system = self.operating_system
    
        if system == "windows":
            # Use LOCALAPPDATA (better than APPDATA for logs/cache)
            return os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
    
        elif system == "linux":
            # Use XDG_DATA_HOME if set, otherwise ~/.local/share
            xdg_data = os.environ.get("XDG_DATA_HOME")
            if xdg_data:
                return xdg_data
            return os.path.join(os.path.expanduser("~"), ".local", "share")
    
        elif system == "darwin":  # macOS
            # ~/Library/Application Support (not ~/Library/Logs)
            return os.path.join(os.path.expanduser("~"), "Library", "Application Support")
    
        else:
            raise NotImplementedError(f"Unknown OS Platform: {system}")

    @property
    def architecture(self) -> str:
        """Get CPU architecture."""
        return platform.architecture()[0]

    @property
    def python_version(self) -> str:
        """Get Python version."""
        return platform.python_version()

    @property
    def processor(self) -> str:
        """Get processor type."""
        return platform.processor()

    def _find_davinci_resolve_exe_path(self) -> str | None:
        '''
        Find DaVinci Resolve executable path based on OS-specific methods.
        '''
        system = self.operating_system

        if system == "windows":
            discovered_path = _discover_resolve_path_windows()
        elif system == "darwin": # macOS
            discovered_path = _discover_resolve_path_macos()
        elif system == "linux":
            discovered_path = _discover_resolve_path_linux()
        else:
            discovered_path = None
        return discovered_path 

    def _get_common_default_paths(self) -> list:
        """
        Provides a list of common default installation paths for DaVinci Resolve
        based on the current operating system. This is the LAST resort.
        """
        system = self.operating_system

        paths_to_check = []
        if system == "windows":
            paths_to_check = [
                'C:/Program Files/Blackmagic Design/DaVinci Resolve/Resolve.exe',
                'C:/Program Files (x86)/Blackmagic Design/DaVinci Resolve/Resolve.exe'
            ]
        elif system == "darwin":
            paths_to_check = ['/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/MacOS/Resolve']
        elif system == "linux":
            paths_to_check = ['/opt/resolve/bin/resolve']
        else:
            paths_to_check = []
        return paths_to_check

    def _find_process_by_name(self, name: str = None):
        '''
        Find DaVinci Resolve process by name across different OS.
        name: Optional process name to search for. If not provided, defaults to expected DaVinci Resolve process name for current OS.
        '''
        name = self.resolve_process_name if not name else name
        matching_processes = []
        for p in psutil.process_iter(['name', 'exe']):
            try:
                process_name = p.info.get('name', '')
                exe_basename = os.path.basename(p.info.get('exe', ''))
                if name.lower() in (process_name.lower(), exe_basename.lower()):
                    matching_processes.append(p)
            except:
                pass
        
        if len(matching_processes) == 0:
            return

        if len(matching_processes) > 1:
            return self.reduce_matching_processes(matching_processes)

        return matching_processes[0]

    def reduce_matching_processes(self, processes: list):
        """
        If multiple DaVinci Resolve processes are found, try to identify the correct one
        """
        # Use pathlib for better cross-platform path handling

        install_path = Path(self.davinci_resolve_path).parent
        for proc in processes:
            exe_path = Path(proc.exe())
            if install_path in exe_path.parents:
                return proc

    @staticmethod
    def _check_if_pid_exists(pid: int) -> bool:
        '''
        Check if a process with the given PID exists.
        '''
        if not pid:
            return False
        try:
            exists = psutil.pid_exists(pid)

        except Exception as e:
            exists = False

        return exists

    def _get_path_from_env_var(self, env_var: str = "DAVINCI_RESOLVE_PATH") -> str:
        """
        Get DaVinci Resolve path from environment variable if set
        """
        path = os.environ.get(env_var)
        if path and check_if_path_exists(path):
            return path
        else:
            path = self._find_davinci_resolve_exe_path()
            if path and check_if_path_exists(path):
                return path

    def check_common_default_paths(self) -> str | None:
        """
        Check common default installation paths for DaVinci Resolve.
        """
        paths_to_check = self._get_common_default_paths()
        for path in paths_to_check:
            if check_if_path_exists(path):
                return path


    def _get_project_metadata_path(self, project_unique_id: str) -> str:
        """
        Get the path to our metadata file for a project.

        Args:
            project_unique_id: The unique ID of the project

        Returns:
            str: Path to the metadata JSON file
        """
        base = self._get_local_app_data_folder()
        metadata_dir = os.path.join(base, "DaVinciResolveAutomation", "project_metadata")
        os.makedirs(metadata_dir, exist_ok=True)

        return os.path.join(metadata_dir, f"{project_unique_id}.json")

    def _get_project_library_path(self) -> str:
        """
        Get the path to DaVinci Resolve's project library based on OS.

        Returns:
            str: Path to Resolve Project Library directory
        """

        base = self._get_local_app_data_folder()

        return os.path.join(base, "Blackmagic Design", "DaVinci Resolve", "Support", "Resolve Project Library", "Users")

    def _get_davinci_project_path(self, project_name: str) -> Optional[str]:
        """
        Get the path to DaVinci's Project.db file for a project.
        Walks the project library to find the project folder, then returns Project.db path.

        Args:
            project_name: Name of the project

        Returns:
            str or None: Path to Project.db if found, None otherwise
        """
        try:
            library_path = self._get_project_library_path()

            if not os.path.exists(library_path):
                return None

            # Walk the library to find the project folder
            for current_root, dirs, files in os.walk(library_path):
                # Check if this folder matches the project name
                if os.path.basename(current_root) == project_name:
                    # Look for Project.db in this folder
                    for f in files:
                        if f == "Project.db":
                            return os.path.join(current_root, f)

            return None

        except Exception as e:
            return None

    def get_project_last_modified_time(self, project_name:str) -> Optional[datetime]:
        path_to_project_db = self._get_davinci_project_path(project_name)

        if not check_if_path_exists(path_to_project_db):
            return None

        if platform == 'windows':
            modified_time = os.path.getmtime(path_to_project_db)
            return datetime.fromtimestamp(modified_time)

        elif platform in ['linux', 'darwin']:
            modified_time = os.path.getmtime(path_to_project_db)
            return datetime.fromtimestamp(modified_time)

        return None

    def get_project_created_date(self, path_to_project_db: Union[str, os.PathLike]):
        stats = os.stat(path_to_project_db)

        if platform == 'windows':
            # On Windows, st_ctime is creation time
            created = datetime.fromtimestamp(stats.st_ctime)
            
        if platform == 'darwin':
            try:
                created = datetime.fromtimestamp(stats.st_birthtime)
            except AttributeError:
                created = datetime.fromtimestamp(stats.st_ctime)
            except Exception as e:
                created = None

        return created



    def get_resolve_projects_path():
        home = Path.home()
    
        if platform.system() == 'Windows':
            base = home / 'AppData' / 'Roaming'
        else:  # Mac (and Linux if anyone uses it)
            base = home / 'Library' / 'Application Support'
    
        projects_path = base / 'Blackmagic Design' / 'DaVinci Resolve' / 'Resolve Disk Database' / 'Resolve Projects' / 'Users' / 'guest' / 'Projects'
    
        return projects_path

