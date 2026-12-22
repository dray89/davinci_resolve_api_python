import os
import sys 
import DaVinciResolveScript as dvr_script
import importlib.util 
from datetime import datetime
from easydict import EasyDict
import subprocess
import time
import argparse
from timeline import Timeline


class ProjectRenderManager:
    def __init__(self, config_file_path=None):
        self.project_manager = ProjectManager(config_file_path)
        self.dvr_logger = self.project_manager.dvr_logger
    
    @property
    def current_render_format_and_codec(self):
        return self.project_manager.current_project.GetCurrentRenderFormatAndCodec()
    
    @property
    def current_render_mode(self):
        return self.project_manager.current_project.GetCurrentRenderMode()

    @property
    def render_presets(self):
        return self.project_manager.current_project.GetRenderPresets()

    @property
    def render_resolutions(self):
        return self.project_manager.current_project.GetRenderResolutions()

    def add_render_job(self, render_preset: str = None):
        result = self.project_manager.current_project.AddRenderJob(render_preset)
        if result:
            self.dvr_logger.info(f"✅ Successfully added render job with preset: {render_preset}")
        else:
            self.dvr_logger.error(f"❌ Unable to add render job with preset: {render_preset}")
        return result

    def delete_all_render_jobs(self):
        result = self.project_manager.current_project.DeleteAllRenderJobs()
        if result:
            self.dvr_logger.info(f"✅ Successfully deleted all render jobs.")
        else:
            self.dvr_logger.error(f"❌ Unable to delete all render jobs.")
        return result

    def delete_render_job(self, job_id: str = None):
        result = self.project_manager.current_project.DeleteRenderJob(job_id)
        if result:
            self.dvr_logger.info(f"✅ Successfully deleted render job with ID: {job_id}")
        else:
            self.dvr_logger.error(f"❌ Unable to delete render job with ID: {job_id}")
        return result

    def delete_render_preset(self, preset_name: str = None):
        result = self.project_manager.current_project.DeleteRenderPreset(preset_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully deleted render preset: {preset_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to delete render preset: {preset_name}")
        return result

    @property
    def render_codecs(self):
        return self.project_manager.current_project.GetRenderCodecs()

    @property
    def render_formats(self):
        return self.project_manager.current_project.GetRenderFormats()

    @property
    def render_job_list(self):
        return self.project_manager.current_project.GetRenderJobList()

    @property
    def render_job_status(self, job_id: str = None):
        return self.project_manager.current_project.GetRenderJobStatus(job_id)

    @property
    def render_jobs(self):
        return self.project_manager.current_project.GetRenderJobs()

    @property
    def render_preset_list(self):
        return self.project_manager.current_project.GetRenderPresetList()

   def set_render_settings(self, settings_dict=None):
        for key, value in settings_dict.items():
            try:
                result = self.project_manager.current_project.SetRenderSettings(key, value)
            except Exception as e:
                self.dvr_logger.error(f"❌ Exception setting render setting {key} to {value}: {e}")
                result = False
            if result:
                self.dvr_logger.info(f"✅ Successfully set render setting for {key} to value {value}")
            else:
                self.dvr_logger.error(f"❌ Unable to set render setting for {key} with value {value}")

    def start_rendering(self, start_frame: int = None, end_frame: int = None):
        result = self.project_manager.current_project.StartRendering(start_frame, end_frame)
        if result:
            self.dvr_logger.info(f"✅ Successfully started rendering from frame {start_frame} to {end_frame}")
        else:
            self.dvr_logger.error(f"❌ Unable to start rendering from frame {start_frame} to {end_frame}")
        return result

    def stop_rendering(self):
        result = self.project_manager.current_project.StopRendering()
        if result:
            self.dvr_logger.info(f"✅ Successfully stopped rendering.")
        else:
            self.dvr_logger.error(f"❌ Unable to stop rendering.")
        return result

    @property
    def is_rendering_in_progress(self):
        return self.project_manager.current_project.IsRenderingInProgress()

    def render_with_quick_export(self, preset_name: str = None):
        result = self.project_manager.current_project.RenderWithQuickExport(preset_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully rendered with quick export using preset: {preset_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to render with quick export using preset: {preset_name}")
        return result

    def save_as_new_render_preset(self, preset_name: str = None):
        result = self.project_manager.current_project.SaveAsNewRenderPreset(preset_name)
        if result:
            self.dvr_logger.info(f"✅ Successfully saved as new render preset: {preset_name}")
        else:
            self.dvr_logger.error(f"❌ Unable to save as new render preset: {preset_name}")
        return result

    def set_current_render_format_and_codec(self, format: str = None, codec: str = None):
        result = self.project_manager.current_project.SetCurrentRenderFormatAndCodec(format, codec)
        if result:
            self.dvr_logger.info(f"✅ Successfully set current render format to {format} and codec to {codec}")
        else:
            self.dvr_logger.error(f"❌ Unable to set current render format to {format} and codec to {codec}")
        return result

    def set_current_render_mode(self, mode: str = None):
        result = self.project_manager.current_project.SetCurrentRenderMode(mode)
        if result:
            self.dvr_logger.info(f"✅ Successfully set current render mode to: {mode}")
        else:
            self.dvr_logger.error(f"❌ Unable to set current render mode to: {mode}")
        return result

    @property
    def quick_export_render_presets(self):
        return self.project_manager.current_project.GetQuickExportRenderPresets()



class Render(Timeline): 
    def __init__(self, config_file_path=None):
        super().__init__(config_file_path)
        globals().update(self.config)

    def stop_render(self):
        result = self.current_project.StopRendering()
        if result:
            print("Stopped Rendering")
        else:
            print("Unable to stop rendering. Is a rendering in progress?")
        return result 

    def delete_all_renders(self):
        result = self.current_project.DeleteAllRenderJobs()
        if result:
            print("Deleted all render jobs.")
        else:
            print("Unable to delete all render jobs. Are there any render jobs?")
        return result 

    def render_status(self):
        status = self.current_project.IsRenderingInProgress()
        if status:
            print("Current rendering status:", status)
        return status 

    def get_render_presets(self):
        render_presets = self.current_project.GetRenderPresetList()
        if render_presets:
            print("Render Presets:")
            for each in render_presets:
                print(each)
        return render_presets

    def get_render_settings(self):
            render_settings = self.pm.GetRenderSettings
            if render_settings:
                print("Render Settings:")
                for key, value in render_settings.items():
                    print(key, ":", value)

            return render_settings

    def load_render_preset(self,preset="Custom YouTube"):
        result = self.current_project.LoadRenderPreset(preset)
        if result:
            print("Render Preset Loaded:", preset)
        return result

    def set_render_settings(self,render_settings):
        success = {}
        failure = {}
        for key, value in render_settings:
            result = self.current_project.SetRenderSettings(render_settings)
            if result:
                success.update({key:value})
            else:
                failure.update({key:value})
        print("Failed:")
        for key, value in failure:
            print(key, value, type(value))
        print("New Render Setting:")
        for key, value in success:
            print("Set", key, "to", value, "of type", type(value))
        print("Warning. Unable to set the following settings:")
        print(list(failure.keys()))
        return success, failure

    def add_render_job(self):
        result = self.current_project.AddRenderJob()
        if result:
            print("Successfully added render job")
        else:
            print("Unable to set render job.")
        return result

    def get_render_formats(self):
        render_formats = self.current_project.GetRenderFormats()
        if render_formats:
            print("="*40)
            print("RENDER FORMATS")
            print(render_formats)
            print("="*40)
            return render_formats
        else:
            return "No render formats"

    def get_render_codecs(self):
        print("="*40)
        render_codecs = {}
        for f in ["mov", "mp4"]:
            render_codec = self.current_project.GetRenderCodecs(f)
            render_codecs.update({f:render_codec})
            print(f"Available codecs for format: {f}")
            print("="*40)
            print(render_codec)
        return render_codecs

    def get_render_jobs(self):
        render_jobs = self.current_project.GetRenderJobs()
        if render_jobs:
            print("Current Render Jobs:")
            for job in render_jobs:
                print(job)
        else:
            print("No current render jobs.")
        return render_jobs

    def get_render_job_list(self):
        render_job_list = self.current_project.GetRenderJobList()
        if render_job_list:
            print("Current Render Job List:")
            for job in render_job_list:
                print(job)
        else:
            print("No current render job list.")
        return render_job_list
    
    def is_render_in_progress(self):
        result = self.current_project.IsRenderingInProgress()
        if result:
            print("Rendering is in progress.")
        else:
            print("No rendering in progress.")
        return result
    
    def start_rendering(self):
        result = self.current_project.StartRendering()
        if result:
            print("Started Rendering")
        else:
            print("Unable to start rendering. Is there a timeline and render job?")
        return result

    def set_current_render_format_and_codec(self, format="mp4", codec="H.264"):
        result = self.current_project.SetCurrentRenderFormatAndCodec(format, codec)
        if result:
            print("Set current render format to", format, "and codec to", codec)
        else:
            print("Unable to set current render format and codec. Are they valid?")
        return result

    def insert_audio(self):
        result = self.fusion.InsertAudioToCurrentTrackAtPlay()
        if result:
           print("Successfully inserted audio.")
        else:
           print("Unable to insert audio")



