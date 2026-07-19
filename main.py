import queue
import cv2 as cv
import numpy as np
import time
from dataclasses import dataclass
import gui
import threading
import pywinauto

@dataclass
class ROI:
    x1 : int
    y1 : int
    x2 : int
    y2 : int
    is_valid: bool

    def __iter__(self):
        return iter((self.x1,self.y1,self.x2,self.y2))


class Watcher:
    def __init__(self):
        self.cam = cv.VideoCapture(0)
        # self.queue = queue.Queue()

        self.roi = self.init_roi()

        self.cam_states = {"cam": True, "roi": True}
        self.cam_state_updated = {"cam": False, "roi": False}
        
        self.target_window = None

        self.image_params = {"threshold": 5, "scale_factor": 8, "quantization": 32}

        self.kill_sig = False

        # Considered where good place to run thread, found its good in constructor so no need manually run thread/loop
        self.main_thread = threading.Thread(target=self.run)
        self.main_thread.start()

    def init_roi(self):
        ret, val = self.cam.read()
        h, w = val.shape[0:2]
        return ROI(0, 0, w, h, True)

    def init_cam(self):
        pass

    def handle_mouse_event(self, type, x, y, flags, params):
        roi = self.roi
        if type == cv.EVENT_LBUTTONDOWN:
            roi.is_valid = False
            roi.x1 = x
            roi.y1 = y
        if type == cv.EVENT_MOUSEMOVE and flags: # flags is 1 if left mouse button down
            roi.x2 = x
            roi.y2 = y
        if type == cv.EVENT_LBUTTONUP:
            if x < roi.x1:
                roi.x1, roi.x2 = x, roi.x1
            if y < roi.y1:
                roi.y1, roi.y2 = y, roi.y1
            roi.is_valid = True
    
    # def get_queue(self):
    #     return self.queue

    def run(self):
        self.d = pywinauto.Desktop(backend="uia")

        cv.namedWindow("Source")
        cv.setMouseCallback("Source", self.handle_mouse_event)

        self.loop()

    def loop(self):
        # considered putting in __init__/making global attributes but better here, no pollute instance variables, 
        # hidden from other methods, and only needed here
        window_length = 5
        window = [0 for i in range(window_length)]
        window_i = 0

        detect_cd_end = 0

        while True:
            ret, frame = self.cam.read()

            x1, y1, x2, y2 = self.roi
            cv.rectangle(frame, (x1, y1), (x2, y2), (0,0,0), 2)

            self.cam_imshow(frame)

            if self.roi.is_valid:
                roi = frame[y1:y2, x1:x2]
            else:
                roi = frame

            th, sf, qu = self.image_params.values()
            roi = cv.resize(roi, None, fx=(1/sf), fy=(1/sf), interpolation=cv.INTER_NEAREST)
            roi = cv.cvtColor(roi, cv.COLOR_RGB2GRAY)
            roi = roi // qu * qu + qu // 2

            roi_mean = np.mean(roi)
            window[window_i % window_length] = roi_mean
            window_i += 1
            window_mean = np.mean(window)
            difference = abs(roi_mean - window_mean)

            if difference > th and time.time() > detect_cd_end:
                if self.target_window:
                    threading.Thread(target=self.minimize_target).start()
                detect_cd_end = time.time() + 5

            self.roi_imshow(roi, sf)

            if cv.waitKey(1) == ord("q") or self.kill_sig:
                break
        cv.destroyAllWindows()
    
    #improve variable names here
    def cam_imshow(self, frame):
        cam_updated = self.cam_state_updated["cam"]
        if self.cam_states["cam"]:
            cv.imshow("Source", frame)
            if cam_updated:
                cv.setMouseCallback("Source", self.handle_mouse_event)
        elif cam_updated:
            cv.destroyWindow("Source")
            self.cam_state_updated["cam"] = False

    def roi_imshow(self, roi, sf):
        if self.cam_states["roi"]:
            roi = cv.resize(roi, None, fx=sf, fy=sf, interpolation=cv.INTER_NEAREST)
            cv.imshow("ROI", roi)
        elif self.cam_state_updated["roi"]:
            cv.destroyWindow("ROI")
            self.cam_state_updated["roi"] = False

    def minimize_target(self):
        target = self.d.window(title_re=self.target_window)
        target.minimize()

    def update_target_window(self, t):
        self.target_window = t["target"]

    def update_image_params(self, d):
        self.image_params = d

    def update_cam_state(self, d):
        self.cam_states[d["type"]] = d["value"]
        self.cam_state_updated[d["type"]] = True

    def kill(self):
        self.kill_sig = True

    def update_cam_state_q(self, d):
        self.queue.put(d)
        pass


# q = queue.Queue()
# w = threading.Thread(target=Watcher)
w = Watcher()
a = gui.App(cv=w)
a.mainloop()
w.kill()
