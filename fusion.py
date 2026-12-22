class Fusion:
    '''
f.ActionManager(       f.DeselectAll(         f.GetMainWindow(       f.IsConsoleShowing(    f.Print(               f.SetUILayout(
f.AddConfig(           f.DoAction(            f.GetModifiers(        f.IsNetworkAllowed(    f.QueueAction(         f.ShowAbout(
f.AllowNetwork(        f.DumpGLObjects(       f.GetMouseButtons(     f.IsUIVisible(         f.QueueComp(           f.ShowActions(
f.AskQuit(             f.EditScript(          f.GetMousePos(         f.IsUtilityOpen(       f.QueueManager         f.ShowConsole(
f.BinManager(          f.Execute(             f.GetNumRecentFiles(   f.LoadComp(            f.Quit(                f.ShowHelp(
f.Bins(                f.FileLogging          f.GetPrefs(            f.LoadPrefs(           f.RemoveConfig(        f.ShowMenu(
f.Build                f.FindReg(             f.GetPreviewList(      f.LoadRecentComp(      f.RenderManager        f.ShowPrefs(
f.CacheManager(        f.FontManager(         f.GetRLMLicenseInfo(   f.MapPath(             f.RequestDir(          f.ShowUI(
f.ClearFileLog(        f.GetActiveFrameIndex( f.GetRecentCompList(   f.MapPathSegments(     f.RequestFile(         f.ShowWindow(
f.ClearRecentCompList( f.GetActiveWndIndex(   f.GetRecentFileName(   f.MenuManager          f.ReverseMapPath(      f.Sleep(
f.Comp(                f.GetAppInfo(          f.GetReg(              f.MouseX               f.RunScript(           f.Test(
f.Composition(         f.GetArgs(             f.GetRegAttrs(         f.MouseY               f.SavePrefs(           f.ToggleBins(
f.Copy(                f.GetCPULoad(          f.GetRegList(          f.NewComp(             f.SelectAll(           f.ToggleRenderManager(
f.CreateFloatingView(  f.GetClipboard(        f.GetRegSummary(       f.NewFloatFrame(       f.SetActiveFrameIndex( f.ToggleUtility(
f.CreateMail(          f.GetCompList(         f.GetResolve(          f.NewImageView(        f.SetActiveWndIndex(   f.TriggerEvent(
f.CurrentComp          f.GetCurrentComp(      f.GetToolIcon(         f.NewScript(           f.SetBatch(            f.UIManager(
f.CurrentFrame         f.GetData(             f.GetToolList(         f.NewTabbedFrame(      f.SetClipboard(        f.UpdateMenus(
f.CustomizeHotkeys(    f.GetEnv(              f.GetUILayout(         f.OpenFile(            f.SetData(             f.Version
f.CustomizeToolbars(   f.GetFairlight(        f.GetVersion(          f.OpenLibrary(         f.SetFusionApp(
f.Cut(                 f.GetFrameNameIndex(   f.GetWndNameIndex(     f.OpenLibraryStudio(   f.SetMasterApp(
f.DeactivateLicense(   f.GetGlobalPathMap(    f.HotkeyManager(       f.Paste(               f.SetOnlyActiveComp(
f.Delete(              f.GetID(               f.InstallFile(         f.PasteSettings(       f.SetPrefs(
    '''
    def action_manager():
        return self.resolve.ActionManager()

    def add_config(name: str, value: str):
        return self.resolve.AddConfig(name, value)

    def allow_network(allow: bool):
        return self.resolve.AllowNetwork(allow)

    def ask_quit():
        return self.resolve.AskQuit()

    def bin_manager():
        return self.resolve.BinManager()

    def bins():
        return self.resolve.Bins()

    def build():
        return self.resolve.Build()

    def cache_manager():
        return self.resolve.CacheManager()

    def clear_file_log():
        return self.resolve.ClearFileLog()

    def clear_recent_comp_list():
        return self.resolve.ClearRecentCompList()

    def comp(name: str = None):
        return self.resolve.Comp(name)

    def composition(name: str = None):
        return self.resolve.Composition(name)

    def copy():
        return self.resolve.Copy()

    def create_floating_view():
        return self.resolve.CreateFloatingView()

    def create_mail():
        return self.resolve.CreateMail()

    def current_comp():
        return self.resolve.CurrentComp()

    def current_frame():

       return self.resolve.CurrentFrame()

    def customize_hotkeys():
        return self.resolve.CustomizeHotkeys()

    def customize_toolbars():
        return self.resolve.CustomizeToolbars()

    def cut():
        return self.resolve.Cut()

    def deactivate_license():
        return self.resolve.DeactivateLicense()

    def delete():
        return self.resolve.Delete()

    def deselect_all():
        return self.resolve.DeselectAll()

    def dump_gl_objects():
        return self.resolve.DumpGLObjects()

    def do_action(action_name: str):
        return self.resolve.DoAction(action_name)

    def edit_script():
        return self.resolve.EditScript()

    def execute(script: str):
        return self.resolve.Execute(script)

    def file_logging(enable: bool):
        return self.resolve.FileLogging(enable)

    def find_reg(key: str):
        return self.resolve.FindReg(key)

    def font_manager():
        return self.resolve.FontManager()

    def get_active_frame_index():
        return self.resolve.GetActiveFrameIndex()

    def get_active_wnd_index():
        return self.resolve.GetActiveWndIndex()

    def get_app_info():
        return self.resolve.GetAppInfo()

    def get_args():
        return self.resolve.GetArgs()

    def get_cpu_load():
        return self.resolve.GetCPULoad()

    def get_clipboard():
        return self.resolve.GetClipboard()

    def get_comp_list():
        return self.resolve.GetCompList()

    def get_current_comp():
        return self.resolve.GetCurrentComp()

    def get_data(key: str):
        return self.resolve.GetData(key)

    def get_env(var_name: str):
        return self.resolve.GetEnv(var_name)

    def get_fairlight():
        return self.resolve.GetFairlight()

    def get_frame_name_index():

       return self.resolve.GetFrameNameIndex()

    def get_global_path_map():
        return self.resolve.GetGlobalPathMap()

    def get_id():
        return self.resolve.GetID()

    def get_main_window():
        return self.resolve.GetMainWindow()

    def get_modifiers():
        return self.resolve.GetModifiers()

    def get_mouse_buttons():
        return self.resolve.GetMouseButtons()

    def get_mouse_pos():
        return self.resolve.GetMousePos()

    def get_num_recent_files():
        return self.resolve.GetNumRecentFiles()

    def get_prefs():
        return self.resolve.GetPrefs()

    def get_preview_list():
        return self.resolve.GetPreviewList()

    def get_rlm_license_info():
        return self.resolve.GetRLMLicenseInfo()

    def get_reg(key: str):
        return self.resolve.GetReg(key)

    def get_reg_attrs(key: str):
        return self.resolve.GetRegAttrs(key)

    def get_reg_list(key: str):
        return self.resolve.GetRegList(key)

    def get_reg_summary(key: str):

       return self.resolve.GetRegSummary(key)

    def get_resolve():
        return self.resolve.GetResolve()

    def get_tool_icon(tool_name: str):
        return self.resolve.GetToolIcon(tool_name)

    def get_tool_list():
        return self.resolve.GetToolList()

    def get_uilayout(name: str):
        return self.resolve.GetUILayout(name)

    def get_version():
        return self.resolve.GetVersion()

    def get_wnd_name_index():
        return self.resolve.GetWndNameIndex()

    def hotkey_manager():

       return self.resolve.HotkeyManager()

    def is_console_showing():
        return self.resolve.IsConsoleShowing()

    def is_network_allowed():
        return self.resolve.IsNetworkAllowed()

    def is_ui_visible():
        return self.resolve.IsUIVisible()

    def is_utility_open():
        return self.resolve.IsUtilityOpen()

    def load_comp(file_path: str):
        return self.resolve.LoadComp(file_path)

    def load_prefs(file_path: str):
        return self.resolve.LoadPrefs(file_path)

    def load_recent_comp(file_path: str):
        return self.resolve.LoadRecentComp(file_path)

    def map_path(path: str):
        return self.resolve.MapPath(path)

    def map_path_segments(path: str):
        return self.resolve.MapPathSegments(path)

    def menu_manager():
        return self.resolve.MenuManager()

    def mouse_x():
        return self.resolve.MouseX()

    def mouse_y():
        return self.resolve.MouseY()

    def new_comp():
        return self.resolve.NewComp()

    def new_float_frame():
        return self.resolve.NewFloatFrame()

    def new_image_view():
        return self.resolve.NewImageView()

    def new_script():
        return self.resolve.NewScript()

    def new_tabbed_frame():
        return self.resolve.NewTabbedFrame()

    def open_file(file_path: str):
        return self.resolve.OpenFile(file_path)

    def open_library():
        return self.resolve.OpenLibrary()

    def open_library_studio():
        return self.resolve.OpenLibraryStudio()

    def paste():
        return self.resolve.Paste()

    def paste_settings():
        return self.resolve.PasteSettings()

    def print():

       return self.resolve.Print()

    def quit():
        return self.resolve.Quit()

    def render_manager():
        return self.resolve.RenderManager()

    def request_dir(prompt: str, start_dir: str = None):
        return self.resolve.RequestDir(prompt, start_dir)

    def request_file(prompt: str, start_dir: str = None, file_types: str = None):

       return self.resolve.RequestFile(prompt, start_dir, file_types)

    def reverse_map_path(path: str):
        return self.resolve.ReverseMapPath(path)

    def run_script(script: str):

       return self.resolve.RunScript(script)

    def save_prefs(file_path: str):
        return self.resolve.SavePrefs(file_path)

    def select_all():

       return self.resolve.SelectAll()

    def set_active_frame_index(index: int):
        return self.resolve.SetActiveFrameIndex(index)

    def set_active_wnd_index(index: int):
        return self.resolve.SetActiveWndIndex(index)

    def set_clipboard(text: str):
        return self.resolve.SetClipboard(text)

    def set_data(key: str, value: str):
        return self.resolve.SetData(key, value)

    def set_fusion_app(app):
        return self.resolve.SetFusionApp(app)

    def set_master_app(app):
        return self.resolve.SetMasterApp(app)

    def set_only_active_comp(enable: bool):
        return self.resolve.SetOnlyActiveComp(enable)

    def set_prefs(prefs: str):
        return self.resolve.SetPrefs(prefs)

    def set_uilayout(name: str, layout: str):

       return self.resolve.SetUILayout(name, layout)

    def show_about():
        return self.resolve.ShowAbout()

    def show_actions():
        return self.resolve.ShowActions()

    def show_console():
        return self.resolve.ShowConsole()

    def show_help():
        return self.resolve.ShowHelp()

    def show_menu():
        return self.resolve.ShowMenu()

    def show_prefs():
        return self.resolve.ShowPrefs()

    def show_ui():
        return self.resolve.ShowUI()

    def show_window():
        return self.resolve.ShowWindow()

    def sleep(seconds: float):
        return self.resolve.Sleep(seconds)

    def test():
        return self.resolve.Test()

    def toggle_bins():
        return self.resolve.ToggleBins()

    def toggle_render_manager():
        return self.resolve.ToggleRenderManager()

    def toggle_utility():
        return self.resolve.ToggleUtility()

    def trigger_event(event_name: str):
        return self.resolve.TriggerEvent(event_name)

    def ui_manager():
        return self.resolve.UIManager()

    def update_menus():
        return self.resolve.UpdateMenus()

    def version():
        return self.resolve.Version()

        