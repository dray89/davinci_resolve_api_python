import importlib.util
import sys
from pathlib import Path
from enum import Enum
from abc import ABC, abstractmethod
from davinci_logger import DVRLoggerMixin, DVREventType
from datetime import datetime  
from easydict import EasyDict 
import os
from utilities import is_python_file, check_if_path_exists, OperatingSystem
from enum import Enum
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, get_type_hints, Dict, Any, Set, List, Optional, Type
from types import ModuleType 
from pprint import pformat

class ConfigType(Enum):
    """Types of configurations supported."""
    PROJECT = "project"
    RENDER = "render"
    TIMELINE = "timeline"
    COLOR = "color"
    AUDIO = "audio"
    SYSTEM = "system"

class Config:
    def __init__(self, config_file_path: os.PathLike = None):
        """
        Initializes the Config object, loading settings from the specified file.
        This method runs only once due to the singleton implementation.

        Args:
            config_file_path (os.PathLike, optional): The path to the configuration file. Defaults to None.
        """
        self._dvr_logger = DVRLoggerMixin(config_file_path).dvr_logger
        self._config: Dict[str, Any] = EasyDict()
        self._config_file_path: str = Path(config_file_path)
        self._timestamp: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._date: str = datetime.now().strftime("%Y-%m-%d")
        self._invalid_parameters = EasyDict()

        #Module Specific Configurations
        '''
        Module specific configurations have been added as dataclasses for maintainability. 
        If a user wants to remove or add to the configuration, it can easily be done here and everything is already organized by module. 
        You explicitly know what modules depend on what variables.
        '''


    def _check_file_path(self, config_file_path: os.PathLike) -> bool:
        """
        Validates the provided configuration file path to ensure it exists and is a .py file.

        Args:
            config_file_path (os.PathLike): The path to the configuration file.

        Raises:
            ValueError: If the path is None, empty, or not a .py file.
            FileNotFoundError: If the file does not exist at the given path.

        Returns:
            bool: True if the file path is valid.
        """
        if not config_file_path:
            self._dvr_logger.error("config_file_path cannot be None or empty")
            raise ValueError("config_file_path cannot be None or empty")
        
        if not is_python_file(config_file_path):
            self._dvr_logger.error(f"Config file must be a .py file: {config_file_path}")
            raise ValueError(f"Config file must be a .py file: {config_file_path}")

        if not check_if_path_exists(path=config_file_path):
            self._dvr_logger.error(f"Config file does not exist in path: {config_file_path}")
            raise FileNotFoundError(f"Config file not found: {config_file_path}")
        
        return True

    def _load_config(self, config_file_path: os.PathLike) -> Dict[str, Any]:
        """
        Loads a Python configuration file as a module and stores its variables.

        Args:
            config_file_path (os.PathLike): The path to the configuration file.

        Returns:
            Dict[str, Any]: A dictionary containing the loaded configuration variables.
        """
        self._check_file_path(config_file_path)
        
        # Load the config file as a module
        config_module = self._load_module_from_path(config_file_path)

        config = self._make_config_dict(config_module)    
        
        self._dvr_logger.info(f"✅ Imported {len(config)} items into config manager from {os.path.basename(config_file_path)}")

        self._config.update(config)
        
        return config  


    def _make_config_dict(self, module: ModuleType) -> Dict[str, Any]:
        """
        Creates a dictionary from a module's attributes, excluding private/dunder ones.

        Args:
            module (ModuleType): The module from which to extract attributes.

        Raises:
            ValueError: If the provided module is None.

        Returns:
            Dict[str, Any]: A dictionary of the module's public attributes.
        """
        # Store all config variables and functions
        if not module:
            self._dvr_logger.error("Module is None")
            raise ValueError("Module cannot be None")

        config = {name: getattr(module, name)
                        for name in dir(self.__class__)
                        if not name.startswith('_')}

        config = EasyDict(config)

        return config

    def _load_module_from_path(self, file_path: os.PathLike, filename: str = "config") -> ModuleType:
        """
        Loads a Python module dynamically from a given file path.

        Args:
            file_path (os.PathLike): The full path to the Python file.
            filename (str, optional): The name to assign to the loaded module. Defaults to "config".

        Raises:
            ImportError: If the module specification cannot be created from the file path.

        Returns:
            ModuleType: The loaded module object.
        """
        try:
            spec = importlib.util.spec_from_file_location(filename, file_path)
            if spec is None:
                raise ImportError(f"Could not create spec for {file_path}")
        
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        except Exception as e:
            self._dvr_logger.critical(f"Failed to load config file: {file_path}", exception=e)
    

    def _reload_config(self) -> Dict[str, Any]:
        """
        Reloads the configuration from the original file path.

        Returns:
            Dict[str, Any]: A dictionary containing the reloaded configuration.
        """
        config = self._load_config(self.config_file_path)
        self._dvr_logger.info("[INFO] Reloaded configuration.")
        return config

    def _get(self, key: str, default: Any = None) -> Any:
        """
        Safely retrieves a value from the configuration.

        Args:
            key (str): The key of the configuration value to retrieve.
            default (Any, optional): The default value to return if the key is not found. Defaults to None.

        Returns:
            Any: The value associated with the key, or the default value if not found.
        """
        return self._config.get(key, default)

    def _validate(self, property_obj: Any, type_hint: Type) -> bool:
        """
        Validates if a given object matches the specified type hint.
        Supports Union types (e.g., str | None).

        Args:
            property_obj (Any): The object to validate.
            type_hint (Type): The type hint to validate against.

        Returns:
            bool: True if the object is an instance of the type hint, False otherwise.
        """
        from typing import get_origin, get_args, Union

        # Handle Union types (e.g., str | None, str | bytes | os.PathLike)
        origin = get_origin(type_hint)
        if origin is Union:
            return any(
                isinstance(property_obj, arg) if isinstance(arg, type) else type(property_obj) is arg
                for arg in get_args(type_hint)
            )

        # Handle regular types
        if isinstance(type_hint, type):
            return isinstance(property_obj, type_hint)

        return False    

    @staticmethod
    def _attribute_type_hints(class_obj: Any) -> Dict[str, Type]:
        """
        Gets a dictionary of attribute names and type hints from a class object.

        Args:
            class_obj (Any): The class object to inspect.

        Returns:
            Dict[str, Type]: A dictionary mapping attribute names to their type hints.
        """
        return {k: v for k, v in get_type_hints(class_obj.__class__).items()
                if not k.startswith("_")}

    def _set_attribute_values(self, class_obj: Any):
        """
        Validates and sets attributes on a given class object based on the loaded configuration.

        Args:
            class_obj (Any): The class object instance whose attributes will be set.

        Returns:
            Dict[str, Any]: A dictionary of invalid attributes and the reasons for failure.
        """
        """Validate all config domains and return a summary"""

        

        class_name = class_obj.__class__.__name__
        temp_dict = EasyDict()

        for attr_name, type_hint in self._attribute_type_hints(class_obj).items():

            if not hasattr(class_obj, attr_name):
                temp_dict[attr_name] = "Attribute not defined on dataclass"
                continue

            default = getattr(class_obj, attr_name)
            new_value = self._get(attr_name, default)

            if new_value == default:
                continue # No change, skip validation

            try:
                result = self._validate(new_value, type_hint)
                if result:
                    setattr(class_obj, attr_name, new_value)
                else:
                    temp_dict[attr_name] = f"Expected type {type_hint}, got {type(new_value)}: {new_value}"

            except Exception as e:
                self._dvr_logger.error(f"Error setting attribute {attr_name} in {class_name}", exception=e)
                temp_dict[attr_name] = e
        
        if temp_dict.get(class_name, None):
            self._invalid_parameters[class_name] = temp_dict
            message = f"The following attributes could not be set for {class_name}:\n{self._invalid_parameters[class_name]}"
            self._dvr_logger.info(message)


