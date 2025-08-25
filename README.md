# PlaylistAI

Automatically organize your YouTube playlists using keyword-based and channel-based categorization, with daily automation, progress tracking, and full rollback support.

## What it does

PlaylistAI connects to the YouTube Data API v3 and sorts your Watch Later videos (or any playlist you choose) into up to 25 topic-based categories. It creates the destination playlists, moves videos into them, and can run daily via cron so new additions stay sorted automatically.

The v2.0 engine lives in `ytai-playlist-editor/yt-playlist/src/` and adds resume capability, dry-run mode, duplicate detection, and per-run logging. The original scripts in `src/` still work for one-shot runs.

## Quick start

```bash
cd ytai-playlist-editor/yt-playlist
pip install -r requirements.txt
python src/main.py
```

On first run, the tool checks for `config/client_secret.json`. If it's missing, it prints the exact steps to download OAuth credentials from Google Cloud Console.

See [docs/QUICK_START.md](docs/QUICK_START.md) for the full walkthrough.

## Default categories (15)

AI & Technology, Science & Physics, Space & Astronomy, Health & Medical, Consciousness & Spirituality, Business & Finance, Cryptocurrency, UFO & Aliens, Mysteries & Phenomena, History & Culture, News & Politics, Education & Learning, Entertainment & Media, Automotive & Vehicles, Content Creation.

You can add, remove, or rename categories in `config/organizer_config.json`, or do it interactively via `python src/main.py`.

## CLI options

```bash
python src/main.py                    # Interactive setup
python src/main.py --organize         # Run with saved config
python src/main.py --dry-run          # Preview without changes
python src/main.py --resume           # Resume interrupted run
python src/main.py --backup           # Backup only
python src/main.py --rollback FILE    # Restore from backup
python src/main.py --status           # Show quota and auth status
python src/main.py --list-runs        # Show recent run history
```

## Project layout

```
playlistAI/
├── src/                          # v1 standalone scripts
├── ytai-playlist-editor/
│   └── yt-playlist/
│       ├── src/
│       │   ├── main.py           # CLI entry point (v2)
│       │   ├── api/
│       │   │   ├── auth.py       # OAuth 2.0 handling
│       │   │   └── client.py     # YouTube API client
│       │   ├── core/
│       │   │   ├── config.py     # Config + path management
│       │   │   └── logger.py     # Logging + quota tracking
│       │   └── organizer/
│       │       ├── categorizer.py  # Keyword/channel categorizer
│       │       └── progress.py    # Resumable run tracker
│       ├── config/               # OAuth credentials go here
│       ├── data/
│       │   └── backups/          # Pre-run backup JSON files
│       └── tests/                # pytest test suite
├── data/                         # v1 backup data
├── docs/                         # Full documentation
└── archive/                      # Archived zips and old runs
```

## Dependencies

- Python 3.8+
- `google-api-python-client >= 2.100.0`
- `google-auth-httplib2 >= 0.1.0`
- `google-auth-oauthlib >= 1.0.0`

## License

MIT License. Copyright (c) 2026 Jason Paul Michaels.
