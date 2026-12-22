    
from enum import Enum
from genericpath import exists
from math import e
from re import I
from tkinter import E, SE
from typing import Any, Dict, List
from datetime import datetime
import os
from pathlib import Path
from utilities import check_if_path_exists, _make_directory
from pprint import pformat
from typing import Optional, List, Dict, Any, Union
from constants import ProjectColumns, Status, FolderColumns, CommonColumns, OtherConstants, DeepDiffKeys
import shutil
import atexit
import json
from deepdiff import DeepDiff
import re
import base64
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
import copy
from functools import reduce
from operator import getitem

class ProjectRegistryManager:
    def __init__(self, config):
        self.dvr_logger = config._dvr_logger
        self.log_dir = self.dvr_logger.log_config.log_directory
        self.client_registry_path = config.PROJECT_REGISTRY_DIR or self.dvr_logger.copy_log_path
        self.timestamp = datetime.now().isoformat()

        # Single unified registry - flat list of folder dicts with nested projects
        self.working_registry_path = os.path.join(self.log_dir, 'registry.json')
        self.saved_json_registry = self._load_registry(self.working_registry_path)

        atexit.register(self._write_registries)

    def _load_registry(self, working_registry_path: os.PathLike):
        """Load registries from disk into memory at startup, filtering out deleted items"""
        if not check_if_path_exists(os.path.dirname(working_registry_path)):
            return []

        try:
            with open(working_registry_path, 'r') as f:
                registry = json.load(f)
                if not registry:
                    return []

                # Filter out deleted items so saved_json_registry only has active items
                return self._filter_deleted_items(registry)

        except Exception as e:
            self.dvr_logger.error(f"Error loading registries: {e}")
            return []

    def _write_registry(self, working_registry_path: os.PathLike, directory_structure: list[Dict[str, Any]]):
        # Write projects
        _make_directory(working_registry_path)

        try:
            with open(working_registry_path, 'w') as f:
                json.dump(directory_structure, f, indent=2)
                return True

        except Exception as e:
            self.dvr_logger.error(f"Error writing project registry to JSON at path {working_registry_path}: {e}")
            return False

