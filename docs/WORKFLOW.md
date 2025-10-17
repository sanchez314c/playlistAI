# Workflow

## How a normal run works

This is what happens when you run `python src/main.py --organize`.

### 1. Initialization

`YouTubePlaylistOrganizer.initialize()` runs:

1. `check_auth_status()` reads `config/token.pickle` and confirms it's valid without making API calls
2. If `client_secret.json` is missing, prints step-by-step setup instructions and exits
3. Creates `YouTubeClient` with lazy auth (no API call yet)
4. Creates `VideoCategorizer`, which pre-compiles all regex patterns for every keyword in every category

### 2. Backup

Before any changes, `create_backup()` calls `YouTubeClient.create_backup()`:

1. `get_all_playlists()` fetches your full playlist list (paginated, 50 per page)
2. For each playlist, `get_playlist_videos()` fetches all videos as a generator
3. The result is serialized to `data/backups/COMPLETE_BACKUP_YYYYMMDD_HHMMSS.json`

A library with 86 playlists and 1,000+ videos takes 2-5 minutes to back up due to the 1-second delay between API calls.

### 3. Progress tracking

`ProgressTracker.start_new_run()` creates a new `OrganizationProgress` with a `run_id` of `YYYYMMDD_HHMMSS`. The initial state is saved to `data/progress/progress_RUNID.json`.

### 4. Video collection

`collect_source_videos()` calls `get_watch_later_videos()` or iterates the `source_playlists` list from config:

1. Tries the special `WL` playlist ID first
2. If that fails (common), searches all playlists for one with "watch later" in the name
3. Yields each `Video` object one at a time

### 5. Categorization

`categorizer.categorize_batch(all_videos)` runs each video through `categorize()`:

1. Each `Video` is scored against every category
2. Scoring: title match = 3x weight, description match = 1x, multi-word bonus = 2x, channel match = +10
3. Score is multiplied by `priority / 100`
4. Exclusion rules are checked on the title only. A match returns -1 (category skipped)
5. The highest-scoring category above `MIN_CONFIDENCE = 15.0` wins
6. Returns a dict of `{category_name: [(video, CategoryMatch)]}`

Videos that don't meet the threshold are counted as uncategorized.

### 6. Operation planning

For each categorized video, a `VideoOperation` is created with status `PENDING` and added to the progress tracker. All operations are saved to the progress file.

### 7. Execution

For each pending operation:

1. `get_or_create_category_playlist()` - find or create the target playlist. Newly created playlists are recorded in the progress tracker.
2. `get_videos_in_playlist(playlist_id)` - get video IDs already in the target to check for duplicates
3. If the video is already in the target, mark `SKIPPED`
4. Otherwise, `add_video_to_playlist()` - 50 quota units per insert
5. Update operation status to `COMPLETED` or `FAILED`
6. Auto-save progress every 10 operations

### 8. Completion

`complete_run(success=True)` marks the run status and saves the final state. `_print_summary()` displays the results table.

## What happens if you interrupt mid-run

When you press Ctrl+C, the `KeyboardInterrupt` is caught in `main()`. The progress file is saved with the last completed state. Next time:

```bash
python src/main.py --resume
```

The progress tracker loads the latest `in_progress` run and re-runs all operations still marked `PENDING`.

## Dry run mode

`--dry-run` follows the same flow except:

- No backup is taken
- `get_or_create_category_playlist()` still runs (to identify what playlists would be created)
- Instead of calling `add_video_to_playlist()`, it prints `"Would move: [title] -> [category]"`
- Operations are marked `COMPLETED` in the progress file (so the dry run state is tracked)
- No changes are made to YouTube

## Rollback workflow

```bash
python src/main.py --rollback data/backups/COMPLETE_BACKUP_20260114_143022.json
```

1. Load the backup JSON
2. For each playlist in the backup, find it by title (create it if missing)
3. Get the current video IDs in the playlist
4. Add back any videos that are in the backup but missing from the current state

This is best-effort. It handles videos that were removed from playlists, but does not remove videos that were added. A full rollback requires manual cleanup of category playlists.

## Category config flow

Categories are defined in two places that merge at runtime:

1. `Config._get_default_categories()` in `src/core/config.py` - the default set
2. `config/organizer_config.json` - user's saved overrides

When `Config.load()` is called:
- If the file exists, categories are loaded from it entirely (the file overrides defaults)
- If the file doesn't exist, `Config()` is constructed with defaults

To reset to defaults: delete `config/organizer_config.json` and run again.
