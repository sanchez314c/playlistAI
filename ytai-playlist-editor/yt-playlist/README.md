# YouTube Playlist Organizer v2.0

**Automatically organize your YouTube playlists with intelligent categorization, progress tracking, and full automation support.**

## What's New in v2.0

- **Works from any directory** - No more path issues
- **True Watch Later support** - Accesses YouTube's special WL playlist
- **Duplicate detection** - Never adds the same video twice
- **Resume interrupted runs** - Pick up where you left off
- **Dry-run mode** - Preview changes before executing
- **Rollback capability** - Restore from backups
- **Channel-based rules** - Categorize by channel, not just keywords
- **Full logging** - Audit trail for all operations
- **CLI automation** - Run from scripts without interaction
- **API quota tracking** - Monitor your daily usage

## Quick Start

### 1. Install Dependencies
```bash
cd yt-playlist
pip install -r requirements.txt
```

### 2. Setup YouTube API Credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project or select existing
3. Enable **YouTube Data API v3**
4. Create **OAuth 2.0 Client ID** (Desktop App)
5. Download and save as `config/client_secret.json`

### 3. Run the Organizer
```bash
# Interactive mode (first time setup)
python src/main.py

# Or use the run script
./scripts/run.sh
```

## Usage

### Interactive Mode
```bash
python src/main.py
```
Walks you through setup, category customization, and runs organization.

### Command Line Options
```bash
# Run organization with saved config
python src/main.py --organize

# Preview changes without executing
python src/main.py --dry-run

# Resume an interrupted run
python src/main.py --resume

# Create backup only
python src/main.py --backup

# Rollback from backup
python src/main.py --rollback data/backups/COMPLETE_BACKUP_20250104_120000.json

# Show status and quota usage
python src/main.py --status

# List recent organization runs
python src/main.py --list-runs
```

### Daily Automation

**macOS/Linux (cron):**
```bash
crontab -e
# Add this line to run daily at 8 AM:
0 8 * * * cd /path/to/yt-playlist && python src/main.py --organize >> logs/cron.log 2>&1
```

**macOS (launchd):**
```bash
# Create ~/Library/LaunchAgents/com.ytplaylist.organizer.plist
# Then load it:
launchctl load ~/Library/LaunchAgents/com.ytplaylist.organizer.plist
```

**Windows (Task Scheduler):**
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Daily at preferred time
4. Action: Start Program
5. Program: `python`
6. Arguments: `src/main.py --organize`
7. Start in: `C:\path\to\yt-playlist`

## Default Categories (15)

| Category | Keywords |
|----------|----------|
| **AI & Technology** | ai, machine learning, programming, coding, software |
| **Science & Physics** | physics, quantum, chemistry, biology, research |
| **Space & Astronomy** | space, nasa, spacex, mars, galaxy, telescope |
| **Health & Medical** | health, medical, wellness, nutrition, fitness |
| **Consciousness & Spirituality** | consciousness, meditation, spiritual, awakening |
| **Business & Finance** | business, finance, investment, entrepreneur |
| **Cryptocurrency** | bitcoin, crypto, ethereum, blockchain, defi |
| **UFO & Aliens** | ufo, uap, alien, disclosure, extraterrestrial |
| **Mysteries & Phenomena** | mystery, unexplained, paranormal, conspiracy |
| **History & Culture** | history, ancient, civilization, archaeology |
| **News & Politics** | news, politics, election, government |
| **Education & Learning** | tutorial, how to, guide, course, lesson |
| **Entertainment & Media** | movie, music, gaming, comedy, podcast |
| **Automotive & Vehicles** | car, truck, motorcycle, tesla, ev |
| **Content Creation** | youtube, vlog, editing, streaming |

## Project Structure

