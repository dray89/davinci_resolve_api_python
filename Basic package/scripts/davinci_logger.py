# davinci_logger.py
import logging
import logging.handlers
import sys
import os
import json
import platform
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, Union
from enum import Enum
import shutil
import atexit
import time
import re
from scripts.utilities import OperatingSystem
import queue
from logging.handlers import QueueHandler, QueueListener
import traceback
import inspect


class DVREventType(Enum):
    """DaVinci Resolve specific event types for structured logging."""
    CONNECTION_ATTEMPT = "connection_attempt"
    CONNECTION_SUCCESS = "connection_success"
    CONNECTION_FAILED = "connection_failed"
    PRESET_APPLIED = "preset_applied"
    PRESET_FAILED = "preset_failed"
    RENDER_STARTED = "render_started"
    RENDER_COMPLETED = "render_completed"
    RENDER_FAILED = "render_failed"
    ENVIRONMENT_CHECK = "environment_check"
    SYSTEM_INFO = "system_info"

class DVRLoggerConfig:
    """Configuration for DaVinci Resolve logging."""
    
    def __init__(
        self,
        app_name: str = "DaVinciResolveAutomation",
        log_level: int = logging.INFO,  # Use standard logging levels
        enable_console: bool = True,
        enable_file: bool = True,
        log_directory: Optional[str] = None,
        max_file_size_mb: int = 10,
        backup_count: int = 5,
        enable_json_format: bool = False,
        include_system_info: bool = True
    ):
        """
        Initializes the logging configuration.

        Args:
            app_name (str): The name of the application, used in log filenames and messages.
            log_level (int): The minimum log level to capture, e.g., logging.INFO.
            enable_console (bool): If True, logs are output to the console.
            enable_file (bool): If True, logs are written to a file.
            log_directory (Optional[str]): The directory to store log files. Defaults to a standard OS-specific path.
            max_file_size_mb (int): The maximum size in megabytes before a log file is rotated.
            backup_count (int): The number of old log files to retain.
            enable_json_format (bool): If True, log records are formatted as JSON strings.
            include_system_info (bool): If True, system information is logged on startup.
        """
        self.app_name = app_name
        self.log_level = log_level
        self.enable_console = enable_console
        self.enable_file = enable_file
        self.max_file_size_mb = max_file_size_mb
        self.backup_count = backup_count
        self.enable_json_format = enable_json_format
        self.include_system_info = include_system_info
        self.operating_system = OperatingSystem()
        self.log_directory = log_directory or self.get_default_log_directory()
        self.system_info = self._get_system_info()

        # Ensure log directory exists
        Path(self.log_directory).mkdir(parents=True, exist_ok=True)
    
    def get_default_log_directory(self) -> str:
        """
        Determines the default cross-platform directory for logs.

        Returns:
            str: The path to the default log directory.
        """
        base_dir = self.operating_system._get_local_app_data_folder()
        return os.path.join(base_dir, "DaVinciResolveAutomation", "logs")

    def _get_system_info(self) -> Optional[Dict[str, Any]]:
        """
        Collects system information for debugging.

        Returns:
            Optional[Dict[str, Any]]: A dictionary of system properties, or None if disabled.
        """
        if self.include_system_info:
            system_info = {
                "platform": self.operating_system.operating_system,
                "python_version": self.operating_system.python_version,
                "architecture": self.operating_system.architecture,
                "processor": self.operating_system.processor,
                "log_directory": self.log_directory
            }
        return system_info
            

