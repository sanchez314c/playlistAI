# Deployment

PlaylistAI is a local CLI tool, not a server application. "Deployment" means setting it up to run automatically on a schedule.

## Manual runs

For one-off organization:

```bash
cd ytai-playlist-editor/yt-playlist
python src/main.py --organize
```

Always run `--dry-run` first when using a new config or after changing categories:

```bash
python src/main.py --dry-run
```

## Automated daily runs (Linux cron)

The tool can run daily to keep newly added Watch Later videos sorted.

### Step 1: Confirm auth works non-interactively

The first authentication requires a browser. After that, `token.pickle` handles it silently. Confirm:

```bash
python src/main.py --status
```

If it shows `Auth: Valid` without opening a browser, you're good.

### Step 2: Add cron entry

```bash
crontab -e
```

Add this line (adjust paths):

```
0 8 * * * cd /absolute/path/to/playlistAI/ytai-playlist-editor/yt-playlist && /absolute/path/to/venv/bin/python src/main.py --organize >> logs/cron.log 2>&1
```

This runs at 8am every day. Output goes to `logs/cron.log`.

To find the Python binary in your venv:

```bash
which python  # when venv is active
# e.g. /home/user/playlistAI/ytai-playlist-editor/yt-playlist/venv/bin/python
```

### Step 3: Test the cron command manually

Run the exact cron command in your terminal before relying on it to confirm paths are correct:

```bash
cd /absolute/path/to/playlistAI/ytai-playlist-editor/yt-playlist && /absolute/path/to/venv/bin/python src/main.py --organize
```

## Automated daily runs (macOS launchd)

Create a plist file at `~/Library/LaunchAgents/com.playlistai.organize.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.playlistai.organize</string>
    <key>ProgramArguments</key>
    <array>
        <string>/absolute/path/to/venv/bin/python</string>
        <string>/absolute/path/to/playlistAI/ytai-playlist-editor/yt-playlist/src/main.py</string>
        <string>--organize</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/absolute/path/to/playlistAI/ytai-playlist-editor/yt-playlist</string>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>8</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/absolute/path/to/playlistAI/ytai-playlist-editor/yt-playlist/logs/launchd.log</string>
    <key>StandardErrorPath</key>
    <string>/absolute/path/to/playlistAI/ytai-playlist-editor/yt-playlist/logs/launchd.log</string>
</dict>
</plist>
```

Load it:

```bash
launchctl load ~/Library/LaunchAgents/com.playlistai.organize.plist
```

## Automated daily runs (Windows Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task > name it "PlaylistAI Daily"
3. Trigger: Daily, at 8:00 AM
4. Action: Start a program
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `src\main.py --organize`
   - Start in: `C:\path\to\playlistAI\ytai-playlist-editor\yt-playlist`

## Monitoring

Logs are written to `ytai-playlist-editor/yt-playlist/logs/` with names like `organizer_20260314.log`. Check these after runs.

Run history is queryable:

```bash
python src/main.py --list-runs
```

## Token expiry

Google OAuth tokens expire and need refresh. The tool handles this automatically on each run using the refresh token in `token.pickle`. If the refresh token is revoked (e.g., you revoke app access in Google Account settings), you'll need to re-authenticate interactively.

If running unattended fails with an auth error, run interactively once to refresh the token:

```bash
python src/main.py --status
```

If it asks to authenticate, complete the browser flow. The new token is saved and future automated runs will work again.

## Quota considerations

The YouTube API allows 10,000 units/day. A full run on a library with 500+ Watch Later videos can use 1,000-3,000 units. If you have many videos, daily runs may approach the limit. The tool tracks quota in `--status` output.

If you hit the daily limit, the run exits with a quota error. The progress is saved and `--resume` the next day will pick up where it left off.
