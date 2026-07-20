import tkinter as tk
import pywinauto
from pywinauto import controls
import queue
import typing
from tkinter import messagebox

from threading import Thread

import util

if typing.TYPE_CHECKING:
    from main import Watcher

# def get_windows():
#     windows = pywinauto.Desktop(backend="uia").windows()
#     valid_windows = []
#     window : controls.uiawrapper.UIAWrapper
#     for window in windows:
#         if window.get_properties()["friendly_class_name"] == "Dialog":
#             print(window.process_id())
#             valid_windows.append(window.window_text())
#     return valid_windows

# pretty happy with this, calculate length based on character widths lmao
class StringVarLimit(tk.StringVar):
    def __init__(self, master, width, value):
        super().__init__(master, value)
        self.full = value
        self.width = width

    def set(self, value):
        self.full = value
        short = value[:self.width] + ("..." if len(value) > self.width else "")
        super().set(short)

    def get(self):
        return self.full

# is name the best naem? maybe id?
class Field(tk.Frame):
    def __init__(self, master, label, name, default):
        super().__init__(master)
        self.pack(anchor="w")

        self.name = name
        self.default = default
 
        self.l = tk.Label(self, text=label)
        self.sv = tk.StringVar(self, value=str(default))
        self.e = tk.Entry(self, textvariable=self.sv)
        self.l.pack(anchor="w")
        self.e.pack(anchor="w")
    
    def get_name(self):
        return self.name

    def get(self):
        _input = self.sv.get()
        if not _input.isnumeric():
            self.sv.set(self.default)
            messagebox.showinfo(message='Numbers only, using defaults')
        return {self.name: int(self.sv.get())}
        # return self.sv.get()

class WindowSelector(tk.Frame):
    def __init__(self, master, label, name, default, options, callback):
        super().__init__(master)
        self.pack(anchor="w")

        self.name = name
        self.callback = callback

        self.l = tk.Label(self, text=label)
        self.sv = StringVarLimit(self, 20, value=default)
        self.om = tk.OptionMenu(self, self.sv, *options, command=lambda tw: self.callback({"target": tw}))
        self.l.pack(anchor="w")
        self.om.pack(anchor="w")

    # def emit(self, name, value):
    #     self.callback({"type": name, "value": value})

    def get(self):
        return {self.name: self.sv.get()}
    
    def refresh_windows(self):
        menu = self.om["menu"]
        menu : tk.Menu
        menu.delete(0, "end")
        for window in util.get_windows():
            menu.add_command(label=window, command=tk._setit(self.sv, window, callback=lambda tw: self.callback({"target": tw})))


# for consistency, add default after label
class Checkbox(tk.Frame):
    def __init__(self, master, label, name, default: bool, callback):
        super().__init__(master)
        self.pack(anchor="w")

        self.name = name #id for event type: 
        self.callback = callback

        # Should CB be responsible for sending this to the main CV part of the system? no
        self.bv = tk.BooleanVar(self, default)
        self.cb = tk.Checkbutton(self, text=label, variable=self.bv, command=
                                 lambda: self.callback({"type": self.name, "value": self.bv.get()}))
                                #  lambda: self.emit(self.name, self.bv.get()))
        self.cb.pack(anchor="w")

    # seems unnecessary, call callback from lambda function directly, useful if name is descriptive of action though
    # def emit(self, name, value):
    #     self.callback({"type": name, "value": value})

class App(tk.Tk):
    def __init__(self, cv: Watcher):
        super().__init__()
        self.cv = cv
        # self.queue = queue

        self.window_select_frame = tk.Frame(self)
        self.window_select_frame.pack(anchor="w", padx=20)

        self.windows = util.get_windows()
        self.window_select = WindowSelector(self.window_select_frame, "Target Window:", "target", "None", self.windows, self.update_target_window)
        self.window_refresh_button = tk.Button(self, text="Refresh", command=self.refresh_window_list)
        self.window_refresh_button.pack(anchor="w", padx=20, pady=10)
        
        self.field_frame = tk.Frame(self)
        self.field_frame.pack(anchor="w", padx=20)

        self.threshold_field    = Field(self.field_frame, "Threshold:", "threshold", 10)
        self.scale_factor_field = Field(self.field_frame, "Scale Factor:", "scale_factor", 8)
        self.quantization_field = Field(self.field_frame, "Quantization:", "quantization", 64)

        self.button = tk.Button(self, text="Update", command=self.update_cv_params)
        self.button.pack(anchor="w", padx=20, pady=10)

        self.cb_frame = tk.Frame(self)
        self.cb_frame.pack(anchor="w", padx=20)

        self.cam_cb = Checkbox(self.cb_frame, "Show Camera", "cam", True, self.on_display_option_change)
        self.roi_cb = Checkbox(self.cb_frame, "Show ROI", "roi", True, self.on_display_option_change)
        self.test_mode_cb = Checkbox(self.cb_frame, "Test Mode", "test", True, self.on_test_mode_change)

    def refresh_window_list(self):
        Thread(target=self.window_select.refresh_windows).start()

    def update_target_window(self, target):
        self.cv.update_target_window(target)

    def update_cv_params(self):
        data = {}
        field : Field
        for field in self.field_frame.winfo_children():
            data |= field.get()
        self.cv.update_image_params(data)

    # these two functions could probably be merged and a generic type for toggleables made (display + misc), this entails bundling up the options at
    # the image processing class into one dict or demuxing with if statements (if display self.display= else self.testflag=)
    # i.e. on_toggled_option_change(self, option, val) -> imageproc
    def on_display_option_change(self, data):
        self.cv.update_cam_state(data)
        pass

    def on_test_mode_change(self, data):
        self.cv.update_test_mode(data)
        pass


# app = App()
# app.geometry("300x400")
# app.mainloop()