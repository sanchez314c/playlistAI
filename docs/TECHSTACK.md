# Tech Stack

## Language

**Python 3.8+**

Uses f-strings, dataclasses, Path, type hints, generators, and context managers throughout. No external framework. No async.

## Core libraries

### google-api-python-client >= 2.100.0

The official Google API client library for Python. Used to build the YouTube Data API v3 service object. All API calls go through `googleapiclient.discovery.build('youtube', 'v3', credentials=creds)`.

Relevant classes used:
- `youtube.playlists().list()` - fetch playlists
- `youtube.playlists().insert()` - create playlists
- `youtube.playlists().delete()` - delete playlists
- `youtube.playlistItems().list()` - get videos in a playlist
- `youtube.playlistItems().insert()` - add video to playlist
- `youtube.playlistItems().delete()` - remove video from playlist
- `googleapiclient.errors.HttpError` - error handling

### google-auth-oauthlib >= 1.0.0

Handles the OAuth 2.0 flow. `InstalledAppFlow.from_client_secrets_file()` runs a local server on a random port to receive the authorization code. The flow opens a browser automatically.

### google-auth-httplib2 >= 0.1.0

HTTP transport adapter used by the Google auth libraries. Not called directly.

## Standard library modules used

| Module | Use |
|--------|-----|
| `pathlib.Path` | All file paths. Project root resolution via `Path(__file__).resolve()` |
| `json` | Config, backup, and progress file serialization |
| `pickle` | Token storage (`token.pickle`) |
| `dataclasses` | `Video`, `Playlist`, `CategoryConfig`, `Config`, `VideoOperation`, `OrganizationProgress` |
| `re` | Pre-compiled regex for keyword matching |
| `logging` | File and console handlers with `OperationLogger` context manager |
| `argparse` | CLI argument parsing in `src/main.py` |
| `time` | `time.sleep()` for rate limiting and exponential backoff |
| `datetime` | Timestamps in log files, backup filenames, run IDs |
| `enum` | `OperationStatus` enum |
| `typing` | Type hints throughout |

## External services

**YouTube Data API v3**

All interactions with YouTube go through the REST API. Base URL: `https://www.googleapis.com/youtube/v3/`. Authentication is OAuth 2.0 with user account credentials.

Quota limit: 10,000 units per day per project.

**Google Cloud Console** (setup only)

Used once to create a Google Cloud project, enable the YouTube Data API, and download OAuth credentials. Not used at runtime.

**Google OAuth 2.0** (runtime)

Used for token issuance and refresh. Tokens are stored locally in `config/token.pickle`. The refresh token handles renewal silently after initial authentication.

## No database

State is stored in JSON files:
- `config/organizer_config.json` - user configuration
- `data/backups/COMPLETE_BACKUP_*.json` - pre-run snapshots
- `data/progress/progress_*.json` - resumable run state

## No web server

This is a local CLI tool. No HTTP server, no web UI, no network listener.

## Testing

**pytest >= 7.0.0** (development dependency, not in requirements.txt)

Tests use pytest class-based format with `setup_method()` for fixtures. Both test files also have standalone `run_tests()` functions so they work without pytest installed.

## Python version compatibility

Minimum: Python 3.8 (f-strings, `from __future__` not needed, dataclasses in stdlib, Path.mkdir with parents/exist_ok).

Tested on Python 3.8, 3.9, 3.10, 3.11.
