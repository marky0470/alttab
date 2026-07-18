# ALTTAB
Python + C++ (soon) application that detects changes in video feed target region and automatically minimizes the target window

## Sections
App
- GUI
- Change parameters of CV
- Tkinter, pywinauto (get list of windows)

Computer vision
- Determines when target region of image has substantially changed (person passes by)
- Minimize target window on detection
- Python
- OpenCV, numpy, 

## Goals
Current Goal:
Get image processing set up, simple change detection

Goals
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

Change detection
Plan is to aggregate grayscale values each frame, and determine baseline, and trigger upon certain deviation from baseline,
can try sobel edge detection at some point
consider colored image processing, may be better to detect change in color
consider that once a person is fully in the ROI, them moving around slowly in the ROI no longer triggers change detection, solution may be to manually set a baseline (on new ROI set)

Average all pixel values of frame (avf), average of pixel values for n frames (avn), avn - avf = deviation, 
if deviation is a percent, what is 100% deviation?

Getting list of windows
pywinauto Desktop().windows() also get Taskbar and Program Manager window, which we don't want
I analyzed window.get_properties() dicts for all windows and found "friendly_class_name" key is different for Taskbar and Program Manager, small sample of windows only

Tkinter approach
I use Tkinter to build the GUI. OOP prevent to repetition, also extend functionality of certain widgets/classes in tkinter

Threading Issue
Apparently some of OpenCV methods are not thread-safe, cv.namedWindow makes a window in one thread, cv.imshow writes to the same window from another thread, the application freezes.
Windows are thread affine, a window is bound to the thread that created it. Libraries that manage windows and UI are single-threaded, as multi-threading adds complexity and overhead and offers little benefit due to the nature of UI elements.

pywinauto minimize also needed to be in

Integration
Integration was not smooth, CV needs queue object, GUI must put updates to parameters/configs/settings onto queue, CV gets from loop while in queue and updates parameters when necessary

UIAWrapper
UIAWrapper wraps handle of window, but can only pass strings from OptionMenu. Application (Application.connect) -> window (app.window) -> hwndwrapper -> minimize

Structure
Watcher
    __init__
        queue setup
        roi setup
        params setup (th, sf, qu, showcam, showroi)
        thread setup
        thread start
    roi
    handlemouse
    thread
        window setup
        mousecallback setup
    loop
        cam read
        queue read
        param update
        show cam
        process cam
        smooth roi
        detect change
        minimize window
        show roi

How can does GUI tell CV what settings have changed?
camera visibility changes used to invoke CV.update_cam_state()
currently GUI puts the state changes to the CV.queue attribute directly, and CV.get_nowait() gets them



Future:
ROI persists, roi.is_valid true when roi is "finalized". On first start, roi is valid and is entire screen.
Qualms:
ROI starting as entire screen; should probably be None. In loop, if None, roi = screen -> process roi
ROI changes to full screen while roi-




cumulative mean over large window of time, can we calculate this fast?
is there a way to get a new mean when one value is replaced without recalculating large portion?
10 20 40 70 45/5 = 23
89 20 40 70 45/5 = 38.8

-10/5+89/5 (divisions are most expensive)
-> -10+89/5 => 79/5 = 15.8
23 + 15.8 = 38.8 (correct new mean)

normal approach (replacing window[i] -> add all -> div 5)
other approach (replacing window[i] -> window[i] + newmean/5 + windowmean)
tradeoff: 2 add operations