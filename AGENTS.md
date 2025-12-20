# CLAUDE.md — PlaylistAI

Context for AI assistants working in this repository.

## What this project is

PlaylistAI connects to the YouTube Data API v3 and moves videos from a source playlist (usually Watch Later) into topic-based category playlists. It runs as a Python CLI from `ytai-playlist-editor/yt-playlist/src/main.py`.

The v1 scripts in `src/` (root level) are single-purpose one-off scripts from an earlier phase. They still work but are not actively developed. The v2 engine in `ytai-playlist-editor/yt-playlist/src/` is the current codebase.

## Architecture

```
ytai-playlist-editor/yt-playlist/src/
  main.py              - CLI entry, YouTubePlaylistOrganizer class
  api/auth.py          - OAuth 2.0 flow, token.pickle read/write
  api/client.py        - YouTubeClient, Video/Playlist dataclasses, quota tracking
  core/config.py       - Config dataclass, CategoryConfig, get_project_paths()
  core/logger.py       - setup_logger(), OperationLogger context manager, QuotaTracker
  organizer/categorizer.py  - VideoCategorizer, keyword scoring with title weighting
  organizer/progress.py    - ProgressTracker, resumable runs, VideoOperation states
  consolidate.py       - PlaylistConsolidator for merging playlists into categories
```

## Key behaviors

- Credentials live in `config/client_secret.json` and `config/token.pickle` relative to `ytai-playlist-editor/yt-playlist/`. The path is resolved by `get_project_paths()` using `Path(__file__).resolve()` from `core/config.py`, so it works from any working directory.
- Quota costs: list = 1 unit, insert/update/delete = 50 units. Daily limit is 10,000. `QuotaTracker` in `core/logger.py` tracks usage in memory per session.
- Category matching works by scoring keywords in title (3x weight) and description (1x weight), applying multi-word bonuses (2x), and checking exclusion rules. Minimum confidence is 15.0. Categories with higher `priority` values are evaluated first.
- Progress is saved to `data/progress/progress_YYYYMMDD_HHMMSS.json` after every 10 operations. The `--resume` flag loads the latest incomplete run from that directory.
- Backups are written to `data/backups/COMPLETE_BACKUP_YYYYMMDD_HHMMSS.json` before any live run.

## Running

```bash
cd ytai-playlist-editor/yt-playlist
pip install -r requirements.txt
python src/main.py --dry-run     # safe preview
python src/main.py --organize    # live run
python -m pytest tests/ -v       # run tests
```

## Do not

- Modify `config/client_secret.json` or `config/token.pickle`
- Add credentials to any source file
- Change the path resolution in `get_project_paths()` without testing from a different working directory
- Delete backup files in `data/backups/`

## Tests

`tests/test_categorizer.py` covers keyword matching, exclusion rules, batch categorization, and special matchers. `tests/test_config.py` covers config serialization roundtrips and project path resolution. Both use `pytest` but also have a standalone `run_tests()` function for running without pytest installed.
