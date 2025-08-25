# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.0.x   | Yes       |
| 1.0.x   | No        |

## Credential Handling

This tool handles Google OAuth 2.0 credentials. Two files are **never** committed to the repository:

- `config/client_secret.json` - Your Google Cloud OAuth app credentials
- `config/token.pickle` - Your cached access/refresh token

Both are in `.gitignore`. If you accidentally commit either file, rotate your credentials immediately in Google Cloud Console and revoke the exposed token.

The tool stores credentials in `ytai-playlist-editor/yt-playlist/config/` relative to the project root. It never transmits credentials to any third party. All API calls go directly to `googleapis.com`.

## What the Tool Can Access

The OAuth scopes requested are:

- `https://www.googleapis.com/auth/youtube.readonly` - read playlist data
- `https://www.googleapis.com/auth/youtube` - create/modify playlists

The full-access scope is needed to create playlists and add videos. The tool does not access your watch history, subscriptions, or any Google account data outside of playlists.

## Reporting a Vulnerability

If you find a security issue in this project, do not open a public issue. Instead:

1. Go to https://github.com/sanchez314c/playlistAI
2. Open a private security advisory (Security tab > Advisories > New advisory)
3. Describe the issue, affected versions, and steps to reproduce

You can expect an acknowledgment within 72 hours. If confirmed, a fix will be prioritized and a new release cut as soon as practical.

## Known Limitations

- `token.pickle` is stored unencrypted on disk. Protect your machine accordingly.
- The tool uses the YouTube Data API v3 quota (10,000 units/day). There is no protection against a bug that burns the daily quota in one run. Use `--dry-run` to preview before running live.
- Rollback from backup re-adds videos but does not delete videos that were added during the original run. Full undo requires manual cleanup.
