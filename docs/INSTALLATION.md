# Installation

## Requirements

- Python 3.8 or higher
- A Google account with YouTube playlists
- A Google Cloud project with the YouTube Data API v3 enabled

## Step 1: Clone the repo

```bash
git clone https://github.com/sanchez314c/playlistAI.git
cd playlistAI
```

## Step 2: Install dependencies

```bash
cd ytai-playlist-editor/yt-playlist
pip install -r requirements.txt
```

This installs:
- `google-api-python-client>=2.100.0`
- `google-auth-httplib2>=0.1.0`
- `google-auth-oauthlib>=1.0.0`

For development, also install pytest:

```bash
pip install pytest
```

## Step 3: Set up Google Cloud credentials

This is the most involved step. You need a Google Cloud project with the YouTube Data API enabled and an OAuth 2.0 client credentials file.

### 3a. Create a Google Cloud project (skip if you have one)

1. Go to https://console.cloud.google.com/
2. Click "Select a project" at the top, then "New Project"
3. Give it a name like `playlistai` and click "Create"
4. Wait for it to create, then make sure it's selected

### 3b. Enable YouTube Data API v3

1. In your project, go to "APIs & Services" > "Library"
2. Search for "YouTube Data API v3"
3. Click it and click "Enable"

### 3c. Create OAuth 2.0 credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. If prompted, configure the OAuth consent screen first:
   - User type: External
   - App name: anything (e.g., `PlaylistAI`)
   - Support email: your email
   - Developer contact: your email
   - Click Save and Continue through the remaining screens
4. Back in Create Credentials > OAuth client ID:
   - Application type: **Desktop app**
   - Name: anything
   - Click Create
5. Click "Download JSON" on the created credential
6. Save the downloaded file as `client_secret.json`

### 3d. Place the credentials file

Copy `client_secret.json` into:

```
ytai-playlist-editor/yt-playlist/config/client_secret.json
```

The `config/` directory is created automatically on first run if it doesn't exist.

## Step 4: First run and authentication

```bash
cd ytai-playlist-editor/yt-playlist
python src/main.py
```

On first run, a browser window opens for Google OAuth. Sign in with your YouTube account and grant the requested permissions. The token is saved to `config/token.pickle` and reused on subsequent runs.

## Verifying the setup

```bash
python src/main.py --status
```

Expected output:
```
STATUS
========================================
Auth: Valid
Quota: 0/10000 (0.0%)
Playlists: 42
Categories: 14
```

If you see "Auth: Invalid" or an error about missing credentials, re-check that `config/client_secret.json` is in the right place and that the file is the downloaded JSON from Google Cloud (not renamed from another format).

## Virtual environment (optional but recommended)

```bash
cd ytai-playlist-editor/yt-playlist
python -m venv venv
source venv/bin/activate    # Linux/Mac
# or
venv\Scripts\activate       # Windows

pip install -r requirements.txt
```

The `run-source-linux.sh` and `run-source-mac.sh` scripts at the repo root handle venv creation automatically.

## Uninstalling

Delete the repo directory. There are no system-level installations. If you want to revoke Google access, go to https://myaccount.google.com/permissions and remove the app.
