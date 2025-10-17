# Architecture

## Overview

PlaylistAI is a Python CLI tool with a layered architecture. The v2 engine lives in `ytai-playlist-editor/yt-playlist/`. The v1 scripts in `src/` at the repo root are standalone and not part of the v2 design.

## Layer diagram

```
CLI (main.py)
    |
    +-- YouTubePlaylistOrganizer (orchestrator)
            |
            +-- api/auth.py         - OAuth 2.0, token management
            +-- api/client.py       - YouTube API calls, rate limiting, quota tracking
            +-- core/config.py      - Config dataclass, CategoryConfig, path resolution
            +-- core/logger.py      - Logging, OperationLogger context manager, QuotaTracker
            +-- organizer/categorizer.py  - Keyword/channel matching, confidence scoring
            +-- organizer/progress.py    - Run state persistence, resume support
```

## Module responsibilities

### `src/main.py`

Entry point. Parses CLI arguments with `argparse`. Instantiates `YouTubePlaylistOrganizer` and routes to the appropriate method based on flags. Handles `KeyboardInterrupt` gracefully so in-progress state is saved.

### `api/auth.py`

Handles the full OAuth 2.0 flow using `google-auth-oauthlib`. Writes and reads `token.pickle` from `config/` (not the working directory). Exposes `check_auth_status()` for non-destructive status checks. The scopes requested are `youtube.readonly` and `youtube` (full access for writes).

### `api/client.py`

`YouTubeClient` wraps all YouTube Data API v3 calls. Key design decisions:

- All API calls go through `_api_call()` which handles `HttpError` with status-specific logic: 403 raises immediately (quota or forbidden), 404 returns None, 500/503 retries with exponential backoff.
- `get_playlist_videos()` is a generator to avoid loading all videos into memory at once.
- `_playlists_cache` and `_videos_in_playlists` are in-memory caches per session to reduce API calls.
- `create_backup()` writes a full JSON snapshot of all playlists and their videos to `data/backups/`.

### `core/config.py`

`get_project_paths()` resolves all paths relative to the project root using `Path(__file__).resolve()`. This is how the tool finds `config/`, `data/`, `logs/` regardless of what directory you run from.

`Config` is a dataclass that serializes to/from JSON at `config/organizer_config.json`. Default categories are defined in `_get_default_categories()`. If no config file exists, defaults are used.

`CategoryConfig` has `keywords`, `exclude_keywords`, `channels`, and `priority`. Higher priority means evaluated first.

### `core/logger.py`

`setup_logger()` creates a named logger with both file and console handlers. File logs go to `logs/name_YYYYMMDD.log` with DEBUG level. Console logs use the level passed in (default INFO).

`OperationLogger` is a context manager that logs start time, records elapsed time, and appends detail key-value pairs on exit.

`QuotaTracker` tracks API unit costs in memory. It resets at midnight. Costs: list=1, insert=50, update=50, delete=50, search=100.

### `organizer/categorizer.py`

`VideoCategorizer` pre-compiles regex patterns at init time for performance. Scoring:

1. Title match: base score 3.0 per keyword. Multi-word keywords get a 2x bonus.
2. Description match: base score 1.0 per keyword. Multi-word keywords get a 2x bonus.
3. Channel match: flat +10.0 bonus.
4. Score is then multiplied by `priority / 100.0`.
5. Final confidence = `min(100.0, score * 10)`. Minimum threshold is 15.0.

Exclusion rules are checked on the title only. If an excluded keyword is found in the title, that category gets score -1 and is skipped entirely.

`SpecialCategoryMatcher` provides hardcoded substring checks for UFO, crypto, and consciousness content as an override layer.

### `organizer/progress.py`

`ProgressTracker` persists run state to `data/progress/progress_RUNID.json`. Each `VideoOperation` has a status: pending, in_progress, completed, failed, or skipped.

Auto-save triggers every 10 operations. If the process is killed, the next run with `--resume` finds the latest `in_progress` run and continues from pending operations.

## Data flow for a normal run

```
main.py --organize
    |
    YouTubePlaylistOrganizer.initialize()
        - check_auth_status()
        - YouTubeClient()  (lazy auth, no API call yet)
        - VideoCategorizer()  (compiles regex patterns)
    |
    organize(dry_run=False)
        - create_backup()  -> data/backups/COMPLETE_BACKUP_*.json
        - start_new_run()  -> data/progress/progress_RUNID.json
        - collect_source_videos()
            - get_watch_later_videos() or get_playlist_videos()
        - categorize_batch(all_videos)
            - for each video: score against all categories
            - return dict of category -> [(video, match)]
        - for each operation:
            - get_or_create_category_playlist()
            - check duplicate (get_videos_in_playlist)
            - add_video_to_playlist()
            - update_operation(status=COMPLETED or FAILED)
            - auto-save every 10 ops
        - complete_run()
        - _print_summary()
```

## Directory layout

```
ytai-playlist-editor/yt-playlist/
    src/
        main.py
        api/
            __init__.py
            auth.py
            client.py
        core/
            __init__.py
            config.py
            logger.py
        organizer/
            __init__.py
            categorizer.py
            progress.py
        consolidate.py          - PlaylistConsolidator for merging existing playlists
        auto_batch_runner.py    - v1 batch loop (legacy)
        auto_reorganize.py      - v1 auto runner (legacy)
        ...other v1 scripts
    config/
        client_secret.json      - gitignored, user-provided
        token.pickle            - gitignored, auto-generated
        organizer_config.json   - auto-generated on first save
    data/
        backups/                - pre-run backup JSON files
        progress/               - per-run progress JSON files
    logs/                       - auto-created, dated log files
    tests/
        test_categorizer.py
        test_config.py
```
