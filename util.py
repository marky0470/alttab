import pywinauto

class Util:
    def __init__(self):
        self.valid_windows = []
        self.refresh_windows

    # change name
    def refresh_windows(self):
        windows = pywinauto.Desktop(backend="uia").windows()
        for window in windows:
            if window.get_properties()["friendly_class_name"] == "Dialog":
                self.valid_windows.append(window.window_text())

    def get_windows(self):
        return self.valid_windows



def get_windows():
    windows = pywinauto.Desktop(backend="uia").windows()
    valid_windows = []
    for window in windows:
        if window.get_properties()["friendly_class_name"] == "Dialog":
            valid_windows.append(window.window_text())
    return valid_windows