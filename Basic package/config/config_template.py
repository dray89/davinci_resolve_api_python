import os
from datetime import datetime

#Client info
CLIENT_NAME = "Velvet Cacao"
CLIENT_TYPE = None #agency, brand, individual

#INITIALIZATION SETTINGS
HEADLESS_MODE = True  # Run without GUI (DaVinci Resolve Studio only)

# The program will try to launch Resolve in headless mode if HEADLESS_MODE is True. 
# Set it as an environment variable (DAVINCI_RESOLVE_PATH). 
# If you do not want to launch Resolve in headless mode, set HEADLESS_MODE = False.


# =============================================================================
# PROJECT MANAGEMENT SETTINGS
# =============================================================================
# Basic project info
PROJECT_NAME = "velvet-cacao_4"
PROJECT_DESCRIPTION = "Commercial for Velvet Cacao"
TYPE = "social_media_marketing"  # commercial, social_media_marketing, social_media_content, cinema, livestream
STAGE = "preview"   #preview or final
PLATFORM = "youtube"  # youtube, instagram, facebook, tiktok, vimeo, tv, other

#Directories

BASE_DIR = r"G:/My Drive/Davinci"
PROJECT_LOCATION = os.path.join(BASE_DIR, PROJECT_NAME)  # None = default location, or specify path
OUTPUT_DIR = os.path.join(PROJECT_LOCATION, "output")  # None = default location, or specify path

# Directory structure
INPUT_DIR = os.path.join(PROJECT_LOCATION, "input")
OUTPUT_DIR = os.path.join(PROJECT_LOCATION, "output")
PROXY_DIR = os.path.join(OUTPUT_DIR, "proxies")
CACHE_DIR = os.path.join(PROJECT_LOCATION, "cache")
TEMP_DIR = os.path.join(PROJECT_LOCATION, "temp")
BACKUP_DIR = os.path.join(PROJECT_LOCATION, "backups")

GALLERY_STILLS_LOCATION = os.path.join(OUTPUT_DIR,"gallery_stills")

# Project Settings
'''
It is highly recommended to apply settings at the time of project creation because some settings cannot be changed later.
'''
CLOUD_PROJECT = False  # True or False
CREATE_NEW_PROJECT = True         # Create new project each time
APPLY_SETTINGS = True if CREATE_NEW_PROJECT else False # Apply project settings on creation
PROJECT_PRESET = "TYPICAL" #Add presets as needed and create logic
PROXY = True # True or False


# Timeline settings
TIMELINE_NAME = "Velvet_Cacao_Timeline_v1"
WIDTH = "1920"         # Possible values: 3840, 1920, 1280, 720, 640
HEIGHT = "1080"        # Possible values: 2160, 1080, 720, 480, 360
ASPECT_RATIO = int(WIDTH) / int(HEIGHT)  # 16:9, 4:3, 1:1, 9:16
CREATE_NEW_TIMELINE = True        # Create new timeline each time
IMPORT_CLIPS = True

#Render Settings
    
if PLATFORM == 'youtube':
    # Use a predefined render preset
    RENDER_PRESET = "Custom YouTube"
elif PLATFORM=='tiktok':
    RENDER_PRESET = 'TikTok - Standard'
else:
    RENDER_PRESET =None

#Transition Settings
ADD_TRANSITIONS = True                  # Add transitions between clips. If true and impact unspecified, defaults to "Non-Additive Dissolve"
TRANSITION_IMPACT = "memory"           # Type of visual effect from the transition. Options: movement, memory. Need to add more based on transitions.

#Optional Settings 
MARKIN = None #FRAME NUMBERS TO EXPORT A SEGMENT OF THE TIMELINE. IF NONE, EXPORTS ENTIRE TIMELINE
MARKOUT = None
EXPORT_ALPHA = False #FOR TRANSPARENT EXPORTS.

# =============================================================================
# FILE SYSTEM SETTINGS
# =============================================================================

# File specifications
VIDEO_FILES = []  # Specific files, or empty for auto-detection in a project specific input directory to grab all clips in an order according to number prefixes
AUDIO_FILES = []  # Specific files, or empty for auto-detection in a project specific input directory to grab all clips in an order according to number prefixes
SUPPORTED_VIDEO_EXTENSIONS = [".mp4", ".mov", ".avi", ".mkv", ".m4v", ".mxf", ".r3d", ".braw", ".dng"]
SUPPORTED_AUDIO_EXTENSIONS = [".wav", ".aif", ".mp3", ".m4a", ".aac", ".flac"]
SUPPORTED_IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".tiff", ".tif", ".exr", ".dpx", ".cin"]

# File handling
IGNORE_HIDDEN_FILES = True             # Skip files starting with . or _
MIN_FILE_SIZE_MB = 0.1                 # Skip files smaller than this
MAX_FILE_SIZE_GB = 50.0                # Skip files larger than this

# =============================================================================
# PROJECT SETTINGS (Master Settings Tab)
# =============================================================================

# Timeline 
SCALE_MODE = "scaleToFit"                      # "Fit", "Fill", "Crop", "Stretch"
FIELD_PROCESSING = "Progressive"        # "Progressive", "Upper Field First", "Lower Field First"
VIDEO_BIT_DEPTH = "10-bit"             # "8-bit", "10-bit", "12-bit"
DEFAULT_STILL_DURATION = "200"            # Duration in frames for still images
AUDIO_CHANNELS = "2"                      # Number of audio channels (2, 4, 6, 8, 16)
AUDIO_SAMPLE_RATE = "48000"               # Audio sample rate (48000, 44100, 96000)
AUDIO_BIT_DEPTH = "24"                    # Audio bit depth (16, 24, 32)
FRAME_RATE_CONVERSION = 'opticalFlow'       # "Project", "Clip", "Optical Flow", "Frame Blend"
OPTICAL_FLOW_QUALITY = 'speedWarpBetter'     # "Faster", "Better", "Reverse"
SAVE_THUMBS = '1'



