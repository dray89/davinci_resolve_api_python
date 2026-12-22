import os
import sys 
import DaVinciResolveScript as dvr_script
from easydict import EasyDict
import time
from typing import Optional, List, Callable, Any
from headless_mode import DavinciResolve
from davinci_logger import DVRLoggerMixin, DVREventType
from pathlib import Path

class ScriptApp:
    """
    A singleton class to manage the connection to the DaVinci Resolve Scripting API.
    It handles the initialization and provides methods to interact with the Resolve application.
    """
    _instance = None
    _initialized = False

    def __new__(cls, config: Any):
        """
        Implements the singleton pattern to ensure only one instance of ScriptApp exists.

        Args:
            config_file_path (os.PathLike, optional): The path to the configuration file. Defaults to None.

        Returns:
            ScriptApp: The singleton instance of the class.
        """
        if not cls._instance:
            cls._instance = super().__new__(cls)
            
        return cls._instance


    def __init__(self,  config: Any):
        """
        Initializes the ScriptApp and connects to the DaVinci Resolve Script API.

        This method handles launching DaVinci Resolve (if in headless mode) and establishing
        a connection to the scripting interface.

        Args:
            config_file_path (os.PathLike, optional): Path to the configuration file. Defaults to None.
        """
        if ScriptApp._initialized:
            return
        self.config = config
        self.davinci = DavinciResolve(config)
        self.dvr_logger = self.config._dvr_logger
        self.bmd = dvr_script
        self.resolve = self.connect_script_app()
        ScriptApp._initialized = True

    def connect_script_app(self) -> Optional[object]:
        """
        Connects to the DaVinci Resolve Script API with a polling mechanism.

        It repeatedly attempts to get the script app object until it succeeds or a timeout is reached.

        Returns:
            Optional[object]: The Resolve script object if successful, otherwise None.
        """
        resolve = self._polling_loop_with_timeout(self._script_app)
        if not resolve:
            self.dvr_logger.error("Failed to connect to DaVinci Resolve Script App. Ensure DaVinci Resolve is running and the environment variables RESOLVE_SCRIPT_API and RESOLVE_SCRIPT_LIB are set correctly.")
        else:
            self.dvr_logger.info(f"Initialized Resolve object {resolve}")
        
        return resolve 

    def _polling_loop_with_timeout(self, check_function: Callable, timeout: int = 60, interval: int = 5) -> Any:
        """
        Repeatedly calls a function until it returns a truthy value or a timeout occurs.

        Args:
            check_function (Callable): The function to call in each iteration.
            timeout (int, optional): The total time in seconds to keep polling. Defaults to 60.
            interval (int, optional): The time in seconds to wait between polls. Defaults to 5.

        Returns:
            Any: The result of the check_function if successful, otherwise False.
        """
        start = time.time()
        while time.time() - start < timeout:
            resolve = check_function()
            if resolve:
                return resolve
            time.sleep(interval)
        return False

    def _script_app(self, app_name: str = "Resolve") -> Optional[object]:
        """
        Gets the DaVinci Resolve Script App object from the API.

        Args:
            app_name (str, optional): The name of the script app to connect to. Defaults to "Resolve".

        Returns:
            Optional[object]: The script app object if found, otherwise None.
        """
        script_app = self.bmd.scriptapp(app_name)
        return script_app

    def delete_layout_preset(self, preset_name: str) -> bool:
        """
        Deletes a UI layout preset by its name.

        Args:
            preset_name (str): The name of the layout preset to delete.

        Returns:
            bool: True if the preset was deleted successfully, False otherwise.
        """
        try:
            result = self.resolve.DeleteLayoutPreset(preset_name)
            if result:
                self.dvr_logger.info(f"Deleted layout preset: {preset_name}")
            else:
                self.dvr_logger.warning(f"Failed to delete layout preset: {preset_name}. It may not exist.")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when deleting layout preset {preset_name} with error {e}", exception = e)
            return False
    
    def export_burn_in_preset(self, preset_name: str, file_path: os.PathLike) -> bool:
        """
        Exports a data burn-in preset to a file.

        Args:
            preset_name (str): The name of the burn-in preset to export.
            file_path (os.PathLike): The destination file path for the exported preset.

        Returns:
            bool: True if the export was successful, False otherwise.
        """
        try:
            result = self.resolve.ExportBurnInPreset(preset_name, file_path)
            if result:
                self.dvr_logger.info(f"Exported burn-in preset '{preset_name}' to '{file_path}'")
            else:
                self.dvr_logger.warning(f"Failed to export burn-in preset '{preset_name}' to '{file_path}'")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when exporting burn-in preset {preset_name} to {file_path} with error {e}", exception = e)
            return False
       
    def check_if_resolve_connected(self) -> bool:
        """
        Checks if the connection to the Resolve scripting API is active.

        Returns:
            bool: True if the resolve object is not None, False otherwise.
        """
        if self.resolve:
            return True
        else:
            self.dvr_logger.warning("Resolve object is not connected.")
            return False

    def export_layout_preset(self, preset_name: str, file_path: os.PathLike) -> bool:
        """
        Exports a UI layout preset to a file.

        Args:
            preset_name (str): The name of the layout preset to export.
            file_path (os.PathLike): The destination file path for the exported preset.

        Returns:
            bool: True if the export was successful, False otherwise.
        """
        try:
            result = self.resolve.ExportLayoutPreset(preset_name, file_path)
            if result:
                self.dvr_logger.info(f"Exported layout preset '{preset_name}' to '{file_path}'")
            else:
                self.dvr_logger.warning(f"Failed to export layout preset '{preset_name}' to '{file_path}'")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when exporting layout preset {preset_name} to {file_path} with error {e}", exception = e)
            return False

    def export_render_preset(self, preset_name: str, file_path: os.PathLike) -> bool:
        """
        Exports a render preset to a file.

        Args:
            preset_name (str): The name of the render preset to export.
            file_path (os.PathLike): The destination file path for the exported preset.

        Returns:
            bool: True if the export was successful, False otherwise.
        """
        try:
            result = self.resolve.ExportRenderPreset(preset_name, file_path)
            if result:
                self.dvr_logger.info(f"Exported render preset '{preset_name}' to '{file_path}'")
            else:
                self.dvr_logger.warning(f"Failed to export render preset '{preset_name}' to '{file_path}'")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when exporting render preset {preset_name} to {file_path} with error {e}", exception = e)
            return False

    def fusion(self) -> Optional[object]:
        """
        Returns the Fusion object, providing access to the Fusion page API.

        Returns:
            Optional[object]: The Fusion object if successful, otherwise None.
        """
        try:
            fusion = self.resolve.Fusion()
            if fusion:
                self.dvr_logger.info("Accessed Fusion object from Resolve.")
            else:
                self.dvr_logger.warning("Failed to access Fusion object from Resolve.")
            return fusion
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when accessing Fusion object with error {e}", exception = e)


    @property
    def current_page(self) -> Optional[str]:
        """
        Gets the name of the currently active page in the DaVinci Resolve UI.

        Returns:
            Optional[str]: The name of the current page (e.g., "media", "edit"), or None on failure.
        """
        try:
            page = self.resolve.GetCurrentPage()
            if page:
                self.dvr_logger.info(f"Current page in Resolve: {page}")
            else:
                self.dvr_logger.warning("Failed to get current page in Resolve.")
            return page
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when getting current page with error {e}", exception = e)


    @property
    def keyframe_mode(self) -> Optional[str]:
        """
        Gets the current keyframe mode for Color page corrections.

        Returns:
            Optional[str]: The current keyframe mode ("All" or "Color"), or None on failure.
        """
        try:
            mode = self.resolve.GetKeyframeMode()
            if mode:
                self.dvr_logger.info(f"Current keyframe mode in Resolve: {mode}")
            else:
                self.dvr_logger.warning("Failed to get keyframe mode in Resolve.")
            return mode
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when getting keyframe mode with error {e}", exception = e)


    @keyframe_mode.setter
    def keyframe_mode(self, mode: str):
        """
        Sets the keyframe mode for Color page corrections.

        Args:
            mode (str): The keyframe mode to set ("All" or "Color").
        """
        try:
            result = self.resolve.SetKeyframeMode(mode)
            if result:
                self.dvr_logger.info(f"Set keyframe mode to: {mode}")
            else:
                self.dvr_logger.warning(f"Failed to set keyframe mode to: {mode}. It may be an invalid mode.")
            
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when setting keyframe mode to {mode} with error {e}", exception = e)

    @property
    def media_storage(self) -> Optional[object]:
        """
        Gets the Media Storage object, providing access to media files and folders.

        Returns:
            Optional[object]: The Media Storage object if successful, otherwise None.
        """
        try:
            media_storage = self.resolve.GetMediaStorage()
            if media_storage:
                self.dvr_logger.info("Accessed Media Storage object from Resolve.")
            else:
                self.dvr_logger.warning("Failed to access Media Storage object from Resolve.")
            return media_storage
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when accessing Media Storage object with error {e}", exception = e)


    @property
    def product_name(self) -> Optional[str]:
        """
        Gets the product name (e.g., "DaVinci Resolve Studio").

        Returns:
            Optional[str]: The product name string, or None on failure.
        """
        try:
            product_name = self.resolve.GetProductName()
            if product_name:
                self.dvr_logger.info(f"DaVinci Resolve Product Name: {product_name}")
            else:
                self.dvr_logger.warning("Failed to get DaVinci Resolve Product Name.")
            return product_name
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when getting product name with error {e}", exception = e)


    @property
    def version(self) -> Optional[int]:
        """
        Gets the version of DaVinci Resolve as an integer.

        Returns:
            Optional[int]: The version number (e.g., 18010005), or None on failure.
        """
        try:
            version = self.resolve.GetVersion()
            if version:
                self.dvr_logger.info(f"DaVinci Resolve Version: {version}")
            else:
                self.dvr_logger.warning("Failed to get DaVinci Resolve Version.")
            return version
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when getting version with error {e}", exception = e)

    @property
    def version_string(self) -> Optional[str]:
        """
        Gets the version of DaVinci Resolve as a string.

        Returns:
            Optional[str]: The version string (e.g., "18.1.0"), or None on failure.
        """
        try:
            version_string = self.resolve.GetVersionString()
            if version_string:
                self.dvr_logger.info(f"DaVinci Resolve Version String: {version_string}")
            else:
                self.dvr_logger.warning("Failed to get DaVinci Resolve Version String.")
            return version_string
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when getting version string with error {e}", exception = e)

    def import_burn_in_preset(self, file_path: os.PathLike) -> bool:
        """
        Imports a data burn-in preset from a file.

        Args:
            file_path (os.PathLike): The path to the preset file to import.

        Returns:
            bool: True if the import was successful, False otherwise.
        """
        try:
            result = self.resolve.ImportBurnInPreset(file_path)
            if result:
                self.dvr_logger.info(f"Imported burn-in preset from '{file_path}'")
            else:
                self.dvr_logger.warning(f"Failed to import burn-in preset from '{file_path}'")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when importing burn-in preset from {file_path} with error {e}", exception = e)
            return False

    def import_layout_preset(self, file_path: os.PathLike) -> bool:
        """
        Imports a UI layout preset from a file.

        Args:
            file_path (os.PathLike): The path to the preset file to import.

        Returns:
            bool: True if the import was successful, False otherwise.
        """
        try:
            result = self.resolve.ImportLayoutPreset(file_path)
            if result:
                self.dvr_logger.info(f"Imported layout preset from '{file_path}'")
            else:
                self.dvr_logger.warning(f"Failed to import layout preset from '{file_path}'")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when importing layout preset from {file_path} with error {e}", exception = e)
            return False

    def import_render_preset(self, file_path: os.PathLike) -> bool:
        """
        Imports a render preset from a file.

        Args:
            file_path (os.PathLike): The path to the preset file to import.

        Returns:
            bool: True if the import was successful, False otherwise.
        """
        try:
            result = self.resolve.ImportRenderPreset(file_path)
            if result:
                self.dvr_logger.info(f"Imported render preset from '{file_path}'")
            else:
                self.dvr_logger.warning(f"Failed to import render preset from '{file_path}'")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when importing render preset from {file_path} with error {e}", exception = e)
            return False

    def load_layout_preset(self, preset_name: str) -> bool:
        """
        Loads and applies a UI layout preset.

        Args:
            preset_name (str): The name of the layout preset to load.

        Returns:
            bool: True if the preset was loaded successfully, False otherwise.
        """
        try:
            result = self.resolve.LoadLayoutPreset(preset_name)
            if result:
                self.dvr_logger.info(f"Loaded layout preset: {preset_name}")
            else:
                self.dvr_logger.warning(f"Failed to load layout preset: {preset_name}. It may not exist.")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when loading layout preset {preset_name} with error {e}", exception = e)
            return False

    def open_page(self, page_name: str) -> bool:
        """
        Switches to the specified page in the DaVinci Resolve UI.

        Args:
            page_name (str): The name of the page to open (e.g., "media", "edit", "color").

        Returns:
            bool: True if the page was opened successfully, False otherwise.
        """
        try:
            result = self.resolve.OpenPage(page_name)
            if result:
                self.dvr_logger.info(f"Opened page: {page_name}")
            else:
                self.dvr_logger.warning(f"Failed to open page: {page_name}. It may not exist.")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when opening page {page_name} with error {e}", exception = e)
            return False

    def Print(self, message: str):
        """
        Prints a message to the DaVinci Resolve console window.

        Args:
            message (str): The message to print.
        """
        try:
            self.resolve.Print(message)
            self.dvr_logger.info(f"Printed message to DaVinci Resolve console: {message}")
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when printing message '{message}' with error {e}", exception = e)

    def Quit(self) -> bool:
        """
        Quits the DaVinci Resolve application.

        Returns:
            bool: True if the command was sent successfully.
        """
        try:
            result = self.resolve.Quit()
            self.dvr_logger.info("Quit DaVinci Resolve application.")
            self._initialized = False
            return True

        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when quitting DaVinci Resolve with error {e}", exception = e)
            return False

    def save_layout_preset(self, preset_name: str) -> bool:
        """
        Saves the current UI layout as a preset.

        Args:
            preset_name (str): The name to give the new layout preset.

        Returns:
            bool: True if the preset was saved successfully, False otherwise.
        """
        try:
            result = self.resolve.SaveLayoutPreset(preset_name)
            if result:
                self.dvr_logger.info(f"Saved layout preset: {preset_name}")
            else:
                self.dvr_logger.warning(f"Failed to save layout preset: {preset_name}.")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when saving layout preset {preset_name} with error {e}", exception = e)
            return False

    def set_high_priority(self) -> bool:
        """
        Sets the DaVinci Resolve process to a high CPU priority.

        Returns:
            bool: True if the priority was set successfully, False otherwise.
        """
        try:
            result = self.resolve.SetHighPriority()
            if result:
                self.dvr_logger.info("Set DaVinci Resolve process to high priority.")
            else:
                self.dvr_logger.warning("Failed to set DaVinci Resolve process to high priority.")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when setting high priority with error {e}", exception = e)
            return False

    def update_layout_preset(self, preset_name: str) -> bool:
        """
        Updates an existing UI layout preset with the current layout.

        Args:
            preset_name (str): The name of the layout preset to update.

        Returns:
            bool: True if the preset was updated successfully, False otherwise.
        """
        try:
            result = self.resolve.UpdateLayoutPreset(preset_name)
            if result:
                self.dvr_logger.info(f"Updated layout preset: {preset_name}")
            else:
                self.dvr_logger.warning(f"Failed to update layout preset: {preset_name}. It may not exist.")
            return result
        except Exception as e:
            self.dvr_logger.error(f"An unexpected error occurred when updating layout preset {preset_name} with error {e}", exception = e)
            return False

