from enum import Enum
from typing import List, Optional, TypedDict
from datetime import datetime


class CommonColumns(Enum):
    """Columns shared by both folders and projects in Excel export"""
    UNIQUE_ID = 'unique_id'
    NAME = 'name'
    PATH = 'path'
    STATUS = 'status'
    PARENT = 'parent'

class ProjectColumns(Enum):
    """Project-specific columns for Excel export"""
    FOLDER_ID = 'folder_id'
    CREATED_DATE = 'created_date'
    LAST_UPDATED = 'last_updated'
    
class Status(Enum):
    """Status values for folders and projects"""
    ACTIVE = 'active'
    DELETED = 'deleted'
    ARCHIVED = 'archived'


class FolderColumns(Enum):
    """Folder-specific columns"""
    # Internal registry only (not exported to Excel)
    FOLDERS = 'folders'
    PROJECTS = 'projects'

class OtherConstants(Enum):
    """Miscellaneous constants"""
    DATETIME_FORMAT = '%Y%m%d_%H%M%S'
    COLUMN_KEY_REGEX = r"\[\'(.*?)\'\]"
    INDEX_REGEX = r"\[(\d+)\]"
    FIELD_REGEX = r"\['([^']+)'\]"  # Extracts 'field' from ['field']

class DeepDiffKeys(Enum):
    """
    DeepDiff output keys. Update if DeepDiff library changes these.
    """
    DICT_ITEM_ADDED = 'dictionary_item_added'  # Items present in t2 but not in t1
    DICT_ITEM_REMOVED = 'dictionary_item_removed'  # Items present in t1 but not in t2
    VALUES_CHANGED = 'values_changed'  # Items where key exists in both but values differ
    TYPE_CHANGES = 'type_changes'  # Items where data type changed
    ITERABLE_ITEM_ADDED = 'iterable_item_added'  # Items added to iterable
    ITERABLE_ITEM_REMOVED = 'iterable_item_removed'  # Items removed from iterable
    SET_ITEM_ADDED = 'set_item_added'  # Items added to set
    SET_ITEM_REMOVED = 'set_item_removed'  # Items removed from set
    REPETITION_CHANGE = 'repetition_change'  # Count of repeated items changed
    ITERABLE_ITEM_MOVED = 'iterable_item_moved'  # Items changed position
    NEW_VALUE = 'new_value'  # Sub-key in change dicts
    OLD_VALUE = 'old_value'  # Sub-key in change dicts
    NEW_TYPE = 'new_type'  # Sub-key in TYPE_CHANGES
    OLD_TYPE = 'old_type'  # Sub-key in TYPE_CHANGES


# Type definitions for internal registry structure
class ProjectDict(TypedDict):
    """Type definition for a project in the internal registry"""
    unique_id: str  # DaVinci's project unique ID
    name: str  # Project name
    status: str  # 'active', 'deleted', or 'archived'
    created_date: str  # ISO format timestamp
    last_updated: str  # ISO format timestamp


class FolderDict(TypedDict):
    """Type definition for a folder in the internal registry"""
    unique_id: str  # Base64 encoded path (or 'error' if encoding failed)
    name: str  # Folder name
    path: str  # Full folder path (e.g., 'ClientA/ProjectB')
    parent: str  # Parent folder path (empty string for root)
    status: str  # 'active', 'deleted', or 'archived'
    projects: List[ProjectDict]  # Nested projects in this folder
    folders: Optional[dict]  # Nested subfolders (from DaVinci's structure)
    created_date: str  # ISO format timestamp
    last_updated: str  # ISO format timestamp


# The internal registry is just a List[FolderDict], not wrapped in a dict
# Type alias for clarity
RegistryList = List[FolderDict]