awesome project #2
if done well this can be MODERN DAY IPOD!!! 
currently this awesome project controls spotify track and device playback, as well as  (CURRENT VERSION: V3)

im working on making it more secure..... utmost priority....

Quick Start (only start Lol)
1. assemble hardware
2. start fast api server copy paste this into powershell
    uvicorn APIcontrolla:app --host 0.0.0.0 --port 5000
3. connect pico to wifi if you havent already by running picowifi.py
4. upload relevant files to pico
    > STATEMACHINE.py, SYMSCENE.py, HARDWARE.py
    > picowifi.py, pico_secrets.py
5. run main.py on the pico
6. eureka 

V1
    1. Physical assembly                    - DONE
        > Previous and next buttons
        > Screen integration (for fun)
    2. Spotify, Wireless Integration        - DONE
    3. (optional) Graphic interface         - Monkey Done, real work TBD

V2
    1. Pico can connect to spotify independently without my http host
    2. MAKE A PROGRAM TO DEAL WITH WIFI CUTOUTS AND RECONNECTION
    3. make an actually good graphic interface
        > how do i deal with scene switching etc? looking for a good library...
        > A: smtg like a state machine? 

V3 
    1. NEW Physical Assembly with Protoboard (no breadboard)    - DONE
    2. NEW Graphic Interface (State Machines) - Done
        > Plan out 2-3 first layouts
        > implement
        > I want a pixel mapping app/interface that i can use to design my thing pixel by pixel 
          (and import photos etc) and then it'll output the pixel string or wtv it is
    3. CLEAN UP FILE STRUCTURE - doneish

V4
    Summary of what was achieved: """"""""""""""""

    1. MAKE IT BATTERY POWERED
    2. 
