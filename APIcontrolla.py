"""
September 7th 2026
Push physical buttons to seek through spotify tracks

NOTES
    1. What spotipy command to seek through tracks - DONE
    2. How to http it                              - DONE
    3. Wifi connect the pico and http it           - DONE, but...
                                                    i wanna revise w a program that doesnt depend
                                                    on my laptop as an http host middleman

                                                    turns out middleman is needed cuz spotipy is heavy

September 28th 2026
imma figure it out       

SERVER = "http://192.168.1.78:5000"
"""

import spotipy
import json
import os
import SYMBOLS
from spotipy.oauth2 import SpotifyOAuth
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
app = FastAPI()
from dotenv import load_dotenv
load_dotenv()

# spotify details 
username = 'toeme'
# made up spotipy configs
scopes = "user-read-playback-state user-modify-playback-state"
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.environ["SPOTIFY_CLIENT_ID"],
    client_secret=os.environ["SPOTIFY_CLIENT_SECRET"],
    redirect_uri=os.environ["SPOTIFY_REDIRECT_URI"],
    scope="user-read-playback-state user-modify-playback-state",
))

DEVICES = {
    'Alexa': 'a5b7770f-2883-4188-b214-44a7905ab26f_amzn_1',
    'Google': '0025237bd65db2406276de6975a049ad',
    'tomilaptop': 'cb55267d486c2082da9fd19a923268626c116052',
    'tomiphone': '4faa5155ec7b663dfcfcea81c3671575a42eda5b',
}

COVERS_DIR = Path(__file__).with_name("covers")
IMAGES_DIR = Path(__file__).with_name("images")

@app.post("/next")
def nextTrack():
    sp.next_track(device_id=None)
    print("NEXT")

@app.post("/previous")
def previousTrack():
    sp.previous_track(device_id=None)
    print("BACK")

@app.post("/play/{device}")
def play(device: str):
    dId = DEVICES.get(device) # device ID
    if dId is None:
        raise HTTPException(status_code=404, detail="Unknown Spotify device")

    sp.transfer_playback(
        device_id = dId,
        force_play=True,
    )
    print(f"{device} is playing... listen and learn", flush=True)
    return {"ok": True, "device": device}

@app.get("/getPlaybackDump")
def getPlaybackDump():
    playback = sp.current_playback()
    if playback:
        return json.dumps(playback, indent=4)
    else:
        return "fail"

@app.get("/getAlbumName")
def getAlbumName():
    playback = sp.current_user_playing_track()
    album = playback["item"]["album"]["name"]
    return album

@app.get("/getAlbumID")
def getAlbumID():
    playback = sp.current_user_playing_track()
    albumID = playback["item"]["album"]["id"]
    return albumID

@app.get("/getCurrentSong")
def getCurrentSong():
    # playback = sp.current_user_playing_track()
    # song = playback["item"]["name"]
    # return song

    playing = sp.currently_playing()
    song = playing["item"]["name"]
    return song

@app.get("/getUser")
def getUser():
    player = sp.current_user()
    userID = player["display_name"]
    return userID

@app.get("/getQueue")
def getQueue():
    queue = []
    data = sp.queue()
    for index, item in enumerate(data.get('queue', []), start=1):
        track_name = item['name']
        artist_name = item['artists'][0]['name']
        print(f"{index}. {track_name} - {artist_name}")
        queue.append(f"{track_name} - {artist_name}")
    return queue

@app.get("/getDevices") #unfinished
def getDevices():
    data = sp.devices()
    devices = []
    for device in data:
        pass
    print(json.dumps(data, indent=4))


@app.get("/covers/{album_id}/{size}")
def getAlbumCover(album_id: str, size: int):
    if size not in (64, 200):
        raise HTTPException(status_code=404, detail="Unsupported cover size")

    cover_path = COVERS_DIR / "{}-{}.bin".format(album_id, size)
    if not cover_path.is_file():
        if album_id != getAlbumID():
            raise HTTPException(status_code=404, detail="Cover file not found")

        from convert_cover import convert_current_album

        convert_current_album()
        if not cover_path.is_file():
            raise HTTPException(status_code=404, detail="Cover file not found")

    expected_bytes = size * size * 2
    if cover_path.stat().st_size != expected_bytes:
        raise HTTPException(status_code=500, detail="Cover file has an invalid size")

    return FileResponse(cover_path, media_type="application/octet-stream")

@app.get("/getCoverURL64")
def getCoverURL64():
    playback = sp.current_user_playing_track()
    url64 = playback["item"]["album"]["images"][2]["url"]
    return url64

@app.get("/getCoverURL300")
def getCoverURL300():
    playback = sp.current_user_playing_track()
    url300 = playback["item"]["album"]["images"][1]["url"]
    return url300

@app.get("/images/{image_key}")
def getImg(image_key: str):
    # 1. Look up the image dimensions in your SYMBOLS dictionary
    image_info = SYMBOLS.images.get(image_key)
    if not image_info:
        raise HTTPException(status_code=404, detail="Image not found in SYMBOLS dictionary")
        
    filename = image_info["filename"]
    width = image_info["width"]
    height = image_info["height"]
    
    image_path = IMAGES_DIR / filename
    
    # 2. If the .bin file doesn't exist, convert it on the fly
    if not image_path.is_file():
        from convert_image import process_image
        
        # Assumes your source image is named the same as the key (e.g., mikuSing1.png)
        source_png = IMAGES_DIR / f"{image_key}.png"
        if not source_png.exists():
            raise HTTPException(status_code=404, detail=f"Source PNG '{source_png.name}' not found")
            
        process_image(str(source_png), width, height)
        
        if not image_path.is_file():
            raise HTTPException(status_code=500, detail="Image conversion failed")

    # 3. Verify the binary file size is perfectly matched for the screen
    expected_bytes = width * height * 2
    if image_path.stat().st_size != expected_bytes:
        raise HTTPException(status_code=500, detail="Image file has an invalid size")

    # 4. Stream the raw binary back to the Pico
    return FileResponse(image_path, media_type="application/octet-stream")