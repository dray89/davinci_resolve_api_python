from multiprocessing import Value
import os
import sys
import DaVinciResolveScript as dvr_script
import importlib.util 
from datetime import datetime, timedelta
from easydict import EasyDict
import subprocess
import time
import argparse
from initialize_resolve import ScriptApp
from config_manager import ProjectConfig
from typing import Optional, Any, List, Dict, Union, ValuesView
from constants import ProjectColumns, FolderColumns, Status, CommonColumns
from database_manager import ProjectRegistryManager
import base64
from utilities import _make_directory, OperatingSystem
import sqlite3
import json

class ProjectManager:

    def __init__(self, config: Optional[Any] = None):
        """
        Initializes the ProjectManager, which is responsible for managing projects in DaVinci Resolve.
        This class provides an interface to the DaVinci Resolve API for project-related operations.

        Args:
            config (object, optional): A configuration object containing project settings and a logger. 
                                     It is expected to have `project_config` and `_dvr_logger` attributes. Defaults to None.
        """
        self.dvr_logger = config._dvr_logger
        self._script_app = ScriptApp(config)
        self.resolve = self._script_app.resolve
        self.os_helper = OperatingSystem()
        self.timestamp = datetime.now().isoformat()
        self.project_config = config.project_config
        self.project_config.CREATE_NEW_PROJECT = config.CREATE_NEW_PROJECT
        self.pm = self.get_project_manager()

    def get_project_manager(self):
        """
        Retrieves the project manager object from the DaVinci Resolve instance. This is the entry point for most project operations.

        Returns:
            ProjectManager: The project manager object provided by the Resolve API.
        """
        pm = self.resolve.GetProjectManager()
        if pm:
            self.dvr_logger.info("Successfully Connected to Project Manager")
        else:
            self.dvr_logger.error("Failed to Connect to Project Manager")
        return pm

    #############################################################################################
    ####################### #Project Identification Methods #####################################
    #############################################################################################

    def get_unique_id(self, project_path: str):
        """
        Gets the unique ID for a given project name.

        Args:
            project (Project): The DaVinci Resolve project object.

        Returns:
            str: The unique ID of the specified project.
        """
        project = self.load_local_project(project_path)
        return project.GetUniqueId()

    #############################################################################################
    ####################### SAFETY CHECKS #######################################################
    #############################################################################################
    def _check_if_project_exists(self, project_name: str) -> bool:
        """
        Checks if a project with the given name exists anywhere in the database by searching the scanned project list.

        Args:
            project_name (str): The name of the project to search for.

        Returns:
            bool: True if the project exists, False otherwise.
        """
        if any(p[CommonColumns.NAME.value] == project_name for p in self.project_list):
            return True
        else:
            self.dvr_logger.info(f"Project does not exist: {project_name}")
            return False

    def _check_for_current_project(self) -> bool:
        """
        Checks if there is a project currently open in DaVinci Resolve.

        Returns:
            bool: True if a project is open, False otherwise.
        """
        if self.current_project:
            return True
        else:
            self.dvr_logger.info("No project is currently open.")
            return False 

    def _check_if_project_exists_in_current_folder(self, project_name: str, folder: Optional[str] = None) -> bool:
        """
        Checks if a project exists in the currently active folder, optionally within a specific subfolder.

        Args:
            project_name (str): The name of the project to check. Defaults to None.
            folder (Optional[str], optional): The folder to check within. Defaults to None, checking the current folder.

        Returns:
            bool: True if the project exists in the specified location, False otherwise.
        """

        if project_name in self.project_list_in_current_folder:
            return True
        else:
            self.dvr_logger.info(f"Project does not exist: {project_name}")
            return False
       
    def _check_if_project_is_open(self, project_name: str) -> bool:
        """
        Checks if a specific project is the currently open project by comparing names.

        Args:
            project_name (str): The name of the project to check. Defaults to None.

        Returns:
            bool: True if the specified project is open, False otherwise.
        """
        if self.current_project_name == project_name:
            return True
        else:
            self.dvr_logger.info(f"Project is not open: {project_name}")
            return False


    def _check_if_folder_exists_in_current_folder(self, folder_name: str) -> bool:
        """
        Checks if a folder with the given name exists in the current directory.

        Args:
            folder_name (str): The name of the folder to check. Defaults to None.

        Returns:
            bool: True if the folder exists, False otherwise.
        """
        if folder_name in self.folder_list_in_current_folder:
            return True
        else:
            self.dvr_logger.info(f"Folder does not exist: {folder_name}")
            return False

    #############################################################################################
    ####################### PROPERTIES  #########################################################
    #############################################################################################

    @property
    def current_folder_name(self) -> str:
        """
        Gets the name of the current folder in the project manager.

        Returns:
            str: The name of the current folder. Returns 'Root' if at the root level.
        """
        result = self.pm.GetCurrentFolder()
        if not result:  # Empty string means root
            return "Root"
        return result

    @property
    def folder_list_in_current_folder(self) -> List[str]:
        """
        Gets a list of folder names within the current folder.

        Returns:
            list: A list of strings, where each string is a folder name.
        """
        result = self.pm.GetFolderListInCurrentFolder()
        return result

    @property
    def folders_dictionary_in_current_folder(self) -> Dict:
        """
        Gets folder objects within the current folder.

        Returns:
            list: A list of folder objects from the Resolve API.
        """
        result = self.pm.GetFoldersInCurrentFolder()
        return result

    @property
    def project_dictionaries_in_current_folder(self):
        """
        Gets project names within the current folder in the Project Manager.

        Returns:
            dict: A dictionary of project names in the current folder
        """
        result = self.pm.GetProjectsInCurrentFolder()
        return result

    @property
    def project_list_in_current_folder(self) -> List[str]:
        """
        Gets a list of project names in the current folder of the Project Manager.

        Returns:
            list: A list of strings, where each string is a project name.
        """
        result = self.pm.GetProjectListInCurrentFolder()
        return result

    def get_projects_in_dir(self):
        projects_path = self.os_helper.get_resolve_projects_path()
        # Get all project folders
        if projects_path:
            try:
                project_folders = [f for f in projects_path.iterdir() if f.is_dir()]
            except Exception as e:
                self.dvr_logger.error(f"Failed to list project directories: {e}")
                return []

        return project_folders

    @property
    def project_list(self):
        
        project_folders = self.get_projects_in_dir()
        if project_folders:
        # Just the names
            project_names = [f.name for f in project_folders]
            return project_names
        else:
            return []

    @property
    def current_project(self):
        """
        Gets the currently open project object.

        Returns:
            Project or None: The current project object, or None if no project is open.
        """
        '''
        Get Current Project if one is open or return none if one is not currently open
        '''
        current_project = self.pm.GetCurrentProject()
        if current_project:
            self.dvr_logger.info(f"Current Project: {self.current_project_name}")
        return current_project

    @property
    def current_project_name(self) -> str:
        """
        Gets the name of the currently open project.

        Returns:
            str: The name of the current project as a string.
        """
        project_name = self.pm.GetCurrentProject().GetName()
        return project_name

    @property
    def current_folder_path(self) -> str:
        """
        Gets the full path of the current folder by traversing upwards to the root.
        This is a safe operation that restores the original folder location after execution.
        
        Returns:
            str: The full path of the current folder (e.g., "Client A/Project B").
        """
        # 1. Start with an empty list to hold the parts of the path.
        path_segments = []
        
        # 2. Loop by repeatedly getting the current folder name and moving to its parent.
        while True:
            current_folder_name = self.current_folder
            
            # 3. If the folder name is empty, we've reached the root. Stop the loop.
            if not current_folder_name:
                break
                
            # 4. Add the current folder's name to the beginning of our list.
            path_segments.insert(0, current_folder_name)
            
            # 5. Navigate up one level. If we can't, we're at the root.
            result = self.goto_parent_folder()
            if not result:
                break

        # 6. Join the path segments to create the full path string.
        full_path = "/".join(path_segments)
        
        # 7. IMPORTANT: Navigate back to the original folder to restore the state.
        self.navigate_to_folder(path_segments)
        
        return full_path

    #############################################################################################
    ####################### CLOSE PROJECTS ######################################################
    #############################################################################################

    def _close_specific_project(self, project_name: str):
        """
        Closes a specific project by name. The project does not need to be the currently active one.

        Args:
            project_name (str): The name of the project to close. Defaults to None.

        Returns:
            bool: True if the project was closed successfully, False otherwise.
        """
        result = self.pm.CloseProject(project_name)
        if result:
            self.dvr_logger.info("Successfully Closed Project:", project_name)
        return result

    def _close_current_project(self) -> Optional[bool]:
        """
        Closes the currently open project, if one is open.

        Returns:
            bool: True if the project was closed successfully, False otherwise.
        """
        if self.current_project:
            result = self.pm.CloseProject(self.current_project_name)
            if not result:
                self.dvr_logger.info("Failed to close Current Project")
            return result
        return True #If no project is open, consider it "successfully closed"

    def _close_project(self, project_name: Optional[str] = None) -> bool:
        """
        Closes a project. If a name is provided, it closes that specific project. Otherwise, it closes the current project.

        Args:
            project_name (str, optional): The name of the project to close. Defaults to None.

        Returns:
            bool: True if a project was closed successfully, False otherwise.
        """
        if project_name:
            result = self._close_specific_project(project_name)
        else:
            result = self._close_current_project()
        if not result:
            result = False
        return result  #Return true if either method was successful

    #############################################################################################
    ####################### DELETE OR SAVE PROJECTS #############################################
    #############################################################################################
    def delete_project(self, project_name: str) -> Optional[bool]:
        """
        Deletes a project. If the project is open, it attempts to close it first by opening another project.

        Args:
            project_name (str): The name of the project to delete. Defaults to None.

        Returns:
            bool: True if the project was deleted successfully, False otherwise. Returns None if project does not exist.
        """
        if not self._check_if_project_exists(project_name):
                self.dvr_logger.info(f"Cannot Delete. Project does not exist: {project_name}.")
                return 

        result = self.pm.DeleteProject(project_name)
        if not result and self._check_if_project_is_open(project_name):
            # Get other project names (excluding the one being deleted)
            alt_project = self.projects_in_current_folder[0]
            close_result = self._close_project(project_name) or self.load_local_project(alt_project)

            if close_result:
                result = self.pm.DeleteProject(project_name)
            else:
                result = False
                self.dvr_logger.error(f"Failed to Delete Project: {project_name}.")

        return result

    # Save Project
    def save_project(self) -> bool:
        """
        Saves the current project. It checks if the project exists and is open before attempting to save.

        Args:
            project_name (str): The name of the project to check against before saving. Defaults to None.

        Returns:
            bool: True if the project was saved successfully, False otherwise.
        """
        project_name = self.current_project_name

        result = self.pm.SaveProject(project_name)
        if result:
            return True

        self.dvr_logger.info(f"Failed to Save {project_name}")

        return False

    #############################################################################################
    ####################### CREATE PROJECTS #####################################################
    #############################################################################################

    def create_cloud_project(self, project_name: str, project_path: str):
        """
        Creates a new cloud project. It first checks if a project with the same name already exists.

        Args:
            project_name (str): The name for the new cloud project. Defaults to None.

        Returns:
            Project or bool: The created or existing project object if successful, otherwise False.
        """

        result = self._check_for_project_before_creation(project_name)
        if result:
            return result #Return existing project if found
                
        project = self.pm.CreateCloudProject(project_name)
        if project and self.current_project_name == project_name:
            self.dvr_logger.info("Successfully Created Cloud Project")
        else:
            self.dvr_logger.error("Failed to Create Cloud Project")
        return result

    def create_project(self, project_name: str):
        """
        Creates a new local project. If a project with the same name exists, it may be loaded instead.

        Args:
            project_name (str): The name for the new project. Defaults to None.

        Returns:
            Project: The created or existing project object, or None if creation failed.
        """
        project = self.pm.CreateProject(project_name)
        self.save_project(project_name)

        if project and self.current_project_name == project_name:
            self.dvr_logger.info(f"✅ Created project: {project_name}")
        else:
            self.dvr_logger.error(f"❌ Failed to create project: {project_name}")

        return project 

    #############################################################################################
    ####################### OPEN PROJECTS ######################################################
    #############################################################################################
    def load_cloud_project(self, project_name: str, project_path: List[str]):
        """
        Loads a project from the cloud, making it the currently active project.

        Args:
            project_name (str): The name of the cloud project to load. Defaults to None.

        Returns:
            Project: The loaded project object if successful, None otherwise.
        """
        result = self.navigate_to_folder(project_path) 
      
        if not result:
            return False

        result = self.pm.LoadCloudProject(project_name)
        if not result:
            self.dvr_logger.error("Failed to Load Cloud Project")
        return result

    def load_local_project(self, project_name: str, project_path: str = None):
        """
        Loads a local project from the current database, making it the active project.

        Args:
            project_name (str): The name of the local project to load. Defaults to None.

        Returns:
            Project: The loaded project object if successful, None otherwise.
        """
        if project_path:
            result = self.navigate_to_folder(project_path) 
        
            if not result:
                return False

        result = self.pm.LoadProject(project_name)

        if not result:
            self.dvr_logger.error(f"Failed to load project: {project_name}")
        return result

    #############################################################################################
    ####################### DATABASE MANAGEMENT #################################################
    #############################################################################################
    def get_project_metadata(self, db_path: Union[str, os.PathLike], field: str):
        """Open a DaVinci Resolve Project.db file"""
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            cursor.execute(f"SELECT {field} FROM SM_Project")
            field_value = cursor.fetchall()

            conn.close()
            return field_value

        except sqlite3.Error as e:
            self.dvr_logger.error(f"Database error reading {db_path}: {e}")
            return None
        except Exception as e:
            self.dvr_logger.error(f"Unexpected error reading project metadata: {e}")
            return None

    @property
    def current_database(self) -> Dict[str, Any]:
        """
        Gets information about the current database (e.g., name, type).

        Returns:
            dict: A dictionary containing details about the current database.
        """
        result = self.pm.GetCurrentDatabase()
        return result

    @property
    def database_list(self) -> List[Dict[str, Any]]:
        """
        Gets a list of all available databases that DaVinci Resolve can connect to.

        Returns:
            list: A list of dictionaries, each representing a database.
        """
        result = self.pm.GetDatabaseList()
        return result

    @current_database.setter
    def current_database(self, database_name: str):
        """
        Sets the current database by name. This will disconnect from the current database and connect to the new one.

        Args:
            database_name (str): The name of the database to set as current. Defaults to None.
        """
        result = self.pm.SetCurrentDatabase(database_name)
        if result:
            self.dvr_logger.info(f"Successfully Set Current Database to: {database_name}")
        else:
            self.dvr_logger.error(f"Failed to Set Current Database to: {database_name}")

    #############################################################################################
    ####################### GENERAL FOLDER MANAGEMENT ###########################################
    #############################################################################################
    def get_parent_folder(self) -> Optional[str]:
        """
        Gets the parent folder of the current folder.

        Returns:
            Optional[str]: The name of the parent folder if found, None otherwise.
        """

        folder_name = self.current_folder

        result = self.goto_parent_folder()

        if result:
            parent_folder = self.current_folder 
            self.open_folder(folder_name)
            return parent_folder
        else:
            return None


    def create_folder(self, folder_name: str, path_to_folder: str) -> bool:
        """
        Creates a new folder.

        Args:
            folder_name (str): The name of the folder to create. Defaults to None.
            path_to_folder (str): The path where the folder should be created. Defaults to None.

        Returns:
            bool: True if the folder was created successfully, False otherwise.
        """
        if not path_to_folder:
            result = self.pm.CreateFolder(folder_name)
        else:
            navigated = self.navigate_to_folder(path_to_folder)
            if navigated:
                result = self.pm.CreateFolder(folder_name)

        if not result:
            self.dvr_logger.error(f"Failed to Create Folder: {folder_name}")
            return False

        return result

    def delete_folder(self, folder_name: str, path_to_folder: str) -> bool:
        """
        Deletes a folder from the current project manager location. The folder must be empty.

        Args:
            folder_name (str): The name of the folder to delete. Defaults to None.

        Returns:
            bool: True if the folder was deleted successfully, False otherwise.
        """
        if not path_to_folder:
            result = self.pm.DeleteFolder(folder_name)
        else:
            navigated = self.navigate_to_folder(path_to_folder)
            if navigated:
                result = self.pm.DeleteFolder(folder_name)

        if not result:
            self.dvr_logger.error(f"Failed to Delete Folder: {folder_name}")
            return False
        return result

    ########################################################################################
    ####################### PROJECT METADATA MANAGEMENT ####################################
    ########################################################################################


    def _write_project_metadata(self, metadata: Dict[str, Any]):
        """
        Write metadata file for a project.

        Args:
            metadata
        """
        metadata_path = self.os_helper._get_local_app_data_folder()
        try:
            import json
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)

        except Exception as e:
            self.dvr_logger.error(f"Failed to write project metadata: {e}")

    def _read_project_metadata(self, project_name: str, project_unique_id: str) -> Optional[Dict[str, Any]]:
        """
        Read metadata for a project. Tries our metadata file first, then falls back to DaVinci's Project.db timestamps.

        Args:
            project_name: Name of the project
            project_unique_id: Unique ID of the project

        Returns:
            dict or None: Project metadata with timestamps
        """
        davinci_project_path = self.os_helper._get_davinci_project_path(project_name)
        if davinci_project_path:
            try:
                metadata = self.project_object(project_name)
                return metadata

            except Exception as e:
                self.dvr_logger.error(f"Failed to read DaVinci project timestamps: {e}")

        return None

    ########################################################################################
    ####################### DIRECTORY STRUCTURE BUILDING ###################################
    ########################################################################################


    def _delimit_path_string(self, full_path: str, delimiter: str = '/') -> List[str]:
        """
        Splits a path string into a list of individual folder names.

        Args:
            full_path (str): The path string to split (e.g., "Folder/SubFolder").
            delimiter (str, optional): The delimiter to split the string by. Defaults to '/'.

        Returns:
            list: A list of folder names.
        """
        #Split the path string into a list of individual folder names.
        path_segments = list(filter(None, full_path.split(delimiter)))
        return path_segments

    def navigate_to_folder(self, path_to_folder: list | str) -> bool:
        """
        Navigates to a specific folder in the Project Manager using a full path string or a list of path segments.

        Args:
            path_to_folder (list | str): The target folder path (e.g., "Client A/Project B/Renders" or ["Client A", "Project B"]).
            delimiter (str, optional): The character used to separate folders in the path. Defaults to '/'.

        Returns:
            bool: True if navigation was successful, False if any part of the path does not exist.
        """
        if path_to_folder and isinstance(path_to_folder, str):
            path_to_folder = self._delimit_path_string(path_to_folder)
        else:
            return self.goto_root_folder() # Nothing to navigate to, just go to root.

        self.goto_root_folder()

        # 3. Loop through each segment and descend one level at a time.
        for folder_name in path_to_folder:
            # Here we use the API's single-level open_folder method.
            result = self.open_folder(folder_name)
            if not result:
                # 4. If any folder in the chain doesn't exist, fail immediately.
                self.dvr_logger.error(f"Failed to enter folder '{folder_name}'. Path does not exist. Navigation Failed.")
                # Go back to root for a clean state before exiting.
                self.goto_root_folder()
                return False
                
        self.dvr_logger.info("Navigation successful. Currently in target folder.")
        return True

    def goto_parent_folder(self) -> bool:
        """
        Navigates to the parent folder in the project manager. This has no effect if already at the root.

        Returns:
            bool: True if navigation was successful, False otherwise (e.g., at root).
        """
        result = self.pm.GotoParentFolder()
        if not result:
            self.dvr_logger.error("Failed to Go to Parent Folder")
        return result

    def goto_root_folder(self) -> bool:
        """
        Navigates to the root folder in the project manager.

        Returns:
            bool: True if navigation was successful, False otherwise.
        """
        result = self.pm.GotoRootFolder()
        if not result:
            self.dvr_logger.error("Failed to Go to Root Folder")
        return result

    def open_folder(self, folder_name: str) -> bool:
        """
        Opens a folder by name in the project manager, making it the current folder.

        Args:
            folder_name (str): The name of the folder to open. Defaults to None.

        Returns:
            bool: True if the folder was opened successfully, False otherwise.
        """
        result = self.pm.OpenFolder(folder_name)
        if not result:
            self.dvr_logger.error(f"Failed to Open Folder: {folder_name}")
        return result

    @property
    def project_info_in_current_folder(self) -> Dict[str, Any]:
        """
        Recursively scans and reads the folder hierarchy from the current level downwards.

        Returns:
            dict: A nested dictionary representing the folder structure, including projects at each level.
                    Example: {'projects': [...], 'folders': {'Client A': {'projects': [...], 'folders': None}}}
        """

        # 1. Get BOTH projects and folders at the current level.
        projects_in_this_folder = self.projects_in_current_folder #returns list of project objects

        projects = []
        for project in projects_in_this_folder:
            project_object = self.project_object(project)
            projects.append(project_object)

        return projects

    def folder_info_in_current_folder(self):
        folders_in_this_folder = self.folder_list_in_current_folder

        folders = []

        for folder in folders_in_this_folder:
            folder_object = self.folder_object(folder)
            folders.append(folder_object)

        return folders

    @property
    def folders_in_root(self) -> List[str]:
        """
        Extracts the list of folder names directly under the root from the nested map.
        Args:
            nested_map (dict): The complete nested directory structure map.
        """
        current_folder_path = self.current_folder_path
        if current_folder_path:
            result = self.goto_root_folder()
        else:
            result = True

        if result:
            folders_in_root = self.folders_in_current_folder

        if current_folder_path:
            self.navigate_to_folder(current_folder_path)

        return folders_in_root

    def _has_subfolders(self, folder_metadata: Dict):
        result = not folder_metadata | FolderColumns.FOLDERS.value not in folder_metadata | folder_metadata.get(FolderColumns.FOLDERS.value, None) is None
        if not result:
            return False
        else:
            return True

    def get_project_created_date(self, project_name):
        return self.os_helper.get_project_created_date(project_name)

    def get_project_last_modified_time(self, project_name):
        return self.os_helper.get_project_last_modified_date(project_name)

    def get_project_status(self, project_name):
        last_modified = self.get_project_last_modified_time(project_name)
        if last_modified < datetime.now() - timedelta(weeks=2):
            return Status.ACTIVE.value
        else:
            return Status.ARCHIVED.value

    def project_object(self, project_name: str):
            path = self._find_project_folder_paths_by_name(project_name)
            project_dict = {
                CommonColumns.UNIQUE_ID.value: self.get_unique_id( project_name),
                CommonColumns.NAME.value: project_name,
                CommonColumns.PATH.value: path,
                CommonColumns.PARENT.value: self.get_parent_folder(), #ToDo
                CommonColumns.STATUS.value: self.get_project_status(project_name),
                ProjectColumns.CREATED_DATE.value: self.get_project_created_date(project_name), 
                ProjectColumns.LAST_UPDATED.value: self.get_project_last_modified_time(project_name)
            }
            return project_dict

    def folder_object(self, folder_name: str):
        # 3. CREATE THE UNIFIED OBJECT
        # Create the flat object for the current folder and add the projects list to it.
        path = self.get_folder_path()
        folder_object = {
            CommonColumns.UNIQUE_ID.value: self.folder_path_to_id(path) if path else "Root",
            CommonColumns.NAME.value: folder_name,
            CommonColumns.PARENT.value: self.get_parent_folder() if path else None,
            CommonColumns.PATH.value: path if path else "Root",
            CommonColumns.STATUS.value: Status.ACTIVE.value,
            FolderColumns.PROJECTS.value: self.get_projects_with_metadata(),
            FolderColumns.FOLDERS.value: self.get_folders_in_current_folder()

        }
        return folder_object

    ##############################################################################################
    ######################## ENCODE/DECODE FOLDER PATHS AS UNIQUE ID METADATA ####################
    ##############################################################################################

    @staticmethod
    def folder_path_to_id(folder_path: str) -> str:
        """Convert folder path to base64-encoded ID"""
        if not folder_path:  # Handle root/empty path
            folder_path = "Root"
        try:
            encoded = base64.b64encode(folder_path.encode('utf-8'))
        except Exception as e:
            encoded = base64.b64encode("error".encode('utf-8'))
        return encoded.decode('utf-8')
    
    @staticmethod
    def id_to_folder_path(folder_id: str) -> str | None:
        """Convert base64 ID back to folder path"""
        decoded = base64.b64decode(folder_id.encode('utf-8'))
        path = decoded.decode('utf-8')
        
        if path == 'error':
            return None
        elif path == "Root":
            return ""

        return path