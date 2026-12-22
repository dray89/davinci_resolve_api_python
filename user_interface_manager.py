
class bmd:
    def __init__(self):
        self.bmd = self.get_fusion_app()
        self.ui = self.get_ui_manager()
        self.ui_dispatcher = self.user_interface_dispatcher(self.ui)

    '''
    pm.bmd.UIDispatcher(      pm.bmd.direxists(         pm.bmd.getclipboard(      pm.bmd.pinghosts(         pm.bmd.scriptapp(         pm.bmd.stripname(
    pm.bmd.crash(             pm.bmd.executebg(         pm.bmd.getcurrentdir(     pm.bmd.readdir(           pm.bmd.scriptobject(      pm.bmd.suspend(
    pm.bmd.createdir(         pm.bmd.fileexists(        pm.bmd.getpid(            pm.bmd.readfile(          pm.bmd.setapptitle(       pm.bmd.tounc(
    pm.bmd.createuuid(        pm.bmd.fullpath(          pm.bmd.isvalidname(       pm.bmd.readstring(        pm.bmd.setclipboard(      pm.bmd.wait(
    pm.bmd.defragfile(        pm.bmd.getappname(        pm.bmd.noise(             pm.bmd.releasegloballock( pm.bmd.setcurrentdir(     pm.bmd.writefile(
    pm.bmd.defragsequence(    pm.bmd.getappuuid(        pm.bmd.obtaingloballock(  pm.bmd.removedir(         pm.bmd.startserver(       pm.bmd.writestring(
    '''

    def user_interface_dispatcher(self, ui):
        self.bmd.UIDispatcher(ui)

    def get_fusion_app(self):
        bmd = dvr_script.scriptapp("Fusion")
        return bmd

    def get_ui_manager(self):
        ui = self.bmd.UIManager
        return ui

    def crash(self):
        
