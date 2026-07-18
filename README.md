ALTTAB
Python + C++ (soon) application that detects changes in video feed target region and automatically minimizes the target window

## Sections
App
- GUI
- Change parameters of image processing
- Tkinter, pywinauto (get list of windows)

Image Processing
- Determines when target region of image has substantially changed (person passes by)
- Minimize target window on detection
- OpenCV, numpy

## TODO
* Refactor to follow structure shown below
* Input validation
* Exception handling
* Closing GUI should close Watcher (OpenCV) as well
* More configurables like sliding window size and delay before next detection
* Testing mode: users can test detection trigger via a system sound
* More intuitive way to know the threshold level, maybe via a viewable plot 
* Better way to approach the ROI object
* Headless version that allows showing camera for user to get bounding box

## Goals
- Get a basic UI (Tkinter)
- Get OpenCV to show our camera feed to the UI
- Create a system for specifying a bounding box where the image processing will occur (target region)
    - possibly cursor over camera feed shows coordinates, then enter co-ords into entry field
- show the camera feed that is inside the bounding box next to the camera feed
- attempt some basic change detection algorithm; opencv->numpy
    - greatly reduce resolution of target region
    - aggregate a central value
    - calculate a baseline overtime
    - if aggregate deviates from baseline by certain threshold, trigger a detection
- evaluate the accuracy of the change detection algorithm, must be able to pick up people walking past the target region

### Detecting change
I want to try to implement first a method I had thought of, although it is just using the frame's mean pixel values and this is mostly about determining whether I can implement this basic algorithm well enough. I am aware of OpenCV's built-in motion detection algorithms

Plan was to aggregate grayscale values (mean) each frame, and determine baseline, and trigger upon certain deviation from baseline. Baseline is determined using a sliding window mean of last 5 frame means.

mean_frame - mean_window = deviation

This does mean if target window is large enough, small movements are not going to be detected unless threshold is set lower, a problem background subtraction does not have as it retains changes between each pixel

### Getting list of windows
pywinauto Desktop().windows() also gets Taskbar and Program Manager window, which we don't want to show in list. To differentiate these windows, I analyzed window.get_properties() dicts for different windows and found "friendly_class_name" key is different for Taskbar and Program Manager, small sample of windows only

### Tkinter approach
Tkinter is used to build the GUI. OOP is used to prevent repetition and extend the functionality of certain tkinter widgets/classes like StringVars that cut off at n characters

### Threading
Apparently some of OpenCV methods are not thread-safe, cv.namedWindow makes a window in one thread, cv.imshow writes to the same window from another thread, freezing application.
I learnt that windows are thread affine, a window is bound to the thread that created it. This is because libraries that manage windows and UI are single-threaded, as multi-threading adds complexity and overhead and offers little benefit due to the nature of UI elements.
``` py
cv.namedWindow("cam") # main thread
def loop():
    ...
    cv.imshow("cam", img) # background thread, application will freeze here
    ...
Thread(target=loop).start()
```

Also it seems the minimization must happen in its own thread, if code in minimize_target is in loop, application freezes on trigger
``` py
def loop():
    ...
    threading.Thread(target=self.minimize_target).start() # if I minimize here it freezes
    ...

def minimize_target(self):
    target = pywinauto.Desktop(backend="uia").window(title_re=self.target_window)
    target.minimize()
```

### Integration
GUI runs in main thread, Watcher's window setup and loop runs in background thread

GUI invokes:
* Watcher.update_cam_state() - for cam and roi visibility changes
* Watcher.update_target_window() - when changing target window
* Watcher.update_cv_params() - when changing image processing values like scale factor
GUI may use queue object in future for thread safety, did not for now as I would need multiple queues per option type or way to parse dicts of different shapes to determine change, may need to standardize "event" model there

Watcher should own queue and a getter to queue

### Minimizing
GUI has list of valid windows' names, can only pass name and not window reference object due to how tk.OptionMenu works, may work on extending that. For now, we pass the window title to image processing by invoking its update_target_window(title) method and the window is looked up

UIAWrapper wraps handle of window, Application (Application.connect) -> window (app.window) -> hwndwrapper -> minimize

### Structure
TODO:

<img width="412" height="438" alt="{634125EF-5C6A-4B41-B7FD-B45B80868736}" src="https://github.com/user-attachments/assets/d404e08a-8725-4a79-bda7-866109d303fe" />

### Future
ROI persists, roi.is_valid true when roi is "finalized". On first start, roi is valid and is entire screen.
Qualms:
ROI starting as entire screen; should probably be None. In loop, if None, roi = screen -> process roi
ROI changes to full screen while roi 
