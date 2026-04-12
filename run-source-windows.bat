@echo off
echo === Running PlaylistAI from source (Windows) ===

if not exist "venv" python -m venv venv
call venv\Scripts\activate
pip install -r ytai-playlist-editor\yt-playlist\requirements.txt -q
python ytai-playlist-editor\yt-playlist\src\main.py %*
