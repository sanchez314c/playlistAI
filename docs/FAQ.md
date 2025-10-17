# FAQ

## Setup

**Q: I get "OAuth credentials not found" when I run the tool.**

The tool is looking for `config/client_secret.json` relative to the project root (`ytai-playlist-editor/yt-playlist/config/client_secret.json`). Download the OAuth 2.0 credentials from Google Cloud Console (APIs & Services > Credentials > download JSON) and save it there. See [INSTALLATION.md](INSTALLATION.md) for the full walkthrough.

**Q: The browser doesn't open during authentication.**

This can happen when running over SSH or in a headless environment. The tool uses `run_local_server(port=0)` which tries to open a browser. If that fails, try running on a machine with a display, or look at the URL printed to stdout and open it manually in any browser.

**Q: I already authenticated but now it's asking again.**

The `token.pickle` file may have been deleted, moved, or its refresh token was revoked. Running the tool again will re-authenticate. If you revoked the app's access in your Google Account settings, you'll always need to re-auth after doing that.

## Watch Later

**Q: The tool says it can't access Watch Later.**

YouTube's Watch Later playlist (ID: `WL`) has API access restrictions for some accounts. The tool automatically falls back to searching your playlists for one with "watch later" in the name. If you have a playlist called "Watch Later 2" or similar, it will use that.

To explicitly set a source playlist, edit `config/organizer_config.json` and add it to `source_playlists`:

```json
{
  "source_playlists": ["Watch Later 2"]
}
```

**Q: How do I organize a playlist other than Watch Later?**

Set `source_playlists` in the config:

```json
{
  "source_playlists": ["To Sort", "Inbox"]
}
```

Or use interactive mode (`python src/main.py`) and choose your source during setup.

## Categories

**Q: A video ended up in the wrong category.**

The categorizer uses keyword scoring. A video can score for multiple categories and the highest wins. Use `analyze_video()` to see the full score breakdown:

```python
from src.organizer.categorizer import VideoCategorizer
from src.api.client import Video

categorizer = VideoCategorizer()
video = Video(video_id="", title="Your Video Title Here")
analysis = categorizer.analyze_video(video)
print(analysis)
```

Then adjust the keywords or exclude_keywords in `config/organizer_config.json` or in `src/core/config.py`.

**Q: Some videos are not being categorized at all.**

Videos below the minimum confidence threshold (15.0) are left uncategorized. This usually means the title doesn't contain any keywords that match your configured categories. Either add keywords to your categories or accept that the video doesn't fit a category.

**Q: Can I add my own categories?**

Yes. In interactive mode, choose "Add new category" and enter a name and keywords. Or directly edit `config/organizer_config.json`. Or add to `Config._get_default_categories()` in `src/core/config.py` to make it a permanent default.

**Q: What is "priority" on categories?**

Categories are evaluated in order of descending priority. If a video scores for both "AI & Technology" (priority 90) and "Education & Learning" (priority 55), AI & Technology is returned because it wins in a scoring tie. Priority is also a multiplier: `final_score = raw_score * (priority / 100)`.

## Quota

**Q: I hit the API quota limit.**

YouTube Data API allows 10,000 units/day. List operations cost 1 unit, writes cost 50 units. If you hit the limit mid-run, progress is saved. Run with `--resume` the next day to continue:

```bash
python src/main.py --resume
```

**Q: How do I check how much quota I've used?**

```bash
python src/main.py --status
```

The `QuotaTracker` is session-only though, so it resets when the process exits. For precise tracking, watch the Google Cloud Console dashboard (APIs & Services > YouTube Data API v3 > Quotas).

## Backup and recovery

**Q: Something went wrong. How do I undo what the tool did?**

Use `--rollback` with the backup file created before the run:

```bash
python src/main.py --rollback data/backups/COMPLETE_BACKUP_20260114_143022.json
```

This re-adds videos that were removed from playlists. It does not undo added videos. For a full undo, you'd need to manually remove videos from the target playlists.

Backups are stored in `ytai-playlist-editor/yt-playlist/data/backups/`.

**Q: How do I create a backup without organizing?**

```bash
python src/main.py --backup
```

**Q: Where are the backup files?**

`ytai-playlist-editor/yt-playlist/data/backups/COMPLETE_BACKUP_YYYYMMDD_HHMMSS.json`

## Automation

**Q: Can this run automatically every day?**

Yes. See [DEPLOYMENT.md](DEPLOYMENT.md) for cron (Linux), launchd (macOS), and Task Scheduler (Windows) setup.

**Q: Will it re-organize videos that are already sorted?**

No. The duplicate detection (`skip_duplicates: true`) checks whether a video is already in the target playlist before adding it. Already-organized videos are skipped.
