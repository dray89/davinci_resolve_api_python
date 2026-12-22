import argparse
from initialize_resolve import ScriptApp
from config_manager import InitializationConfig, ProjectConfig
from project import ProjectCreationManager, ExistingProjectManager
from manage_projects import ProjectManager
'''
DaVinci Resolve Connection Script
=================================
- Loads your configuration file  
- Initializes logging (with queue-based async logging)
- Launches DaVinci Resolve in headless mode
- Establishes API connection to Resolve

This is a basic package with limited functionality - just connection setup.

Example Usage in Python Terminal:
config_file_path = "../configs/example_config.py"
config = InitializationConfig(config_file_path) 
resolve = ScriptApp(config = config)

Example Usage in CLI or Windows Task Scheduler:
python connect_to_resolve.py --config_file_path Path/to/Config.py 

For available methods, use: dir(resolve) or help(resolve):
resolve.Print(                       resolve.current_page                 resolve.export_render_preset(        resolve.load_layout_preset(          resolve.set_high_priority()
resolve.Quit()                       resolve.davinci                      resolve.fusion()                     resolve.media_storage                resolve.update_layout_preset(
resolve.bmd                          resolve.delete_layout_preset(        resolve.import_burn_in_preset(       resolve.open_page(                   resolve.version
resolve.check_if_resolve_connected() resolve.dvr_logger                   resolve.import_layout_preset(        resolve.product_name                 resolve.version_string
resolve.config_file_path             resolve.export_burn_in_preset(       resolve.import_render_preset(        resolve.resolve(
resolve.connect_script_app()         resolve.export_layout_preset(        resolve.keyframe_mode                resolve.save_layout_preset(

You can read the doc strings individually like:

resolve.davinci.__doc__

Note: Built-in DaVinci Resolve functions may not have accessible doc strings.
'''

def run_workflow(config_file_path):
    config = InitializationConfig(config_file_path)
    
    project_config = ProjectConfig(config_file_path)
    config.project_config = project_config

    if config.CREATE_NEW_PROJECT:
        project = ProjectCreationManager(config) # Config contains PROJECT_NAME, PROJECT_PRESET, APPLY_SETTINGS flag, and Directory paths
    else:
        project = ProjectManager(config) # Config contains PROJECT_NAME and Directory paths

    return project

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Connect to DaVinci Resolve")
    parser.add_argument('--config_file_path', 
                        type=str, 
                        required=True,
                        help='Path to the configuration file')
    
    args = parser.parse_args()
    run_workflow(args.config_file_path)

