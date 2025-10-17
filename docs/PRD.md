# Product Requirements Document — PlaylistAI

## Problem

YouTube Watch Later fills up fast. With hundreds of saved videos across dozens of topics, finding specific content becomes impractical. Manual sorting is tedious and inconsistent.

## Goal

Automatically sort YouTube Watch Later (and any other source playlist) into topic-based category playlists, with enough reliability and safety controls to run unattended on a daily schedule.

## Users

Personal use by the developer (J. Michaels). Open-sourced for anyone with a similar problem.

## Project Anatomy

| Attribute | Value |
|-----------|-------|
| Language | Python 3.11 |
| Type | CLI tool (no UI) |
| API | YouTube Data API v3 |
| Auth | OAuth 2.0 (Desktop App flow) |
| Dependencies | google-api-python-client, google-auth-httplib2, google-auth-oauthlib |
| Tests | pytest (2 test files: categorizer, config) |
| License | MIT |
| Active codebase | `ytai-playlist-editor/yt-playlist/src/` (v2.0.0) |
| Legacy codebase | `src/` at repo root (v1.0.0, standalone scripts) |

## Architecture

```
CLI (main.py) -- argparse entry point
    |
    YouTubePlaylistOrganizer (orchestrator)
        |
        +-- api/auth.py         -- OAuth 2.0, token.pickle read/write
        +-- api/client.py       -- YouTubeClient, Video/Playlist dataclasses, quota tracking
        +-- core/config.py      -- Config dataclass, CategoryConfig, path resolution
        +-- core/logger.py      -- Logging, OperationLogger context manager, QuotaTracker
        +-- organizer/categorizer.py  -- Keyword/channel matching, confidence scoring
        +-- organizer/progress.py     -- Run state persistence, resume support
        +-- consolidate.py      -- PlaylistConsolidator for merging existing playlists
```

## Requirements

### Must have

- Connect to YouTube Data API v3 with OAuth 2.0 user authentication
- Read videos from Watch Later (with fallback for accounts where WL is API-restricted)
- Categorize videos using keyword matching against title and description
- Create category playlists that don't exist yet
- Add videos to category playlists
- Remove videos from the source playlist after sorting
- Skip videos already in the target playlist (duplicate detection)
- Create a full backup before any changes
- Resume an interrupted run without re-processing already-completed videos
- Dry-run mode that previews all changes without making any
- Rollback from backup to restore previous state
- Track API quota usage (10,000 units/day limit)
- Rate limit API calls to avoid throttling

### Should have

- CLI flags for all modes (organize, dry-run, resume, backup, rollback, status, list-runs)
- Configurable categories with keywords, exclusions, channel rules, and priority
- Persistent config file (JSON)
- Per-run log files with timestamps
- Run history queryable from CLI
- Interactive setup wizard for first-time configuration

### Nice to have

- Daily cron automation
- Batch consolidation of existing playlists into new categories
- Detailed confidence scoring for debugging categorization decisions

### Out of scope

- Web UI
- Multi-user or multi-account support
- Categorization based on video content (transcript, thumbnails)
- Subscription management
- Comment or like management

## Design decisions

### Why keyword matching instead of ML/LLM categorization

The YouTube Data API does not expose transcripts or full video content. Title and description are the only text available without a separate API call per video. Keyword matching on title+description is fast, free, requires no external services, and is debuggable.

An LLM-based approach would require an API call per video (slow, expensive, 10x cost) and would not meaningfully outperform keyword matching given the limited input. Users who want LLM categorization can add it as a post-processing step.

### Why file-based state instead of a database

The use case is a personal tool running on a single machine. SQLite would work but adds dependencies and schema migration concerns. JSON files are readable, portable, and sufficient for the scale (hundreds to thousands of videos per run, not millions).

### Why priority + exclusions instead of a single classifier

Categories overlap. A video about "quantum computing" scores for both "Science & Physics" and "AI & Technology". The priority+exclusion system lets users explicitly control precedence. It's predictable and easy to debug.

