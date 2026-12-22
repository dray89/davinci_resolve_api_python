import os
import sys 
import DaVinciResolveScript as dvr_script
import importlib.util 
from datetime import datetime
from easydict import EasyDict
import subprocess
import time
import argparse
from media import Media

class TimelineManager:
    
    def get_timeline_by_index(self, index: int = 1):
        return self.project_manager.current_project.GetTimelineByIndex(index)

    @property
    def timeline_count(self):
        return self.project_manager.current_project.GetTimelineCount()
    
    @property
    def current_timeline(self):
        return self.project_manager.current_project.GetCurrentTimeline()

    
    def load_render_preset(self, preset_name: str = None):
        result = self.project_manager.current_project.LoadRenderPreset(preset_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully loaded render preset: {preset_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to load render preset: {preset_name}")
        return result

    def add_marker(self, *args, **kwargs): 
        return self.timeline.AddMarker(*args, **kwargs)

    def add_track(self, *args, **kwargs):
        return self.timeline.AddTrack(*args, **kwargs)

    def analyze_dolby_vision(self, *args, **kwargs):
        return self.timeline.AnalyzeDolbyVision(*args, **kwargs)

    def clear_mark_in_out(self, *args, **kwargs):
        return self.timeline.ClearMarkInOut(*args, **kwargs)

    def convert_timeline_to_stereo(self, *args, **kwargs):
        return self.timeline.ConvertTimelineToStereo(*args, **kwargs)

    def create_compound_clip(self, *args, **kwargs):
        return self.timeline.CreateCompoundClip(*args, **kwargs)

    def create_fusion_clip(self, *args, **kwargs):
        return self.timeline.CreateFusionClip(*args, **kwargs)

    def create_subtitles_from_audio(self, *args, **kwargs):
        return self.timeline.CreateSubtitlesFromAudio(*args, **kwargs)

    def delete_clips(self, *args, **kwargs):
        return self.timeline.DeleteClips(*args, **kwargs)

    def delete_marker_at_frame(self, *args, **kwargs):
        return self.timeline.DeleteMarkerAtFrame(*args, **kwargs)

    def delete_marker_by_custom_data(self, *args, **kwargs):
        return self.timeline.DeleteMarkerByCustomData(*args, **kwargs)

    def delete_markers_by_color(self, *args, **kwargs):
        return self.timeline.DeleteMarkersByColor(*args, **kwargs)

    def delete_track(self, *args, **kwargs):
        return self.timeline.DeleteTrack(*args, **kwargs)

    def detect_scene_cuts(self, *args, **kwargs):
        return self.timeline.DetectSceneCuts(*args, **kwargs)

    def duplicate_timeline(self, *args, **kwargs):
        return self.timeline.DuplicateTimeline(*args, **kwargs)

    def get_current_clip_thumbnail_image(self, *args, **kwargs):
        return self.timeline.GetCurrentClipThumbnailImage(*args, **kwargs)

    def get_current_timecode(self, *args, **kwargs):
        return self.timeline.GetCurrentTimecode(*args, **kwargs)

    def get_current_video_item(self, *args, **kwargs):
        return self.timeline.GetCurrentVideoItem(*args, **kwargs)

    def get_end_frame(self, *args, **kwargs):
        return self.timeline.GetEndFrame(*args, **kwargs)

    def get_is_track_enabled(self, *args, **kwargs):
        return self.timeline.GetIsTrackEnabled(*args, **kwargs)

    def get_is_track_locked(self, *args, **kwargs):
        return self.timeline.GetIsTrackLocked(*args, **kwargs)

    def get_item_list_in_track(self, *args, **kwargs):
        return self.timeline.GetItemListInTrack(*args, **kwargs)

    def get_items_in_track(self, *args, **kwargs):
        return self.timeline.GetItemsInTrack(*args, **kwargs)

    def get_mark_in_out(self, *args, **kwargs):
        return self.timeline.GetMarkInOut(*args, **kwargs)

    def get_marker_by_custom_data(self, *args, **kwargs):
        return self.timeline.GetMarkerByCustomData(*args, **kwargs)

    def get_marker_custom_data(self, *args, **kwargs):
        return self.timeline.GetMarkerCustomData(*args, **kwargs)

    def get_markers(self, *args, **kwargs):
        return self.timeline.GetMarkers(*args, **kwargs)

    def get_media_pool_item(self, *args, **kwargs):
        return self.timeline.GetMediaPoolItem(*args, **kwargs)

    def get_name(self, *args, **kwargs):
        return self.timeline.GetName(*args, **kwargs)

    def get_node_graph(self, *args, **kwargs):
        return self.timeline.GetNodeGraph(*args, **kwargs)

    def get_setting(self, *args, **kwargs):
        return self.timeline.GetSetting(*args, **kwargs)

    def get_start_frame(self, *args, **kwargs):
        return self.timeline.GetStartFrame(*args, **kwargs)

    def get_start_timecode(self, *args, **kwargs):

        return self.timeline.GetStartTimecode(*args, **kwargs)

    def get_track_count(self, *args, **kwargs):

        return self.timeline.GetTrackCount(*args, **kwargs)

    def get_track_name(self, *args, **kwargs):
        return self.timeline.GetTrackName(*args, **kwargs)

    def get_track_sub_type(self, *args, **kwargs):
        return self.timeline.GetTrackSubType(*args, **kwargs)

    def get_unique_id(self, *args, **kwargs):
        return self.timeline.GetUniqueId(*args, **kwargs)

    def get_voice_isolation_state(self, *args, **kwargs):
        return self.timeline.GetVoiceIsolationState(*args, **kwargs)

    def grab_all_stills(self, *args, **kwargs):
        return self.timeline.GrabAllStills(*args, **kwargs)

    def grab_still(self, *args, **kwargs):
        return self.timeline.GrabStill(*args, **kwargs)

    def import_into_timeline(self, *args, **kwargs):
        return self.timeline.ImportIntoTimeline(*args, **kwargs)

    def import_ofx_plugin(self, *args, **kwargs):
        return self.timeline.ImportOFXPlugin(*args, **kwargs)

    def insert_fusion_composition_into_timeline(self, *args, **kwargs):
        return self.timeline.InsertFusionCompositionIntoTimeline(*args, **kwargs)

    def insert_fusion_generator_into_timeline(self, *args, **kwargs):
        return self.timeline.InsertFusionGeneratorIntoTimeline(*args, **kwargs)

    def insert_fusion_title_into_timeline(self, *args, **kwargs):
        return self.timeline.InsertFusionTitleIntoTimeline(*args, **kwargs)

    def insert_generator_into_timeline(self, *args, **kwargs):
        return self.timeline.InsertGeneratorIntoTimeline(*args, **kwargs)

    def insert_ofx_generator_into_timeline(self, *args, **kwargs):
        return self.timeline.InsertOFXGeneratorIntoTimeline(*args, **kwargs)

    def insert_title_into_timeline(self, *args, **kwargs):
        return self.timeline.InsertTitleIntoTimeline(*args, **kwargs)

    def print(self, *args, **kwargs):
        return self.timeline.Print(*args, **kwargs)

    def set_clips_linked(self, *args, **kwargs):
        return self.timeline.SetClipsLinked(*args, **kwargs)

    def set_current_timecode(self, *args, **kwargs):
        return self.timeline.SetCurrentTimecode(*args, **kwargs)

    def set_mark_in_out(self, *args, **kwargs):
        return self.timeline.SetMarkInOut(*args, **kwargs)

    def set_name(self, *args, **kwargs):
        return self.timeline.SetName(*args, **kwargs)

    def set_setting(self, *args, **kwargs):
        return self.timeline.SetSetting(*args, **kwargs)

    def set_start_timecode(self, *args, **kwargs):
        return self.timeline.SetStartTimecode(*args, **kwargs)

    def set_track_enable(self, *args, **kwargs):
        return self.timeline.SetTrackEnable(*args, **kwargs)

    def set_track_lock(self, *args, **kwargs):
        return self.timeline.SetTrackLock(*args, **kwargs)

    def set_track_name(self, *args, **kwargs):
        return self.timeline.SetTrackName(*args, **kwargs)

    def set_voice_isolation_state(self, *args, **kwargs):
        return self.timeline.SetVoiceIsolationState(*args, **kwargs)

    def update_marker_custom_data(self, *args, **kwargs):
        return self.timeline.UpdateMarkerCustomData(*args, **kwargs)


class Timeline(Media):
    def __init__(self, config_file_path=None):
        super().__init__(config_file_path)
        print("Timeline.__init__ running, config =", self.config_file_path)
        globals().update(self.config)
        #print("video_file_paths after Media init:", self.video_file_paths)  # Add this debug line
        self.initialize_timeline()

    def initialize_timeline(self):
        if self.get("CREATE_NEW_TIMELINE", False):
            self.timeline = self.create_timeline()
        else:
            self.timeline = self.open_timeline()

        self.import_and_add_clips(self.video_file_paths)


    def get_next_timeline_name(self, base_name):
        """Find the next available timeline name"""
        if not self.current_project:
            return None
        
        existing_timelines = []
        timeline_count = self.current_project.GetTimelineCount()
        
        print(f"======================= There are currently {timeline_count} timelines in {self.get('PROJECT_NAME')} project.=====================")
        
        for i in range(1, timeline_count + 1):
            timeline = self.current_project.GetTimelineByIndex(i)
            if timeline:
                existing_timelines.append(timeline.GetName())
        
        # Find next available version number
        version = 1
        while True:
            # Must search for base_name_v1, base_name_v2, etc.
            candidate_name = f"{base_name[:-3]}_v{version}" #Base name without _v{version} + _v{version}. DO NOT CHANGE!!!
            if candidate_name not in existing_timelines:
                return candidate_name
            version += 1
            
            # Safety check to prevent infinite loop
            if version > 100:
                return f"{base_name}_v{version}"
    
    def find_existing_timeline(self, timeline_name):
        """Find an existing timeline by name"""
        if not self.current_project:
            return None
        
        timeline_count = self.current_project.GetTimelineCount()
        print(f"🔍 Searching through {timeline_count} existing timelines for '{timeline_name}'...")
        
        for i in range(1, timeline_count + 1):
            timeline = self.current_project.GetTimelineByIndex(i)
            if timeline and timeline.GetName() == timeline_name:
                print(f"✅ Found existing timeline: {timeline_name}")
                return timeline
        
        print(f"❌ Timeline '{timeline_name}' not found")
        return None
    
    def list_all_timelines(self):
        """List all existing timelines in the project"""
        if not self.current_project:
            return []
        
        timeline_count = self.current_project.GetTimelineCount()
        if timeline_count == 0:
            print("📋 No existing timelines in project")
            return []
        
        print(f"📋 Existing timelines in project ({timeline_count} total):")
        timeline_names = []
        for i in range(1, timeline_count + 1):
            timeline = self.current_project.GetTimelineByIndex(i)
            if timeline:
                name = timeline.GetName()
                timeline_names.append(name)
                print(f"   {i}: {name}")
        
        return timeline_names
    
    def create_timeline(self):
        """Create new timeline or open existing one based on config"""
        existing_timeline_names = self.list_all_timelines()

        # CREATE NEW TIMELINE
        print("🎬 CREATE_NEW_TIMELINE = True, creating new timeline...")
        base_timeline_name = self.get('TIMELINE_NAME')
        timeline_name = self.get_next_timeline_name(base_timeline_name)
            
        print(f"🎬 Creating new timeline: {timeline_name}")
        timeline = self.media_pool.CreateEmptyTimeline(timeline_name)
            
        if timeline:
            print(f"✅ Created new timeline: {timeline_name}")
            self.timeline_name = timeline_name
            return timeline
        else:
            print("❌ Failed to create new timeline")
            return None

    def open_timeline(self, timeline_name = None):
        # OPEN EXISTING TIMELINE
        print("🎬 CREATE_NEW_TIMELINE = False, trying to open existing timeline...")
        existing_timeline_names = self.list_all_timelines()

        if self.config:
            target_timeline_name = self.get('TIMELINE_NAME')
        elif timeline_name: 
            target_timeline_name = timeline_name 

        if target_timeline_name:
            timeline = self.find_existing_timeline(target_timeline_name)
                
            if timeline:
                self.timeline_name = target_timeline_name
                self.current_project.SetCurrentTimeline(timeline)
                print(f"✅ Opened existing timeline: {self.timeline_name}")
                return timeline
            else:
                print(f"❌ Specified timeline '{target_timeline_name}' not found!")
                print("📋 Available timelines:")
                for name in existing_timeline_names:
                    print(f"   - {name}")
                return None
            
        elif existing_timeline_names:
            target_timeline_name = existing_timeline_names[0]
            print(f"🔍 No TIMELINE_TO_OPEN specified, using most recent: {target_timeline_name}")
                    
            timeline = self.find_existing_timeline(target_timeline_name)
            if timeline:
                self.timeline_name = target_timeline_name
                print(f"✅ Opened existing timeline: {self.timeline_name}")
                self.current_project.SetCurrentTimeline(timeline)
                return timeline
            else:
                print("❌ Failed to open timeline")
                return None
        else:
            print("❌ No existing timelines found and CREATE_NEW_TIMELINE = False")
            print("💡 Set CREATE_NEW_TIMELINE = True to create a new timeline")
            return None

