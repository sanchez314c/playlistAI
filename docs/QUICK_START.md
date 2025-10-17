# Quick Start

Get PlaylistAI running in about 10 minutes.

## Prerequisites

- Python 3.8+
- A Google account with YouTube playlists

## 1. Clone and install

```bash
git clone https://github.com/sanchez314c/playlistAI.git
cd playlistAI/ytai-playlist-editor/yt-playlist
pip install -r requirements.txt
```

## 2. Get Google credentials

You need a `client_secret.json` file from Google Cloud Console. This is a one-time setup.

1. Go to https://console.cloud.google.com/
2. Create a new project (or use an existing one)
3. Search for "YouTube Data API v3" in the API Library and enable it
4. Go to APIs & Services > Credentials > Create Credentials > OAuth client ID
5. If prompted, set up the consent screen first (External, fill in required fields)
6. For application type, choose **Desktop app**
7. Click Create, then download the JSON file
8. Save it as `config/client_secret.json` in the `ytai-playlist-editor/yt-playlist/` directory

## 3. Run the tool

```bash
python src/main.py
```

A browser window opens for Google sign-in. Grant the permissions and close the tab.

You'll see the interactive setup:
- It shows the current 14 default categories
- You can customize, add, or remove categories
- You can enable daily automation
- You can run immediately

## 4. Preview before committing

Always check dry-run output first:

```bash
python src/main.py --dry-run
```

This shows exactly what would be moved where, without touching anything.

If the output looks right:

```bash
python src/main.py --organize
```

## 5. Check the result

```bash
python src/main.py --status
```

Shows auth status, quota used, and playlist count.

```bash
python src/main.py --list-runs
```

Shows recent run history with counts.

## Default categories

On first run, videos are sorted into these 14 categories:

- AI & Technology
- Science & Physics
- Space & Astronomy
- Health & Medical
- Consciousness & Spirituality
- Business & Finance
- Cryptocurrency
- UFO & Aliens
- Mysteries & Phenomena
- History & Culture
- News & Politics
- Education & Learning
- Entertainment & Media
- Automotive & Vehicles
- Content Creation

## Customizing categories

Edit `config/organizer_config.json` directly, or run `python src/main.py` for the interactive editor.

Each category has `keywords`, `exclude_keywords`, `channels`, and `priority`. See [API.md](API.md) for the full schema.

## If something goes wrong

A full backup is created automatically before every live run. It's saved to `data/backups/`. To restore:

```bash
python src/main.py --rollback data/backups/COMPLETE_BACKUP_20260114_143022.json
```

## Next steps

- [INSTALLATION.md](INSTALLATION.md) - full credential setup details
- [API.md](API.md) - all CLI flags and config options
- [DEPLOYMENT.md](DEPLOYMENT.md) - setting up daily automation
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - common errors and fixes
