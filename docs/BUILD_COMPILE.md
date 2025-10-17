# Build and Run

PlaylistAI is a pure Python project with no compilation step. There is no build artifact to produce. You run it directly from source.

## Running from source

### Linux

```bash
cd playlistAI
./run-source-linux.sh
```

The script:
1. Changes to the script directory
2. Creates a `venv` if one doesn't exist
3. Activates the venv
4. Runs `pip install -r requirements.txt`
5. Runs `python src/main.py`

Or manually:

```bash
cd ytai-playlist-editor/yt-playlist
pip install -r requirements.txt
python src/main.py
```

### macOS

```bash
./run-source-mac.sh
```

Same logic as the Linux script.

### Windows

```bat
run-source-windows.bat
```

## Running with flags

The launch scripts run the interactive mode. For CLI flags, call `src/main.py` directly:

```bash
cd ytai-playlist-editor/yt-playlist
source venv/bin/activate
python src/main.py --organize --dry-run
```

## Running tests

```bash
cd ytai-playlist-editor/yt-playlist
python -m pytest tests/ -v
```

Or without pytest:

```bash
python tests/test_categorizer.py
python tests/test_config.py
```

## Dependencies

All dependencies are in `ytai-playlist-editor/yt-playlist/requirements.txt`:

```
google-api-python-client>=2.100.0
google-auth-httplib2>=0.1.0
google-auth-oauthlib>=1.0.0
```

For development only: `pytest>=7.0.0` (not in requirements.txt, install separately).

## No packaging

There is no setup.py, pyproject.toml, or wheel. This tool is designed to run from a local clone, not to be installed as a package.

If you want to run it from anywhere on your system, create a shell alias:

```bash
# Add to ~/.bashrc or ~/.zshrc
alias playlistai='cd /path/to/playlistAI/ytai-playlist-editor/yt-playlist && source venv/bin/activate && python src/main.py'
```

## Automation (cron)

To run daily at 8am on Linux:

```bash
crontab -e
```

Add:

```
0 8 * * * cd /path/to/playlistAI/ytai-playlist-editor/yt-playlist && /path/to/venv/bin/python src/main.py --organize >> logs/cron.log 2>&1
```

Replace `/path/to/playlistAI` with the actual path. Use absolute paths in cron entries. See [DEPLOYMENT.md](DEPLOYMENT.md) for more detail.
