import os
import sys 
import DaVinciResolveScript as dvr_script
import importlib.util 
from datetime import datetime
from easydict import EasyDict
import subprocess
import time
import argparse
from project import Project

class Media(Project):
    def __init__(self, config_file_path=None):
        super().__init__(config_file_path)
        print("MediaPool.__init__ running, config =", self.config_file_path)
        globals().update(self.config)
        self.media_pool = None
        self.video_file_paths = None
        self.timeline = None
        self.timeline_name = None
       
        if IMPORT_CLIPS:
            self.video_file_paths = self.get_video_file_paths()
        
    def get_file_dates(self, file_path=None):
        """Get creation and modification dates for a file"""
        if not os.path.exists(file_path):
            return None, None
        # Get file stats
        stat = os.stat(file_path)
        # Creation time (Windows: st_ctime, Unix: st_birthtime if available)
        creation_time = stat.st_ctime
        # Modification time
        modification_time = stat.st_mtime
        # Convert to readable datetime objects
        creation_date = datetime.fromtimestamp(creation_time)
        modification_date = datetime.fromtimestamp(modification_time)
        return creation_date, modification_date
    
    def get_video_file_paths(self, video_files=None):
        """Get video files from input directory"""
        global VIDEO_FILES
        if video_files:
            VIDEO_FILES = VIDEO_FILES.append(video_files)
            return video_files #If you want to provide your own list of sorted video files, you don't need this function unless you want to sort video files
        elif VIDEO_FILES:
            return VIDEO_FILES #Same as above
        elif self.config and not video_files: #If you want to just pass an input directory with isolated video files with number prefixes, this function will sort them for you
            # Use the config if available and video_files list not provided
            self.get_media_pool()
            video_files = self.get_video_files()
            print("Video files to import:", video_files)
            sorted_files = self.sort_files_by_number(video_files) #Sort files by embedded numbers in filename
            self.video_file_paths = sorted_files
            return sorted_files #Returns a list of file paths

    def sort_files_by_number(self, file_paths):
        """Sort files by embedded numbers in filename"""
        def extract_number_from_filename(filepath):
            filename = os.path.basename(filepath)
            import re
            # Look for leading numbers like '01_', '02_', etc.
            match = re.search(r'^(\d+)_', filename)
            if match:
                return int(match.group(1))
            # Fallback pattern for '_1.mp4', '_2.mp4' etc.
            match = re.search(r'_(\d+)\.', filename)
            if match:
                return int(match.group(1))
            # Last fallback to filename
            return filename

        sorted_files = sorted(file_paths, key=extract_number_from_filename)
        print(f"📋 Files sorted by embedded numbers:")
        for i, file_path in enumerate(sorted_files, 1):
            filename = os.path.basename(file_path)
            print(f"   {i}: {filename}")
        return sorted_files
    
    def import_clips(self, file_paths):
        imported_clips = {}
        for position, file_path in enumerate(file_paths, start=1):
            filename = os.path.basename(file_path)
            # Import single file
            imported_clip = self.import_media(file_path)
            imported_clips[position] = imported_clip
        return imported_clips 

    def import_and_add_clips(self, file_paths=None, timeline=None):
        if IMPORT_CLIPS:
            if self.timeline:
                timeline = self.timeline
            elif not self.timeline and not timeline:
                timeline = self.current_project.GetCurrentTimeline()
            if self.video_file_paths:
                file_paths = self.video_file_paths
            if self.video_file_paths is None and file_paths is None:
                file_paths = self.get_video_files()

            if not timeline:
                print("No Timeline")
                return None
            if not file_paths:
                print("No filepaths")
                return None

            imported_clips = self.import_clips(file_paths)
            clip_positions = self.add_clips(imported_clips)
            # Print final clip position summary
            print(f"\n📋 Timeline Clip Positions in '{self.timeline_name}':")
            for position in range(1, len(clip_positions) + 1):
                clip_name = next((name for name, pos in clip_positions.items() if pos == position), "Unknown")
                print(f"   Position {position}: {clip_name}")
            
            return clip_positions

    def add_clips(self, imported_clips):
        clip_positions = {}
        """Add imported clips to timeline in order"""
        for position, imported_clip in imported_clips.items():
            if imported_clip and len(imported_clip) > 0:
                clip = imported_clip[0]
                
                # Add to timeline
                success =  self.append_to_timeline([clip])
                
                if success:
                    clip_name = clip.GetName()
                    clip_positions[clip_name] = position
                    print(f"   ✅ Added clip {position}: {clip_name}")
                else:
                    print(f"   ❌ Failed to add clip {position}: {imported_clip}")
            else:
                print(f"   ❌ Failed to import clip: Position: {position}, Clip: {imported_clip}")
        return clip_positions

    def get_media_pool(self):
        try:
            self.media_pool = self.current_project.GetMediaPool()
        except Exception as e:
            self.close_project()
            self.open_project()
            self.media_pool = self.current_project.GetMediaPool()
        if self.media_pool:
            print("Successfully Connected to Media Pool", self.media_pool)
        else:
            print("Failed to Connect to Media Pool")

    def get_video_files(self):
        """Get video files based on configuration"""
        if VIDEO_FILES:
            # Use specifically listed files
            existing_files = []
            for file_path in VIDEO_FILES:
                if os.path.exists(file_path):
                    existing_files.append(file_path)
                elif VERBOSE_LOGGING:
                    print(f"Warning: Specified file not found: {file_path}")
            return existing_files
        else:
            # Auto-detect all videos in directory
            return self.get_all_video_files()
    
    def get_all_video_files(self):
        '''
        defaults = {MIN_FILE_SIZE_MB=0, MAX_FILE_SIZE_GB=25, VERBOSE_LOGGING=True, 
                            IGNORE_HIDDEN_FILES=True, SUPPORTED_VIDEO_EXTENSIONS=['mov', 'mp4']}
        '''
        """Auto-detect all video files in INPUT_DIR"""
        path_name="Media File Input Directory"
        result = self._check_if_path_exists(INPUT_DIR, path_name=path_name)
        if not result:
            print("It is recommended that you include the correct path to your intended media files in your configuration file.")
            INPUT_DIR = self._prompt_for_path(path_name=path_name)
            if not INPUT_DIR:
                print("[BAD PATH] Failed to obtain a valid media input directory.")
                return []
        video_files = []
        for file in os.listdir(INPUT_DIR):
            file_path = os.path.join(INPUT_DIR, file)
        
            # Skip hidden files if configured
            if IGNORE_HIDDEN_FILES and (file.startswith('.') or file.startswith('_')):
                continue
            
            # Check file extension
            if any(file.lower().endswith(ext) for ext in SUPPORTED_VIDEO_EXTENSIONS):
                video_files.append(file_path)
    
        # Sort files based on configuration
        if SORT_FILES_BY == "name":
            video_files.sort(reverse=(SORT_ORDER == "descending"))
        elif SORT_FILES_BY == "date_created":
            video_files.sort(key=lambda f: os.path.getctime(f), reverse=(SORT_ORDER == "descending"))
        elif SORT_FILES_BY == "date_modified":
            video_files.sort(key=lambda f: os.path.getmtime(f), reverse=(SORT_ORDER == "descending"))
        elif SORT_FILES_BY == "size":
            video_files.sort(key=lambda f: os.path.getsize(f), reverse=(SORT_ORDER == "descending"))
        return video_files

    def create_stereo_clip(self):
        stereo_clip = self.media_pool.CreateStereoClip()
        return stereo_clip 

    def move_clips(self):
        result = self.media_pool.MoveClips()
        return result

    def delete_clips(self):
        result = self.media_pool.DeleteClips()
        return result

    def unlink_clips(self):
        result = self.media_pool.UnlinkClips()
        return result

    def relink_clips(self):
        result = self.media_pool.RelinkClips()
        return result

    def append_to_timeline(self, clip):
        result = self.media_pool.AppendToTimeline(clip)
        return result

    def create_timeline_from_clips(self):
        result = self.media_pool.CreateTimelineFromClips(self.video_file_paths)
        if result:
            print("Successfully created timeline from clips")
        else:
            print("Failed to create timeline from clips")
        return result 

    def delete_timelines(self):
        result = self.media_pool.DeleteTimelines()
        return result

    def auto_sync_audio(self):
        result = self.media_pool.AutoSyncAudio()
        return result

    def export_metadata(self):
        result = self.media_pool.ExportMetadata()
        return result

    def create_empty_timeline(self):
        result = self.media_pool.CreateEmptyTimeline()
        return result

    def import_media(self, file_path=None):
        result = self.media_pool.ImportMedia([file_path])
        return result 

    @property
    def selected_clips(self):
        result = self.media_pool.GetSelectedClips()
        return result 

    def set_selected_clip(self):
        result = self.media_pool.SetSelectedClip()
        return result

    def add_sub_folder(self):
        result = self.media_pool.AddSubFolder()
        return result

    def auto_sync_audio(self):
        result = self.media_pool.AutoSyncAudio()
        return result

    def create_empty_timeline(self):
        result = self.media_pool.CreateEmptyTimeline()
        return result

    def create_stereo_clip(self):
        result = self.media_pool.CreateStereoClip()
        return result

    def delete_clip_mattes(self):
        result = self.media_pool.DeleteClipMattes()
        return result

    def delete_folders(self):
        result = self.media_pool.DeleteFolders()
        return result

    def delete_timelines(self):
        result = self.media_pool.DeleteTimelines()
        return result

    def export_metadata(self):
        result = self.media_pool.ExportMetadata()
        return result

    @property
    def clip_matte_list(self):
        result = self.media_pool.GetClipMatteList()
        return result

    @property
    def current_folder(self):
        result = self.media_pool.GetCurrentFolder()
        return result

    @property
    def root_folder(self):
        result = self.media_pool.GetRootFolder()
        return result

    def get_timeline_matte_list(self):
        result = self.media_pool.GetTimelineMatteList()
        return result

    @property
    def unique_id(self):
        result = self.media_pool.GetUniqueId()
        return result

    def import_folder_from_file(self):
        result = self.media_pool.ImportFolderFromFile()
        return result

    def import_timeline_from_file(self):
        result = self.media_pool.ImportTimelineFromFile()
        return result

    def move_folders(self):
        result = self.media_pool.MoveFolders()
        return result

    def Print(self):
        result = self.media_pool.Print()
        return result

    def refresh_folders(self):
        result = self.media_pool.RefreshFolders()
        return result

    def relink_clips(self):
        result = self.media_pool.RelinkClips()
        return result

    def set_current_folder(self):
        result = self.media_pool.SetCurrentFolder()
        return result

    def set_selected_clip(self):
        result = self.media_pool.SetSelectedClip()
        return result

    def unlink_clips(self):
        result = self.media_pool.UnlinkClips()
        return result

    def Cut(self, timeline_item, frame_id):
        """Cuts a timeline item at a specific frame. Need to test. """
        if not timeline_item:
            self.dvr_logger.error("❌ No timeline item provided to cut.")
            return None
        
        original_duration = timeline_item.GetDuration()
        
        # Cut the clip at the specified frame
        cut_successful = timeline_item.Cut(frame_id)
        
        if cut_successful:
            self.dvr_logger.info(f"✅ Successfully cut clip at frame {frame_id}.")
            
            # After a cut, the original item is truncated, and a new item is created.
            # We need to find the new clip that was created.
            new_duration = timeline_item.GetDuration()
            
            if new_duration < original_duration:
                self.dvr_logger.info("   - Original clip was truncated.")
            else:
                self.dvr_logger.warning("   - Original clip duration did not change as expected.")
                
            return True
        else:
            self.dvr_logger.error(f"❌ Failed to cut clip at frame {frame_id}.")
            return None