@dataclass
class InitializationConfig(Config):
    HEADLESS_MODE: bool = False
    CREATE_NEW_PROJECT: bool = False
    PROJECT_REGISTRY_DIR: str | bytes | os.PathLike | None = None

    def __init__(self, config_file_path):
        super().__init__(config_file_path)
        self.init_config = self._load_config(config_file_path)
        self._set_attribute_values(class_obj = self)
        self.init_config.update({'dvr_logger': self._dvr_logger})

@dataclass
class ProjectConfig(Config):
    """
    A data class holding configuration settings related to DaVinci Resolve projects.
    """
    PROJECT_NAME: str | None = None
    CLOUD_PROJECT: bool = False
    PROJECT_PRESET: str | None = None
    APPLY_SETTINGS: bool = False
    GALLERY_STILLS_LOCATION: str | bytes | os.PathLike | None = None
    CACHE_DIR: str | bytes | os.PathLike | None = None
    PROJECT_LOCATION: str | bytes | os.PathLike | None = None
    CREATE_FOLDERS: bool = False
    FOLDER_STRUCTURE: list | None = None

    def __init__(self, config_file_path):
        super().__init__(config_file_path)
        self.project_config = self._load_config(config_file_path)
        self._set_attribute_values(class_obj = self)
        print("Folder Structure:", self.FOLDER_STRUCTURE)
        if self.APPLY_SETTINGS:
            self.project_creation_settings = self._get_project_creation_settings()

    def _get_project_creation_settings(self) -> Dict[str, Any]:
        """
        Generates a dictionary of project creation settings based on the current configuration.
        Keys with None values are removed.

        Returns:
            Dict[str, Any]: A dictionary formatted for DaVinci Resolve's project creation API.
        """
        PROJECT_CREATION_SETTINGS = {     "colorGalleryStillsLocation" : self.GALLERY_STILLS_LOCATION,
                                          'perfCacheClipsLocation': self.CACHE_DIR,
                                          'projectMediaLocation': self.PROJECT_LOCATION if not self.CLOUD_PROJECT else None,
                                          'cloudProjectMediaLocation': self.PROJECT_LOCATION if self.CLOUD_PROJECT else None,
                                    } if self.APPLY_SETTINGS else {}

        for key, value in list(PROJECT_CREATION_SETTINGS.items()):

            if value is None:
                PROJECT_CREATION_SETTINGS.pop(key)

        message = f"Project Creation Settings:\n{pformat(PROJECT_CREATION_SETTINGS)}"
        self._dvr_logger.info(message)
        return PROJECT_CREATION_SETTINGS

