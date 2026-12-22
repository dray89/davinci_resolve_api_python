import os
import sys
import DaVinciResolveScript as dvr_script
import importlib.util 
from datetime import datetime
from easydict import EasyDict
import subprocess
import time
from manage_projects import ProjectManager
from pprint import pformat
from easydict import EasyDict  
from config_manager import Config, ProjectConfig
from typing import Optional, List, Any, Dict, Union
from constants import ProjectColumns, FolderColumns, Status, CommonColumns

class ExistingProjectManager(ProjectManager):
    def __init__(self, config: Config):
        """
        Initializes the ExistingProjectManager to manage an existing DaVinci Resolve project.

        Args:
            config (Config, optional): A configuration object. Defaults to None.
        """
        super().__init__(config)
        self.project_name = self.project_config.PROJECT_NAME
        self.cloud_project = self.project_config.CLOUD_PROJECT
        self.project = self.load_project(project_name = self.project_name, cloud_project = self.cloud_project)    


    def get_project_last_modified_time(self, project_name: str, path_to_project_db: Union[str, os.PathLike]) -> Optional[datetime]:
        """
        Gets the last modified time from CSV registry since API method is broken.
    
        Args:
            project_name: Project name to check. Defaults to current project.
        
        Returns:
            datetime: Last modified time from registry, or None if not found.
        """
        try:
            # Works for both
            file_time = os.path.getmtime(path_to_project_db)
            converted = datetime.fromtimestamp(file_time)
        except FileNotFoundError:
            self.dvr_logger.warning(f"Attempted to retrieve last modified time but was unable to find the project.db file for {project_name}")
            return None 

        return converted

    def load_project(self, project_name: str, cloud_project: bool = False, project_path: Optional[List[str]] = None):
        """
        Loads a local or cloud project based on the provided name.

        Args:
            project_name (str): The name of the project to load. Defaults to None.
            cloud_project (bool, optional): Specifies if the project is a cloud project. Defaults to False.

        Returns:
            Project: The loaded project object, or None if the project could not be loaded.
        """
        exists = self._check_if_project_exists(project_name)
        
        #If the project is already open and the config file says not to overwrite
        if self._check_if_project_is_open(project_name):
            project = self.current_project

        # If working on an existing project, it isn't open, and you don't want to overwrite.
        elif exists and not cloud_project:
            project = self.load_local_project(project_name, project_path)
            
        #If working on a cloud project, it exists, and you don't want to create a new one
        elif exists and cloud_project:
            project = self.load_cloud_project(project_name, project_path)

        else:
            self.dvr_logger.error(f"Project {project_name} does not exist. Set CREATE_NEW_PROJECT to True in the config to create it.")
            project = None

        return project

    def set_project_name(self, project_name: str) -> bool:
        """
        Sets the name of the current project.

        Args:
            project_name (str): The new name for the project. Defaults to None.

        Returns:
            str or bool: The new project name if successful, otherwise False.
        """
        current_name = self.current_project_name
        result = self.project.SetName(project_name)
        if result:
            self.dvr_logger.info(f"[CONFIRMATION] Changed project name from {current_name} to {project_name}.")
        else:
            self.dvr_logger.error(f"Failed to set project name to {project_name}")

        return result

    @property
    def current_settings(self) -> Dict[str, Any]:
        """
        Gets the settings of the current project.

        Returns:
            dict: A dictionary of the project's settings.
        """
        return self.project.GetSetting()

    def print_project_info(self) -> None:
        """Prints information about the current project."""
        self.project.Print()

    @property
    def gallery(self):
        """
        Gets the gallery object for the project.

        Returns:
            Gallery: The gallery object.
        """
        return self.project.GetGallery()

    @property
    def media_pool(self):
        """
        Gets the media pool for the project.

        Returns:
            MediaPool: The media pool object.
        """
        return self.project.GetMediaPool()

    @property
    def preset_list(self) -> List[str]:
        """
        Gets the list of presets for the current project.

        Returns:
            list: A list of preset names.
        """
        return self.project.GetPresetList()

    @property
    def presets(self):
        """
        Gets the presets of the current project.

        Returns:
            dict: A dictionary of the project's presets.
        """
        return self.project.GetPresets()


    def refresh_lut_list(self) -> bool:
        """
        Refreshes the LUT (Look-Up Table) list for the project.

        Returns:
            bool: True if the refresh was successful, otherwise False.
        """
        return self.project.RefreshLUTList()

    def set_current_timeline(self, timeline_name):
        """
        Sets the current timeline for the project.

        Args:
            timeline_name: The timeline name.

        Returns:
            bool: True if successful, otherwise False.
        """
        result = self.project.SetCurrentTimeline(timeline_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully set current timeline.")
        else:
            self.dvr_logger.error(f"❌ Unable to set current timeline.")
        return result

    def insert_audio_to_current_track_at_playhead(self, audio_file_path: str) -> bool:
        """
        Inserts an audio file into the current audio track at the playhead position.

        Args:
            audio_file_path (str): The path to the audio file. Defaults to None.

        Returns:
            bool: True if the audio was inserted successfully, otherwise False.
        """
        result = self.project.InsertAudioToCurrentTrackAtPlayhead(audio_file_path)
        if result:
            self.dvr_logger.info(f"✅ Successfully inserted audio to current track at playhead from: {audio_file_path}")
        else:
            self.dvr_logger.error(f"❌ Unable to insert audio to current track at playhead from: {audio_file_path}")
        return result

    def load_burn_in_preset(self, preset_name: str) -> bool:
        """
        Loads a burn-in data preset for the project.

        Args:
            preset_name (str): The name of the burn-in preset to load. Defaults to None.

        Returns:
            bool: True if the preset was loaded successfully, otherwise False.
        """
        result = self.project.LoadBurnInPreset(preset_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully loaded burn-in preset: {preset_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to load burn-in preset: {preset_name}")
        return result

    def add_color_group(self, group_name: str) -> bool:
        """
        Creates a named container called a ColorGroup object that you can later assign clips to.
        Note: - It does not define any specific color values or visual attributes at creation.
              - Once you assign clips to the group, you can apply color corrections or look adjustments to that group.

        Args:
            group_name (str): The name for the new color group. Defaults to None.

        Returns:
            bool: True if the color group was added successfully, otherwise False.
        """
        result = self.current_project.AddColorGroup(group_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully added color group: {group_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to add color group: {group_name}")
        return result

    def delete_color_group(self, group_name: str) -> bool:
        """
        Deletes a color group from the project.
        -  Group-level corrections will be lost when the group is deleted.
        -  It does not delete individual-level corrections.
        Args:
            group_name (str): The name of the color group to delete. Defaults to None.

        Returns:
            bool: True if the color group was deleted successfully, otherwise False.
        """
        result = self.current_project.DeleteColorGroup(group_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully deleted color group: {group_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to delete color group: {group_name}")
        return result

    @property
    def color_groups_list(self) -> List[str]:
        """
        Gets the list of color groups in the project.

        Returns:
            list: A list of color group names.
        """
        return self.current_project.GetColorGroupsList()

    def export_current_frame_as_still(self, filename: str, file_path: Union[str, os.PathLike] ) -> bool:
        """
        Exports the current frame as a still image.

        Args:
            file_path (str): The file path to save the still image to. Defaults to None.

        Returns:
            bool: True if the frame was exported successfully, otherwise False.
        """
        if not file_path:
            file_path = os.path.join(self.project_config.GALLERY_STILLS_LOCATION, filename)

        result = self.current_project.ExportCurrentFrameAsStill(file_path)
        if result:
            self.dvr_logger.info(f"✅ Successfully exported current frame as still to: {file_path}")
        else:
            self.dvr_logger.error(f"❌ Unable to export current frame as still to: {file_path}")
        return result

    def export_project(self, project_name: str, export_path: Union[str, bytes, os.PathLike]) -> bool:
        """
        Exports a project to a .drp file. This file can be used for backup or for sharing with other users.

        Args:
            project_name (str): The name of the project to export. Defaults to None.
            export_path (str | bytes | os.PathLike): The destination file path for the .drp file. Defaults to None.

        Returns:
            bool: True if the project was exported successfully, False otherwise.
        """
        result = self.pm.ExportProject(project_name, export_path)
        if result:
            self.dvr_logger.info(f"Successfully Exported Project: {project_name} to {export_path}")
        else:
            self.dvr_logger.error(f"Failed to Export Project: {project_name} to {export_path}")
        return result

    def archive_project(self, project_name: str) -> bool:
        """
        Archives a project to a specified path. The archive includes project metadata and media references.

        Args:
            project_name (str): The name of the project to archive. Defaults to None.

        Returns:
            bool: True if the project was archived successfully, False otherwise.
        """
        result = self.pm.ArchiveProject(project_name)
        if result:
            self.dvr_logger.info(f"Successfully Archived Project: {project_name}")
            return True
        else:
            self.dvr_logger.error(f"Failed to Archive Project: {project_name}")
            return False

    def import_cloud_project(self, import_path: str | bytes | os.PathLike):
        """
        Imports a cloud project from a given path. This is for projects stored in a DaVinci Resolve cloud database.

        Args:
            import_path (str | bytes | os.PathLike): The file path of the project to import. Defaults to None.

        Returns:
            bool: True if the project was imported successfully, False otherwise.
        """
        result = self.pm.ImportCloudProject(import_path)
        if not result:
            self.dvr_logger.error(f"Failed to Import Cloud Project from: {import_path}")
        return result

    def import_project(self, import_path: Union[str, bytes, os.PathLike]) -> bool:
        """
        Imports a local project from a .drp file into the current database.

        Args:
            import_path (str | bytes | os.PathLike): The file path of the project to import. Defaults to None.

        Returns:
            bool: True if the project was imported successfully, False otherwise.
        """
        result = self.pm.ImportProject(import_path)
        if not result:
            self.dvr_logger.error(f"Failed to Import Project from: {import_path}")
        return result


    def restore_cloud_project(self, project_name: str) -> bool:
        """
        Restores a cloud project from a backup. This requires a cloud database connection.

        Args:
            project_name (str): The name of the cloud project to restore. Defaults to None.

        Returns:
            bool: True if the project was restored successfully, False otherwise.
        """
        result = self.pm.RestoreCloudProject(project_name)
        if not result:
            self.dvr_logger.error(f"Failed to Restore Cloud Project: {project_name}")
        return result

    def restore_project(self, project_name: str, import_path: Union[str, bytes, os.PathLike]) -> bool:
        """
        Restores a local project from a backup file (.drp).

        Args:
            project_name (str): The name of the project to restore. Defaults to None.
            import_path (str | bytes | os.PathLike): The path to the project backup file. Defaults to None.

        Returns:
            bool: True if the project was restored successfully, False otherwise.
        """
        result = self.pm.RestoreProject(project_name, import_path)
        if result:
            self.dvr_logger.info(f"Successfully Restored Project: {project_name} from {import_path}")
        else:
            self.dvr_logger.error(f"Failed to Restore Project: {project_name} from {import_path}")
        return result

    @property
    def unique_id(self):
        """
        Gets the unique ID of the current project. This ID is a persistent identifier within the Resolve database.

        Returns:
            str: The unique ID of the project.
        """
        return self.current_project.GetUniqueId()

class ProjectCreationManager(ProjectManager):
    def __init__(self, config):
        """
        Initializes the ProjectCreationManager to handle the creation of new DaVinci Resolve projects.

        Args:
            config (Config): A configuration object.
        """
        super().__init__(config)
        if self.project_config.CREATE_NEW_PROJECT:
            self.project_settings = self.project_config.project_creation_settings
            self.project_creation_manager(project_name = self.project_config.PROJECT_NAME,
                                           create_new = self.project_config.CREATE_NEW_PROJECT,
                                           project_creation_settings = self.project_settings,
                                           preset = self.project_config.PROJECT_PRESET,
                                           apply_settings = self.project_config.APPLY_SETTINGS,
                                           cloud_project = self.project_config.CLOUD_PROJECT,
                                           create_folders = self.project_config.CREATE_FOLDERS,
                                           folder_structure = self.project_config.FOLDER_STRUCTURE)

    def project_creation_manager(self, project_name:str, 
                                       create_new:bool, 
                                       project_creation_settings:Dict[str, Any], 
                                       preset:str,
                                       apply_settings:bool,
                                       cloud_project:bool,
                                       create_folders:bool = False,
                                       folder_structure:Optional[List[str]] = None
                                       ):
        """
        Manages project creation based on configuration settings.

        This method orchestrates project creation by checking configuration flags for creating new local or cloud projects,
        applying presets, and setting project-specific settings.

        Args:
            project_name (str): The name of the project to create.
            create_new (bool): Flag to create a new project. Defaults to None.
            project_creation_settings (dict): Dictionary of settings to apply to the new project. Defaults to None.
            preset (str): The name of the preset to apply. Defaults to None.
            apply_settings (bool): Flag to apply the creation settings. Defaults to None.
            cloud_project (bool): Flag to specify if the project is a cloud project. Defaults to None.

        Returns:
            Project or None: The created project object if successful, otherwise None.
        """
        if create_folders and folder_structure:
            self.create_folder_structure(folder_structure)

        result = self.navigate_to_folder(folder_structure)
        if not result:
            return 

        if cloud_project and create_new:
            project = self.create_cloud_project(project_name)

        elif create_new:
            project = self.create_project(project_name)

        else:
            return None

        if project:
            if preset not in ["", None, False]:
                self.apply_preset(preset)

            if apply_settings and project_creation_settings:
                self.set_settings(project_creation_settings)
            
            self.save_project(project_name)
        
        return project

    def apply_preset(self, preset_name: str) -> bool:
        """
        Applies a preset to the current project.

        Args:
            preset_name (str): The name of the preset to apply. Defaults to None.

        Returns:
            bool: True if the preset was applied successfully, otherwise False.
        """
        result = self.current_project.SetPreset(preset_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully set preset to: {preset_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to set preset to: {preset_name}")
        return result

    def set_settings(self, project_creation_settings: Dict[str, Any]) -> None:
        """
        Applies a dictionary of settings to the current project.

        Args:
            project_creation_settings (dict): A dictionary where keys are setting names and values are the values to set. Defaults to None.
        """
        #TODO: PROXY DIR
        for key, value in project_creation_settings.items():
            try:
                result = self.current_project.SetSetting(key, value)
            except Exception as e:
                self.dvr_logger.error(f"❌ Exception setting {key} to {value}: {e}")
                result = False

            if result:
                self.dvr_logger.info(f"✅ Successfully set setting for {key} to value {value}")
            else:
                self.dvr_logger.error(f"❌ Unable to set setting for {key} with value {value}")

    def create_folder_structure(self, folder_structure: List[str]) -> bool:
        """
        Creates a hierarchical folder structure in the Project Manager.
        Args:
            folder_structure (list): A list of folder names representing the hierarchy. Defaults to None.
        Returns:
            bool: True if the folder structure was created successfully, otherwise False.
        """
        self.goto_root_folder()

        opened = True #If folder structure is empty, return True (assumes root folder)

        for folder_name in folder_structure:
            
            exists = self.check_if_folder_exists_in_current_folder(folder_name)

            if not exists:
                created = self.create_folder(folder_name)
            
            opened = self.open_folder(folder_name)
            
            if not opened:
                break

        return opened
