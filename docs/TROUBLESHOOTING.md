# Troubleshooting

## Authentication errors

### "OAuth credentials not found"

```
OAuth credentials not found at: /path/to/config/client_secret.json
```

The file needs to be at `ytai-playlist-editor/yt-playlist/config/client_secret.json`. Download it from Google Cloud Console (APIs & Services > Credentials > your OAuth 2.0 client > Download JSON). Rename the downloaded file to `client_secret.json`.

### "Token refresh failed"

The refresh token was revoked or expired in a way that can't be silently refreshed. Delete `config/token.pickle` and run the tool again. It will re-authenticate via browser.

### "invalid_client" during browser auth

The `client_secret.json` is malformed or from a different project. Re-download from Google Cloud Console. Make sure you downloaded the OAuth 2.0 client credentials, not service account credentials.

### "Access Not Configured: YouTube Data API v3 has not been used"

Go to Google Cloud Console > APIs & Services > Library > search "YouTube Data API v3" > click Enable.

## API errors

### "quotaExceeded"

```
YouTube API quota exceeded. Try again tomorrow.
```

You've hit the 10,000 unit/day limit. Progress is saved. Run with `--resume` tomorrow:

```bash
python src/main.py --resume
```

The `QuotaTracker` in `core/logger.py` shows usage per session. For accurate totals, check Google Cloud Console > APIs & Services > YouTube Data API v3 > Quotas.

### "403 Forbidden" that is not quota

The authenticated account may not have permission to access or modify the playlist. This can happen with shared playlists or playlists owned by a different account. Check `src/api/client.py` — the `_api_call()` method re-raises non-quota 403 errors.

### "404 Not Found"

A playlist or video was referenced that no longer exists. The client returns `None` for 404s and logs a warning. The video operation is marked as `FAILED` in the progress tracker.

### Watch Later not accessible

```
WARNING | Cannot access WL playlist: ...
```

YouTube restricts Watch Later API access for many accounts. The tool automatically searches for user-created playlists with "watch later" in the name. Add your actual source playlist explicitly:

```json
{
  "source_playlists": ["Watch Later 2"]
}
```

## Categorization issues

### Videos ending up in the wrong category

Use `analyze_video()` to debug:

```python
from src.organizer.categorizer import VideoCategorizer
from src.api.client import Video

categorizer = VideoCategorizer()
v = Video(video_id="", title="Problematic Video Title Here")
print(categorizer.analyze_video(v))
```

This prints scores for every category. The highest score wins. To fix:

- If a keyword is matching the wrong category, add it to `exclude_keywords` for that category
- If the right category is not scoring, add more keywords to it

### Too many uncategorized videos

Lower the minimum confidence threshold in `src/organizer/categorizer.py`:

```python
MIN_CONFIDENCE = 10.0  # default is 15.0
```

Or add more keywords to catch edge cases.

### Categorization very slow

The first run compiles all regex patterns. Subsequent calls to `categorize()` use pre-compiled patterns and should be fast. If processing 1000+ videos is slow, the bottleneck is more likely the API calls between videos (the 1-second delay between API calls is intentional rate limiting).

## File and path issues

### "No such file or directory: config/organizer_config.json"

The config file is created automatically on first save via interactive setup. Run `python src/main.py` and complete the interactive setup, or copy a sample config and save it to `config/organizer_config.json`.

### Progress files not found

```
WARNING | Progress file not found: data/progress/progress_RUNID.json
```

The progress directory is created automatically by `get_project_paths()`. If it's missing, check that you're running from `ytai-playlist-editor/yt-playlist/` or that `get_project_paths()` is correctly resolving to the project root.

## Interrupted runs

### How to resume after Ctrl+C

```bash
python src/main.py --resume
```

This finds the latest `in_progress` run in `data/progress/` and resumes from pending operations.

### Run shows as "in_progress" but was never interrupted

If the process crashed without calling `complete_run()`, the status stays `in_progress`. Run with `--resume` to complete it, or check `--list-runs` to confirm the state.

### "No incomplete runs found"

Either no run was started, or the progress directory is empty/missing. Start a fresh run with `--organize`.

## Backup and rollback

### Rollback only partially restored

`rollback()` re-adds videos that were in the backup but are now missing from playlists. It does not remove videos that were added. For a complete undo, manually remove the newly added videos from category playlists.

### Backup file very large

Backup files contain full metadata for every video in every playlist. A library with 86 playlists and 1,011 videos produces a backup of around 5-15 MB. This is expected.

## General debugging

Enable verbose mode for full tracebacks:

```bash
python src/main.py --organize --verbose
```

Check the daily log file:

```bash
tail -f ytai-playlist-editor/yt-playlist/logs/organizer_$(date +%Y%m%d).log
```

Run the test suite to confirm the core logic is intact:

```bash
python -m pytest tests/ -v
```
