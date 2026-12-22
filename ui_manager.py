class UIManager:

    def __init__(self):
        self.fusion = None
        self.ui_manager = self.fusion.UIManager

    def add_notify(self, notify):
        self.ui_manager.append(notify)

    def comp(self, comp):
        return self.ui_manager.Comp(comp)
    
    def do_action(self, action):
        return self.ui_manager.DoAction(action)
    
    def compostion(self, composition):
        return self.ui_manager.Composition(composition)

    def find_window(self, window):
        return self.ui_manager.FindWindow(window)

    def find_windows(self, windows):
        return self.ui_manager.FindWindows(windows)

    def get_data(self, data):
        return self.ui_manager.GetData(data)

    def get_event(self, event):
        return self.ui_manager.GetEvent(event)

    def get_id(self, id):
        return self.ui_manager.GetID(id)

    def get_reg(self, reg):
        return self.ui_manager.GetReg(reg)

    def queue_action(self, action):
        return self.ui_manager.QueueAction(action)

    def queue_event(self, event):
        return self.ui_manager.QueueEvent(event)

    def remove_notify(self, notify):
        return self.ui_manager.RemoveNotify(notify)

    def set_data(self, data):
        return self.ui_manager.SetData(data)

    def trigger_event(self, event):
        return self.ui_manager.TriggerEvent(event)

class Fairlight:
    '''
    ff.Comp(         ff.Composition(  ff.DoAction(     ff.GetData(      ff.GetID(        ff.GetReg(       ff.QueueAction(  ff.SetData(      ff.TriggerEvent(
    '''