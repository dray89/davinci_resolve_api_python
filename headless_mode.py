import os
import sys 
import DaVinciResolveScript as dvr_script
import importlib.util 
import time
import psutil
from subprocess import PIPE 
from config_manager import Config
from utilities import OperatingSystem
import atexit
from typing import Optional, List, Any
from davinci_logger import DVRLoggerMixin, DVREventType
from pathlib import Path

class DavinciResolve:
    """

    Manages the initialization and connection to DaVinci Resolve.
    This class handles launching DaVinci Resolve in headless mode if specified
    and ensures that only one instance is managed by the application.
    
    """
    _instance = None
    _initialized = False

    def __new__(cls, config: Any):
        """
        Implements the singleton pattern to ensure only one instance of DavinciResolve exists.

        Args:
            config_file_path (os.PathLike): The path to the configuration file.

        Returns:
            DavinciResolve: The singleton instance of the class.
        """
        if not cls._instance:
            cls._instance = super().__new__(cls)
            
        return cls._instance

    def __init__(self, config: Any):
        """
        Initializes the DavinciResolve manager. This method runs only once.

        Args:
            config_file_path (os.PathLike): The path to the configuration file.
        """
        if DavinciResolve._initialized:
            return
        self.config = config
        self.dvr_logger = self.config._dvr_logger
        self.headless_mode = self.config.HEADLESS_MODE
        self.operating_system = OperatingSystem()
        self.davinci = None
        self.resolve_path = self._get_resolve_exe_path()
 
        self.init_davinci(self.resolve_path) 

        if self.davinci:
            # Ensure the subprocess is terminated when the script exits
            atexit.register(self.close_davinci_subprocess)

        DavinciResolve._initialized = True

    def init_davinci(self, resolve_path: os.PathLike) -> bool:
        """
        Launches DaVinci Resolve in headless mode if specified and not already running.

        Args:
            resolve_path (os.PathLike): Path to the DaVinci Resolve executable.

        Returns:
            bool: True if Resolve is running or launched successfully, False otherwise.
        """
        if not self.headless_mode:
            return

        existing_process = self._is_davinci_running()
        if existing_process:
            self.dvr_logger.info(f"DaVinci Resolve is already running with PID(s): {existing_process}. Not launching a new instance.")
            self.davinci = existing_process
            return True

        elif resolve_path and not existing_process:
            result = self._launch_davinci_subprocess(resolve_path)
            if result:
                self.dvr_logger.info(f"Launched DaVinci Resolve in Headless Mode with PID: {self.davinci.pid} using path: {resolve_path}")
            else:
                self.dvr_logger.error(f"Failed to launch DaVinci Resolve in Headless Mode using path: {resolve_path}")
        elif not resolve_path and not existing_process:
            self.dvr_logger.critical("Could not determine DaVinci Resolve executable path. Please set the DAVINCI_RESOLVE_PATH environment variable or ensure DaVinci Resolve is installed in a common default location.")
        
        return result

    def _get_resolve_exe_path(self) -> Optional[str]:
        """
        Determines the path to the DaVinci Resolve executable.
        It checks the environment variable and common default paths.

        Returns:
            Optional[str]: The path to the executable if found, otherwise None.
        """
        path = self._get_env_path() or self._check_common_default_paths()
        if path:
            return path

    def close_davinci_subprocess(self) -> bool:
        """
        Terminates the DaVinci Resolve subprocess if it was launched by this class.

        Returns:
            bool: True if the process was terminated successfully, False otherwise.
        """
        pid = self.davinci.pid if self.davinci else None
        try:
            self.davinci.terminate()
            self.davinci.wait(timeout= 5)
            self.dvr_logger.info(f"Successfully closed DaVinci Resolve subprocess with PID {pid}")
            self._initialized = False
            return True
        except psutil.TimeoutExpired:
            self.dvr_logger.warning(f"DaVinci Resolve subprocess with PID {pid} did not terminate in time.")
        except Exception as e:
            self.dvr_logger.warning(f"Encountered error when terminating DaVinci Subprocess: {e}")
        return False

    def _is_davinci_running(self, name: str = None) -> List[int]:
        """
        Checks if a DaVinci Resolve process is currently running.

        Args:
            name (str, optional): The process name to search for. Defaults to OS-specific names.

        Returns:
            List[int]: A list of PIDs for running Resolve processes, or an empty list if none are found.
        """
        return self.operating_system._find_process_by_name(name)
       
    def _check_davinci_process(self, process: psutil.Popen = None) -> bool:
        """
        Checks if the newly launched subprocess terminated unexpectedly.

        Args:
            process (psutil.Popen): The subprocess to check.

        Returns:
            bool: True if the process is still running, False otherwise (implicitly).
        """
        if process.poll() is not None:
            # The process has terminated. Read the error message.
            stderr_output = process.stderr.read()
            self.dvr_logger.critical(
                f"DaVinci Resolve process terminated unexpectedly after launch. PID: {process.pid}, Exit Code: {process.returncode}. "
                f"Error message from stderr: '{stderr_output.strip()}'"
            )
        return True

    def _launch_davinci_subprocess(self, resolve_path: os.PathLike) -> bool:
        """
        Launches DaVinci Resolve in headless mode as a subprocess.

        Args:
            resolve_path (os.PathLike): The full path to the DaVinci Resolve executable.

        Returns:
            bool: True if the process was launched and is still running, False on failure.
        """
        try:
            self.davinci = psutil.Popen(
                                    [resolve_path, "-nogui"], 
                                    stdout=PIPE, 
                                    stderr=PIPE,
                                    # Use text mode for easier decoding of output streams
                                    text=True, 
                                    encoding='utf-8', 
                                    errors='replace'
                                )
            time.sleep(2)  # Give some time for the process to start
            # Check if the process exited prematurely (a sign of a launch error)
            result = self._check_davinci_process(self.davinci)
            return result

        except Exception as e:
            self.dvr_logger.critical(f"Failed to launch DaVinci in Headless Mode: {resolve_path}", exception=e)


    def _get_env_path(self) -> Optional[str]:
        """
        Gets the DaVinci Resolve path from the DAVINCI_RESOLVE_PATH environment variable.

        Returns:
            Optional[str]: The path if the environment variable is set, otherwise None.
        """
        env_path = self.operating_system.davinci_resolve_path
        if env_path:
            self.dvr_logger.info(f"Using path from environment variable to launch DaVinci in Headless: {env_path}")
            return env_path
        else:
            self.dvr_logger.error("[MISSING ENVIRONMENT VARIABLE] DAVINCI_RESOLVE_PATH environment variable not found.")
            self.dvr_logger.info("It is recommended that you add the correct DAVINCI_RESOLVE_PATH to your environment variables to use headless mode.")

    def _check_common_default_paths(self) -> Optional[str]:
        """
        Checks common default installation paths for DaVinci Resolve based on the OS.

        Returns:
            Optional[str]: The path if found in a default location, otherwise None.
        """
        path = self.operating_system.check_common_default_paths()
        if path:
            self.dvr_logger.info(f"Using DaVinci Resolve path from common default paths: {path}")
            return path
        else:
            self.dvr_logger.error("Could not find DaVinci Resolve in common default installation paths.")