### Why separate v1 and v2 codebases

The v1 scripts in `src/` (root) were written incrementally to solve immediate problems with the developer's actual YouTube library. They work but are not structured for reuse. The v2 engine in `ytai-playlist-editor/yt-playlist/` was a deliberate refactor to add resume support, proper error handling, test coverage, and a clean CLI.

The v1 scripts are kept because they contain logic (like `consolidate_playlists.py` and `intelligent_video_analyzer.py`) that is still useful for one-off operations.

## Data flow

```
main.py --organize
    |
    YouTubePlaylistOrganizer.initialize()
        - check_auth_status()
        - YouTubeClient()  (lazy auth via property, no API call yet)
        - VideoCategorizer()  (compiles regex patterns from CategoryConfig)
    |
    organize(dry_run=False)
        - create_backup()  -> data/backups/COMPLETE_BACKUP_*.json
        - start_new_run()  -> data/progress/progress_RUNID.json
        - collect_source_videos()
            - get_watch_later_videos() or get_playlist_videos()
            - yields Video objects via generator
        - categorize_batch(all_videos)
            - for each video: score against all categories by priority
            - title matches score 3.0, description 1.0, multi-word 2x bonus
            - channel match adds flat 10.0
            - score * (priority / 100) = final score
            - confidence = min(100, score * 10), threshold >= 15.0
            - returns dict of category -> [(video, match)]
        - for each categorized video:
            - get_or_create_category_playlist()
            - check duplicate via get_videos_in_playlist() cache
            - add_video_to_playlist() (50 quota units per insert)
            - update_operation(status=COMPLETED|FAILED|SKIPPED)
            - auto-save every 10 operations
        - complete_run()
        - _print_summary()
```

## Default categories (15)

AI & Technology (90), Science & Physics (85), Space & Astronomy (85), UFO & Aliens (80), Health & Medical (80), Consciousness & Spirituality (75), Cryptocurrency (75), Business & Finance (70), News & Politics (70), Mysteries & Phenomena (65), Automotive & Vehicles (60), History & Culture (60), Education & Learning (55), Content Creation (55), Entertainment & Media (50).

Numbers in parentheses are priority values. Higher = evaluated first.

## Non-functional requirements

- Must work on Python 3.8+ (developed on 3.11)
- Must work on Linux, macOS, Windows
- Must handle libraries with 1,000+ videos without memory issues (generators used throughout)
- API delay must be configurable (default 1.0s) to allow tuning for quota vs. speed
- All file paths must resolve correctly regardless of working directory
- Credentials must never appear in logs or code

## Quota budget

| Operation | Cost | Budget for 10k limit |
|-----------|------|---------------------|
| List playlists/videos | 1 unit | 10,000 calls |
| Insert video/playlist | 50 units | 200 inserts |
| Delete video/playlist | 50 units | 200 deletes |
| Search | 100 units | 100 searches |

A typical run organizing 200 videos uses about 200 list calls + 200 inserts = 10,200 units. The tool tracks this via QuotaTracker and stops before exceeding the daily limit.

## File layout

```
playlistAI/
    src/                              # v1 standalone scripts (14 files)
    ytai-playlist-editor/
        yt-playlist/
            src/
                main.py               # CLI entry point (v2)
                api/auth.py           # OAuth 2.0
                api/client.py         # YouTube API client
                core/config.py        # Config + paths
                core/logger.py        # Logging + quota
                organizer/categorizer.py  # Keyword categorizer
                organizer/progress.py     # Resume tracker
                consolidate.py        # Playlist merger
            config/                   # OAuth creds (gitignored)
            data/backups/             # Pre-run JSON backups
            data/progress/            # Per-run state files
            logs/                     # Dated log files
            tests/                    # pytest suite
    data/                             # v1 backup data
    docs/                             # Documentation
    archive/                          # Zip backups
    run-source-linux.sh               # Linux launcher
    run-source-mac.sh                 # macOS launcher
    run-source-windows.bat            # Windows launcher
```