class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Formats a log record into a JSON string.

        Args:
            record (logging.LogRecord): The log record to format.

        Returns:
            str: The JSON-formatted log entry.
        """
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        for key, value in record.__dict__.items():
            if key not in log_entry and not key.startswith('_'):
                log_entry[key] = value
        
        return json.dumps(log_entry, default=str)

class DaVinciResolveLogger:
    """
    A singleton that provides a centralized, asynchronous logging service.

    This class configures the Python logger for the entire application,
    ensuring that all log messages are handled consistently. It uses a
    queue-based approach to prevent logging from blocking the main thread.
    """
    _instance = None
    _configured = False  # A guard to ensure __init__ logic runs only once

    def __new__(cls, *args, **kwargs):
        """
        Ensures that only one instance of the logger is created.

        Args:
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.

        Returns:
            DaVinciResolveLogger: The singleton instance of the logger.
        """
        if cls._instance is None:
            # __new__ is called before __init__. We create the instance here.
            cls._instance = super(DaVinciResolveLogger, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """Initializes the singleton logger instance, running only once."""
        if not self._configured:
            self.log_config = DVRLoggerConfig()
            self.logger = self._setup_logger()
            self._log_system_info()
            self._configured = True
            
    def _setup_logger(self) -> logging.Logger:
        """
        Sets up the main logger with asynchronous handlers.

        Returns:
            logging.Logger: The configured logger instance.
        """
        logger = logging.getLogger(self.log_config.app_name)

        if logger.hasHandlers():
            logger.handlers.clear()
        
        try:
            # Create queue and queue handler
            self.log_queue = queue.Queue()
            queue_handler = QueueHandler(self.log_queue)
            logger.addHandler(queue_handler)
            logger.setLevel(self.log_config.log_level)

            # Create handlers for the listener (don't add to logger directly)
            handlers = []
            if self.log_config.enable_console:
                handlers.append(self._get_console_handler())
            if self.log_config.enable_file:
                handlers.append(self._get_file_handler())

            # Start the listener
            self.queue_listener = QueueListener(self.log_queue, *handlers, respect_handler_level=True)
            self.queue_listener.start()
            atexit.register(self.queue_listener.stop)

        except Exception as e:
            # Fallback to basic console logging so you're not blind
            fallback_handler = logging.StreamHandler()
            logger.addHandler(fallback_handler)
            logger.error(f"Logger setup failed, using fallback: {e}")

        return logger

    def _setup_logger(self) -> logging.Logger:
        logger = logging.getLogger(self.log_config.app_name)
        if logger.hasHandlers():
            logger.handlers.clear()
    
        try:
            # Console: Direct to main thread (synchronous)
            if self.log_config.enable_console:
                console_handler = self._get_console_handler()
                logger.addHandler(console_handler)  # Direct attachment, no queue
    
            # File: Through queue/background thread (asynchronous)  
            if self.log_config.enable_file:
                self.log_queue = queue.Queue()
                queue_handler = QueueHandler(self.log_queue)
                logger.addHandler(queue_handler)  # Only for file logging
        
                file_handler = self._get_file_handler()
                self.queue_listener = QueueListener(self.log_queue, file_handler, respect_handler_level=True)  # Only file handler
                self.queue_listener.start()
                atexit.register(self.queue_listener.stop)

        except Exception as e:
            # Fallback to basic console logging so you're not blind
            fallback_handler = logging.StreamHandler()
            logger.addHandler(fallback_handler)
            logger.error(f"Logger setup failed, using fallback: {e}")
    
        logger.setLevel(self.log_config.log_level)

        return logger

    def _get_console_handler(self) -> logging.StreamHandler:
        """
        Creates a console handler with the appropriate formatter.

        Returns:
            logging.StreamHandler: The configured console log handler.
        """
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_config.log_level) 

        if self.log_config.enable_json_format:
            formatter = JSONFormatter()
        else:
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s:%(lineno)d] - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
        
        console_handler.setFormatter(formatter)
        return console_handler
        
    
    def _get_file_handler(self) -> logging.handlers.RotatingFileHandler:
        """
        Creates a rotating file handler with the appropriate formatter.

        Returns:
            logging.handlers.RotatingFileHandler: The configured file log handler.
        """
        log_filename = f"{self.log_config.app_name}_{datetime.now().strftime('%Y%m%d')}.log"
        log_filepath = os.path.join(self.log_config.log_directory, log_filename)
        
        # Use RotatingFileHandler for automatic log rotation
        file_handler = logging.handlers.RotatingFileHandler(
            log_filepath,
            maxBytes=self.log_config.max_file_size_mb * 1024 * 1024,
            backupCount=self.log_config.backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(self.log_config.log_level)

        if self.log_config.enable_json_format:
            formatter = JSONFormatter()
        else:
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s:%(lineno)d] - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
        
        file_handler.setFormatter(formatter)
        return file_handler
        
    def _log_system_info(self):
        """Logs system information if enabled in the configuration."""
        if self.log_config.system_info:
            self.logger.info(f"System Information: {json.dumps(self.log_config.system_info, indent=2)}")
        
    # Core logging methods
    def debug(self, message: str, **kwargs):
        """
        Logs a debug message with context.

        Args:
            message (str): The message to log.
            **kwargs: Additional context to include with the log record.
        """
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """
        Logs an info message with context.

        Args:
            message (str): The message to log.
            **kwargs: Additional context to include with the log record.
        """
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """
        Logs a warning message with context.

        Args:
            message (str): The message to log.
            **kwargs: Additional context to include with the log record.
        """
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """
        Logs an error message with an optional exception.

        Args:
            message (str): The message to log.
            exception (Optional[Exception]): The exception to include in the log.
            **kwargs: Additional context to include with the log record.
        """
        if exception:
            self._log_with_context(logging.ERROR, f"{message}: {str(exception)}", 
                                 exc_info=exception, **kwargs)
        else:
            self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """
        Logs a critical message and re-raises the exception if provided.

        Args:
            message (str): The message to log.
            exception (Optional[Exception]): The exception to log and re-raise.
            context (Optional[dict]): Additional context to format into the message.
            **kwargs: Additional context to include with the log record.
        """
        context = self.exc_manager.capture_exception_context()

        message = f"CRITICAL: {message} | {context}"
        if exception:
            self._log_with_context(logging.CRITICAL, f"{message}: {str(exception)}", 
                                 exc_info=context, **kwargs)
            self.__cleanup__(status="EXCEPTION")
            raise exception  # Re-raise after logging
        else:
            self._log_with_context(logging.CRITICAL, message, **kwargs)
    
    # DaVinci Resolve specific logging methods
    def log_dvr_connection_attempt(self, resolve_path: str = None):
        """
        Logs a DaVinci Resolve connection attempt.

        Args:
            resolve_path (Optional[str]): The file path to the Resolve instance being targeted.
        """
        message = "Attempting to connect to DaVinci Resolve"
        if resolve_path:
            message += f" at path: {resolve_path}"
        self.info(message, dvr_event=DVREventType.CONNECTION_ATTEMPT.value, resolve_path=resolve_path)
    
    def log_dvr_connection_success(self, version_info: Dict[str, Any] = None):
        """
        Logs a successful DaVinci Resolve connection.

        Args:
            version_info (Optional[Dict[str, Any]]): Information about the Resolve version.
        """
        message = "Successfully connected to DaVinci Resolve"
        if version_info:
            message += f" - Version: {version_info}"
        self.info(message, dvr_event=DVREventType.CONNECTION_SUCCESS.value, version_info=version_info)
    
    def log_dvr_connection_failed(self, error: Exception, attempted_paths: list = None):
        """
        Logs a failed DaVinci Resolve connection.

        Args:
            error (Exception): The exception that occurred during connection.
            attempted_paths (Optional[list]): A list of paths that were tried.
        """
        message = "Failed to connect to DaVinci Resolve"
        self.error(message, exception=error, dvr_event=DVREventType.CONNECTION_FAILED.value, 
                  attempted_paths=attempted_paths)
    
    def log_preset_applied(self, preset_name: str, target: str, settings: Dict[str, Any] = None):
        """
        Logs a successful preset application.

        Args:
            preset_name (str): The name of the preset that was applied.
            target (str): The object or entity the preset was applied to.
            settings (Optional[Dict[str, Any]]): The settings that were applied.
        """
        message = f"Applied preset '{preset_name}' to {target}"
        self.info(message, dvr_event=DVREventType.PRESET_APPLIED.value, preset_name=preset_name, 
                 target=target, settings=settings)
    
    def log_preset_failed(self, preset_name: str, target: str, error: Exception):
        """
        Logs a failed preset application.

        Args:
            preset_name (str): The name of the preset that failed.
            target (str): The object or entity the preset was targeting.
            error (Exception): The exception that occurred.
        """
        message = f"Failed to apply preset '{preset_name}' to {target}"
        self.error(message, exception=error, dvr_event=DVREventType.PRESET_FAILED.value, 
                  preset_name=preset_name, target=target)
    
    def log_render_started(self, job_name: str, render_settings: Dict[str, Any] = None):
        """
        Logs the start of a render job.

        Args:
            job_name (str): The name or ID of the render job.
            render_settings (Optional[Dict[str, Any]]): The settings used for the render.
        """
        message = f"Started render job: {job_name}"
        self.info(message, dvr_event=DVREventType.RENDER_STARTED.value, job_name=job_name, 
                 render_settings=render_settings)
    
    def log_render_completed(self, job_name: str, duration: float = None, output_path: str = None):
        """
        Logs the completion of a render job.

        Args:
            job_name (str): The name or ID of the completed job.
            duration (Optional[float]): The time in seconds the job took to complete.
            output_path (Optional[str]): The path to the rendered output file.
        """
        message = f"Completed render job: {job_name}"
        if duration:
            message += f" in {duration:.2f} seconds"
        self.info(message, dvr_event=DVREventType.RENDER_COMPLETED.value, job_name=job_name, 
                 duration=duration, output_path=output_path)
    
    def log_render_failed(self, job_name: str, error: Exception):
        """
        Logs a failed render job.

        Args:
            job_name (str): The name or ID of the failed job.
            error (Exception): The exception that caused the failure.
        """
        message = f"Render job failed: {job_name}"
        self.error(message, exception=error, dvr_event=DVREventType.RENDER_FAILED.value, job_name=job_name)
    
    def _log_with_context(self, level: int, message: str, **kwargs):
        """
        Internal method to log with additional context from the call stack.

        Args:
            level (int): The logging level for the message.
            message (str): The log message.
            **kwargs: Additional data to pass as 'extra' to the logger.
        """
        # Create a custom LogRecord with extra fields

        extra_fields = {k: v for k, v in kwargs.items() if k != 'exc_info'}
        # Get the calling frame for better context
        frame = sys._getframe(2)
        caller_class = None

        if 'self' in frame.f_locals:
            caller_obj = frame.f_locals['self']
            caller_class = caller_obj.__class__.__name__
            method_name = frame.f_code.co_name
            # Get module name from the class
            module_name = caller_obj.__class__.__module__ + '.py' if caller_obj.__class__.__module__ else None
            caller_info = f"{module_name} | {caller_class}"
  
        defining_info = self._get_defining_class_info(caller_obj, method_name) if caller_class else None
        class_method_info = self._get_class_method_info(frame.f_locals) 
        static_method_info = self._get_static_method_info(frame) if not caller_class else None
          
       
        if defining_info and defining_info != caller_info:
            message = f"[{caller_info} | {defining_info} | {method_name}] {message}"
        elif class_method_info:
            message = f"[{caller_info} | {class_method_info} | {method_name}] {message}"
        elif static_method_info:
            message = f"[{caller_info} | {static_method_info} | {method_name}] {message}"
        else:
            message = f"[{caller_info} | {method_name}] {message}"

        self.logger.log(level, message, extra=extra_fields, 
                       exc_info=kwargs.get('exc_info'))

    def _get_defining_class_info(self, caller_obj, method_name: str) -> Optional[str]:
        """
        Finds the class in the MRO that defines the calling method.

        Args:
            caller_obj: The object instance from the calling frame.
            method_name (str): The name of the method being called.

        Returns:
            Optional[str]: A formatted string with module and class name, or None.
        """
        for cls in caller_obj.__class__.__mro__:
            if method_name in cls.__dict__:
                defining_class = cls.__name__
                module_name = os.path.basename(cls.__module__ + '.py') if cls.__module__ else None
                return f"{module_name} | {defining_class}"

    def _get_class_method_info(self, f_locals) -> Union[str, None]:
        # Class method case  
        if 'cls' in f_locals:
            return f_locals['cls'].__name__

    def _get_static_method_info(self, frame) -> str:
        # Static method or module function - return the module name or "Unknown"
        return frame.f_globals.get('__name__', 'Unknown')

# Mixin class for easy inheritance
class DVRLoggerMixin:
    """
    A mixin to provide any class with access to the DaVinci Resolve logger.

    This mixin handles the application lifecycle, including startup logging,
    unhandled exception catching, and cleanup procedures.
    """
    
    _global_config = None  # Class variable for shared configuration


    def __init__(self, project_copy_path: str, enable_console: bool = True):
        """
        Initializes the mixin and sets up logging lifecycle hooks.

        Args:
            project_copy_path (str): A path within the project used to identify it for log copying.
            enable_console (bool): A flag to control console output for this instance.
        """
        self.project_copy_path = Path(project_copy_path).parent.parent
        self.project_identifier = str(Path(self.project_copy_path).resolve())
        self.copy_log_path = Path(self.project_identifier) / "logs"
        self.enable_console = enable_console
        self._dvr_logger = None  # Instance variable for each object
        self.copy_log_path.mkdir(exist_ok=True)
        self.exc_manager = ExceptionManager()
        self.had_unhandled_exception = False
        self.exception_context = None
        self._original_excepthook = sys.excepthook
        sys.excepthook = self._custom_excepthook
        self.dvr_logger.info(f"[START RUN: {self.project_identifier}]")

        atexit.register(self.__cleanup__)

    @classmethod
    def configure_dvr_logging(cls, config: DVRLoggerConfig):
        """
        Configures logging for all classes using this mixin.

        Args:
            config (DVRLoggerConfig): The configuration object to apply.
        """
        cls._global_config = config
    
    @property
    def dvr_logger(self) -> DaVinciResolveLogger:
        """
        Provides access to the singleton DaVinciResolveLogger instance.

        Returns:
            DaVinciResolveLogger: The singleton logger instance.
        """
        if self._dvr_logger is None:
            self._dvr_logger = DaVinciResolveLogger()
        return self._dvr_logger

    def _copy_project_logs(self):
        """
        Finds the latest log session from the system log file and copies it 
        to the project-specific log directory.
        """
        try:
            system_log_path = self._get_system_log_path()
        
            latest_session_content = self._extract_latest_log_session(system_log_path)
        
            if latest_session_content:
                project_log_path = self._get_project_log_path()
                self._write_log_to_project_file(latest_session_content, project_log_path)
            
        except Exception as e:
            # Use the logger for consistent error reporting
            self.dvr_logger.error(f"Failed to copy project logs due to an unexpected error: {e}", exc_info=True)

    def _get_system_log_path(self) -> Path:
        """
        Constructs the path to the current day's system-wide log file.

        Returns:
            Path: The path to the system log file.
        """
        system_log_filename = f"{self.dvr_logger.log_config.app_name}_{datetime.now().strftime('%Y%m%d')}.log"
        return Path(self.dvr_logger.log_config.log_directory) / system_log_filename

    def _get_project_log_path(self) -> Path:
        """
        Constructs the path for the log file within the project's log directory.

        Returns:
            Path: The path to the project-specific log file.
        """
        return self.copy_log_path / "log.log"

    def _extract_latest_log_session(self, log_path: Path) -> Optional[str]:
        """
        Reads a log file and extracts the content of the most recent logging session 
        for the current project.

        Args:
            log_path (Path): The path to the system log file to read from.

        Returns:
            Optional[str]: The content of the last session as a string, or None if not found.
        """
        if not log_path.exists():
            self.dvr_logger.warning(f"System log file not found, cannot copy session: {log_path}")
            return None

        # Define the markers that delineate a logging session for this project
        start_marker = f"[START RUN: {self.project_identifier}]"
        end_marker = f"[END RUN: {self.project_identifier}]"
    
        # This regex captures everything between the start and end markers, including the markers themselves.
        # re.DOTALL allows '.' to match newline characters.
        pattern = f"({re.escape(start_marker)}.*?{re.escape(end_marker)})"

        content = self._find_latest_log_session_in_file(log_path, start_marker, end_marker)
        if not content:
            return None
            
        matches = re.findall(pattern, content, re.DOTALL)

        if matches:
            # Return the last match found in the file
            self.dvr_logger.info(f"Found latest log session to copy from {log_path.name}")
            return matches[-1]
        else:
            self.dvr_logger.warning(f"No log session found for project '{self.project_identifier}' in {log_path.name}")
            return None

    def _find_latest_log_session_in_file(self, file_path: Path, start_marker: str, end_marker: str, buffer_size: int = 8192) -> Optional[str]:
        """
        Reads a file backwards in chunks to efficiently find the last block of text
        between a start and end marker.

        Args:
            file_path (Path): The path to the log file.
            start_marker (str): The string marking the beginning of a log session.
            end_marker (str): The string marking the end of a log session.
            buffer_size (int): The size of each chunk to read from the file.

        Returns:
            Optional[str]: The content of the last complete session block, or None if not found.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                f.seek(0, os.SEEK_END)
                file_size = f.tell()
                chunk_end = file_size
                content = ""

                while chunk_end > 0:
                    # Calculate the start of the next chunk to read
                    chunk_start = max(0, chunk_end - buffer_size)
                    f.seek(chunk_start)
                
                    # Prepend the new chunk to the content we're searching
                    content = f.read(chunk_end - chunk_start) + content
                
                    # Check if the end marker is in the current accumulated content
                    end_pos = content.rfind(end_marker)
                    if end_pos != -1:
                        # If we found the end, now look for the corresponding start
                        start_pos = content.rfind(start_marker, 0, end_pos)
                        if start_pos != -1:
                            # We found a complete block, return it
                            # The end_pos is the start of the marker, so add its length
                            return content[start_pos : end_pos + len(end_marker)]

                    # Move to the next chunk
                    chunk_end = chunk_start
            
                # If we search the whole file and find nothing
                return None
            
        except FileNotFoundError:
            # This case is handled before calling, but good practice to have it
            self.dvr_logger.warning(f"Log file not found during search: {file_path}")
            return None
        except Exception as e:
            self.dvr_logger.error(f"Failed to read log file efficiently from {file_path}: {e}", exc_info=True)
            return None

    def _write_log_to_project_file(self, content: str, dest_path: Path):
        """
        Appends the provided content to the project's log file.

        Args:
            content (str): The log session content to write.
            dest_path (Path): The destination path of the project log file.
        """
        try:
            with open(dest_path, 'a', encoding='utf-8') as dest_file:
                dest_file.write(content + "\n") # Add a newline for separation
            self.dvr_logger.info(f"Successfully copied log session to {dest_path}")
        except IOError as e:
            self.dvr_logger.error(f"Failed to write to project log file {dest_path}: {e}", exc_info=True)

    def _custom_excepthook(self, exc_type, exc_value, exc_traceback):
        """
        Catches unhandled exceptions to ensure they are logged.

        Args:
            exc_type: The type of the exception.
            exc_value: The exception instance.
            exc_traceback: The traceback object.
        """
        self.had_unhandled_exception = True
        
        # Log the exception with full context
        self.dvr_logger.error(f"UNHANDLED EXCEPTION: {exc_traceback}")
        
        # Call original excepthook to maintain normal behavior
        self._original_excepthook(exc_type, exc_value, exc_traceback)

    def __cleanup__(self, status: Optional[str] = None):
        """
        Performs cleanup at application exit, including logging and log copying.

        Args:
            status (Optional[str]): An optional status message for the execution summary.
        """
        execution_time = time.time() - getattr(self, 'start_time', time.time())
        if status:
            self.dvr_logger.info(f"Execution Summary: Status={status}, Duration={execution_time:.2f}s")
        else:
            self.dvr_logger.info(f"Execution Summary: Status= 'Completed', Duration={execution_time:.2f}s")
        
        self.dvr_logger.info(f"[END RUN: {self.project_identifier}]")

        try:
        # Always copy logs regardless of success/failure
            self._copy_project_logs()

        except Exception as e:
            self.dvr_logger.error(f"Failed to copy logs during cleanup: {str(e)}")
        # Don't suppress exceptions - let them propagate for proper error handling
            return False
        
        if hasattr(self, 'queue_listener'):
            try:
                self.queue_listener.stop()
            except Exception:
                pass  # Don't let cleanup fail

class ExceptionManager: 
    def __init__(self):
        self.context = None

    def capture_exception_context(self):
        """
        Capture comprehensive exception context for logging and debugging.
    
        """
        # Get current exception info if not provided
        exc_type, exc_value, exc_traceback = sys.exc_info()
    

        # Get caller frame info
        frame = inspect.currentframe().f_back
        function_name = frame.f_code.co_name
        filename = frame.f_code.co_filename
        line_number = frame.f_lineno
    
        # Build context dictionary
        self.context = {
            'exception_type': exc_type.__name__ if exc_type else 'Unknown',
            'exception_message': str(exc_value) if exc_value else '',
            'function_name': function_name,
            'filename': filename,
            'line_number': line_number,
            'details': f"Type: {exc_type.__name__ if exc_type else 'Unknown'} | Function: {function_name} | Line: {line_number}",
            'traceback_lines': traceback.format_tb(exc_traceback) if exc_traceback else [],
            'full_traceback': ''.join(traceback.format_tb(exc_traceback)) if exc_traceback else ''
        }
    
        
         
        return self.context