@dataclass
class TimelineConfig(Config):
    """
    A data class holding configuration settings for DaVinci Resolve timelines.
    """
    timeline_name: str | None = None
    timeline_resolution: str | None = None
    timeline_framerate: str | None = None
    timeline_start_timecode: str | None = None
    timeline_audio_sample_rate: str | None = None
    timeline_audio_bit_depth: str | None = None
    timeline_video_format: str | None = None
    timeline_video_field_order: str | None = None
    timeline_video_pixel_aspect_ratio: str | None = None
    timeline_video_codec: str | None = None
    timeline_color_space: str | None = None
    timeline_gamma: str | None = None

    def __init__(self, config_file_path):
        super().__init__(config_file_path)
        self._set_attribute_values()
        
@dataclass
class RenderConfig(Config):
    """
    A data class holding configuration settings for DaVinci Resolve render jobs.
    """
    render_directory: str | None = None
    render_format: str | None = None
    render_codec: str | None = None
    render_resolution: str | None = None
    render_framerate: str | None = None
    render_audio_sample_rate: str | None = None
    render_audio_bit_depth: str | None = None
    render_video_bitrate: str | None = None
    render_audio_bitrate: str | None = None
    render_file_naming_convention: str | None = None

    def __init__(self, config_file_path):
        super().__init__(config_file_path)
        self._set_attribute_values()
