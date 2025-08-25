# Changelog

All notable changes to PlaylistAI are documented here.

Format: [version] date - description

---

## [2026-03-27] Pipeline Audit + Quality Pass

### Fixed
- `_api_call()` in client.py could raise `None` instead of a real exception when quota blocked all retries
- Progress tracker double-counted stats when `update_operation()` called twice for same video
- Non-atomic file writes in progress.py and client.py backup (now uses write-then-rename)
- ZeroDivisionError in intelligent_video_analyzer.py and auto_reorganize.py when no videos processed
- 3 legacy scripts executed API calls at import time (check_playlists_fixed, count_all_videos_properly, find_real_watch_later) -- refactored with `if __name__` guards
- Pickle deserialization in auth files now catches specific exceptions instead of bare `except`
- Bare `Exception` raise in consolidate.py replaced with `RuntimeError`

### Changed
- Run scripts (linux/mac/windows) now point to v2 engine (`ytai-playlist-editor/yt-playlist/src/main.py`) instead of v1 legacy
- Hardcoded playlist IDs in 3 legacy scripts now overrideable via `WATCH_LATER_PLAYLIST_ID` env var
- `batch_reorganize.py` accepts optional `analysis_file` argument instead of hardcoded filename
- 1,025 lint issues auto-fixed (ruff check + format)

### Removed
- `SpecialCategoryMatcher` class (3 unused static methods, never called)
- `YouTubeClient.move_video()` method (defined but never called)

### Added
- `pyproject.toml` with full project metadata, ruff config, pytest config
- 14 new tests: progress tracker double-count, atomic save, API call error handling, analyzer edge cases
- PRD updated with full architecture X-ray, data flow diagram, quota budget

---

## [2026-03-14] Documentation Release

### Added
- CODE_OF_CONDUCT.md
- SECURITY.md with credential handling guidelines and scope documentation
- CLAUDE.md and AGENTS.md with codebase orientation for AI assistants
- `.github/ISSUE_TEMPLATE/bug_report.md`
- `.github/ISSUE_TEMPLATE/feature_request.md`
- `.github/PULL_REQUEST_TEMPLATE.md`
- Full `docs/` suite: README, ARCHITECTURE, INSTALLATION, DEVELOPMENT, API, BUILD_COMPILE, DEPLOYMENT, FAQ, TROUBLESHOOTING, TECHSTACK, WORKFLOW, QUICK_START, LEARNINGS, PRD, TODO

### Changed
- VERSION_MAP.md updated to reflect both v1.0.0 and v2.0.0 with accurate entry points

---

## [2.0.0] 2026-01-04

### Added
- `ytai-playlist-editor/yt-playlist/` refactored engine
- `src/main.py` - Full CLI with argparse (--organize, --dry-run, --resume, --backup, --rollback, --status, --list-runs)
- `src/api/client.py` - YouTubeClient class with retry logic, exponential backoff, and quota tracking
- `src/api/auth.py` - Proper OAuth 2.0 flow with path management relative to project root
- `src/core/config.py` - Config dataclass with JSON save/load, CategoryConfig with priority weighting
- `src/core/logger.py` - File + console logging, OperationLogger context manager, QuotaTracker
- `src/organizer/categorizer.py` - VideoCategorizer with compiled regex patterns, title weighting (3x), multi-word bonuses, exclusion rules
- `src/organizer/progress.py` - ProgressTracker with full run state persistence for interrupted-run resume
- `tests/test_categorizer.py` - pytest suite for categorization logic
- `tests/test_config.py` - pytest suite for config save/load
- Duplicate detection before adding videos to target playlists
- API quota tracking (10,000 units/day, tracks list/insert/delete costs)

### Changed
- OAuth credentials and token now stored in `config/` directory (not working directory)
- Backups now stored in `data/backups/` with timestamps

---

## [1.0.0] 2026-02-07

### Added
- Initial production release
- `src/youtube_auth.py` - Basic OAuth flow writing token.pickle to working directory
- `src/youtube_playlist_manager.py` - get_all_playlists, get_playlist_items, analyze_playlists
- `src/youtube_organizer_tool.py` - YouTubeOrganizer class with setup wizard, categorize_video, daily automation script generation
- `src/intelligent_video_analyzer.py` - IntelligentVideoAnalyzer with 15-category scoring and special-case overrides (UFO, crypto, consciousness)
- `src/intelligent_organizer.py` - Playlist-creation-date-based source selection
- `src/batch_reorganize.py` - BatchReorganizer that reads `intelligent_analysis_*.json` and moves in chunks of 10
- `src/auto_batch_runner.py` - Loops batch_reorganize.py up to 20 times until Watch Later 2 is empty
- `src/consolidate_playlists.py` - Merges sub-playlists into 10 main categories
- `src/auto_reorganize.py` - Reads `reorganization_plan.json` and executes without interaction
- `src/execute_intelligent_reorganization.py` - Full reorganization + old playlist cleanup
- 15 default categories with keyword lists and exclusion rules
- Complete backup before any changes (COMPLETE_BACKUP_*.json)
- Cron/Task Scheduler instructions generated automatically
- `run-source-linux.sh`, `run-source-mac.sh`, `run-source-windows.bat` launch scripts