```
yt-playlist/
├── src/
│   ├── main.py              # Main CLI entry point
│   ├── core/
│   │   ├── config.py        # Configuration management
│   │   └── logger.py        # Logging and quota tracking
│   ├── api/
│   │   ├── auth.py          # OAuth authentication
│   │   └── client.py        # YouTube API client
│   └── organizer/
│       ├── categorizer.py   # Video categorization logic
│       └── progress.py      # Progress tracking
├── config/
│   ├── client_secret.json   # OAuth credentials (you provide)
│   ├── token.pickle         # Cached auth token (auto-generated)
│   └── organizer_config.json # Your preferences (auto-generated)
├── data/
│   ├── backups/             # Complete playlist backups
│   └── progress/            # Run progress files (for resume)
├── logs/                    # Operation logs
├── tests/                   # Test suite
└── archive/                 # Legacy code (preserved)
```

## Configuration

Edit `config/organizer_config.json` to customize:

```json
{
  "categories": {
    "AI & Technology": {
      "keywords": ["ai", "machine learning", "programming"],
      "exclude_keywords": ["alien"],
      "channels": ["3Blue1Brown", "Computerphile"],
      "priority": 90
    }
  },
  "source_playlists": [],
  "preserve_playlists": ["My Favorites", "Important Videos"],
  "dry_run": false,
  "skip_duplicates": true,
  "api_delay_seconds": 1.0
}
```

### Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `source_playlists` | `[]` | Playlists to organize (empty = Watch Later) |
| `preserve_playlists` | `[]` | Playlists to never modify |
| `dry_run` | `false` | Preview mode - no changes made |
| `auto_create_playlists` | `true` | Create category playlists if missing |
| `remove_from_source` | `true` | Remove videos from source after moving |
| `skip_duplicates` | `true` | Don't add videos already in target |
| `api_delay_seconds` | `1.0` | Delay between API calls (rate limiting) |
| `batch_size` | `50` | Videos to process per API call |

## Safety Features

- **Complete backups** before any changes
- **Progress persistence** - resume interrupted runs
- **Duplicate detection** - no duplicate videos
- **Dry-run mode** - preview before executing
- **Rollback capability** - restore from any backup
- **Rate limiting** - prevents API quota exhaustion
- **Quota tracking** - monitor daily usage
- **Comprehensive logging** - full audit trail

## Troubleshooting

### "No module named 'google'"
```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### "client_secret.json not found"
1. Go to Google Cloud Console
2. APIs & Services > Credentials
3. Create OAuth 2.0 Client ID (Desktop App)
4. Download JSON
5. Save as `config/client_secret.json`

### "Watch Later playlist not accessible"
YouTube's WL playlist has access restrictions. The tool automatically falls back to user-created "Watch Later" playlists.

### Rate limiting / Quota errors
- Default quota: 10,000 units/day
- Read operations: 1 unit
- Write operations: 50 units
- Check quota: `python src/main.py --status`
- If exceeded, wait 24 hours (resets at midnight Pacific)

### Interrupted run
```bash
# Resume the most recent incomplete run
python src/main.py --resume

# Or resume a specific run
python src/main.py --resume-id 20250104_120000
```

### Need to undo changes
```bash
# List available backups
ls -la data/backups/

# Rollback to a specific backup
python src/main.py --rollback data/backups/COMPLETE_BACKUP_20250104_100000.json
```

## API Quota Reference

YouTube Data API v3 quota costs:

| Operation | Cost |
|-----------|------|
| List playlists | 1 |
| List playlist items | 1 |
| Insert playlist | 50 |
| Insert playlist item | 50 |
| Delete playlist item | 50 |
| Search | 100 |

**Daily limit: 10,000 units** (default)

Organizing 500 videos ≈ 500 reads + 500 inserts = 500 + 25,000 = **25,500 units**

For large collections, consider:
- Running over multiple days
- Requesting quota increase from Google

## Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Or run individual test files
python tests/test_categorizer.py
python tests/test_config.py
```

## Legacy Scripts

The original scripts are preserved in `archive/old_scripts/` for reference. The new v2.0 system in `src/` supersedes all of them.

## License

MIT License - See LICENSE file

---

**Made for YouTube power users who have way too many videos to organize manually!**
