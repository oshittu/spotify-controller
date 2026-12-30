import SYMSCENE
import time
import HARDWARE, urequests, gc, picowifi

PAGE_HOME = 0
PAGE_SETTINGS = 1
PAGE_QUEUE = 2
PAGE_LIBRARY = 3
PAGE_SCREENSAVER = 4
PAGE_LOAD = 5

SERVER = "http://192.168.1.78:5000"

current_page = PAGE_SCREENSAVER
page_just_changed = True
currentSong = None


def run_home():
    global current_page, page_just_changed  # mandatory declaration

    if page_just_changed:
        SYMSCENE.drawHome1()
        page_just_changed = False

    background_check()

    # button press handling
    if HARDWARE.b0.value():
        time.sleep(0.2)

    if HARDWARE.b1.value():
        time.sleep(0.2)

    if HARDWARE.b2.value():
        time.sleep(0.2)

    if HARDWARE.b3.value():
        SYMSCENE.homeNext()
        time.sleep(0.2)

    if HARDWARE.b4.value():
        time.sleep(0.2)

    if HARDWARE.b5.value():
        current_page = PAGE_QUEUE
        page_just_changed = True
        time.sleep(0.2)

def run_queue():
    if HARDWARE.b0.value():
        time.sleep(0.2)

    if HARDWARE.b1.value():
        time.sleep(0.2)

    if HARDWARE.b2.value():
        time.sleep(0.2)

    if HARDWARE.b3.value():
        time.sleep(0.2)

    if HARDWARE.b4.value():
        time.sleep(0.2)

    if HARDWARE.b5.value():
        time.sleep(0.2)

def run_screensaver():
    global current_page, page_just_changed, currentSong  # mandatory declaration
    #background_check()
    #HARDWARE.testButtons()
    
    if page_just_changed:
        SYMSCENE.drawScreensaver()
        page_just_changed = False
        gc.collect()

    # button press handling
    if HARDWARE.b0.value():
        urequests.post(SERVER + "/previous")
        time.sleep(1)
        page_just_changed = True

    if HARDWARE.b1.value():
        urequests.post(SERVER + "/next")
        time.sleep(1)
        page_just_changed = True

    if HARDWARE.b2.value():
        urequests.post(SERVER + "/play/Alexa")
        time.sleep(0.2)

    if HARDWARE.b3.value():
        urequests.post(SERVER + "/play/Google")
        time.sleep(0.2)

    if HARDWARE.b4.value():
        # trigger redraw (song change)
        page_just_changed = True
        time.sleep(0.2)

    if HARDWARE.b5.value():
        picowifi.connect()
        time.sleep(0.2)

def run_loading():
    global current_page, page_just_changed, currentSong  # mandatory declaration
        
    SYMSCENE.drawLoading1()
    page_just_changed = False

    if(picowifi.isConnected()) :
        current_page = PAGE_SCREENSAVER
        page_just_changed = True
    else:
        picowifi.connect()
    
def background_check():
    global current_page, page_just_changed  # mandatory declaration
    # i think that the background check will have to be threaded and concurrent

    # checkSpotifyConnectivity()
    # checkWifiConnectivity()
    # checkSongChange() # to trigger cover change
    
def checkSpotifyConnectivity():
    # run a simple spotify api call over and over til its connected
    pass

def checkSongChange(currentSong):
    
#     while(True):
#         songPlaying = urequests.get(SERVER + "/getCurrentSong")
#         if currentSong is not songPlaying:
#             return True
#         else:
#             return False
    pass

def testSpotipyAccess():
    print("attempting spotipy connection...")
    for attempt in range(5):
        user = urequests.get(SERVER + "/getUser")
        if(user == "toeme"):
            print("successfully accessed spotipy")
            break
        else:
            print(user)
        time.sleep(2)
    else:
        print("failed to connect to spotipy")

state_machine = {
    PAGE_HOME: run_home,
    PAGE_QUEUE: run_queue,
    PAGE_SCREENSAVER: run_screensaver,
    PAGE_LOAD: run_loading
}

def run():
    while True:
        state_machine[current_page]()
        time.sleep(0.01)