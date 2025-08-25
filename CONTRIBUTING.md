# Contributing to PlaylistAI

Thanks for your interest. Here's how to get set up and what we expect from contributions.

## Setup

```bash
git clone https://github.com/sanchez314c/playlistAI.git
cd playlistAI/ytai-playlist-editor/yt-playlist
pip install -r requirements.txt
```

You need a Google Cloud account with YouTube Data API v3 enabled and OAuth 2.0 credentials downloaded to `config/client_secret.json`. See [docs/INSTALLATION.md](../../docs/INSTALLATION.md) for the full credential walkthrough.

## Running tests

```bash
# From ytai-playlist-editor/yt-playlist/
python -m pytest tests/ -v

# Run individual suites
python tests/test_categorizer.py
python tests/test_config.py
```

## Dry-run before touching real playlists

```bash
python src/main.py --dry-run
```

This previews every move without touching YouTube. Always confirm dry-run output looks right before running without the flag.

## Code guidelines

- Follow PEP 8
- Docstrings on all public functions and classes
- Handle API errors explicitly. `HttpError` from googleapiclient has `.resp.status` - check for 403 (quota/forbidden), 404 (not found), 500/503 (retry with backoff)
- Never store credentials in code. `client_secret.json` and `token.pickle` are in `.gitignore`
- Keep `api_delay_seconds` between API calls (default 1.0s). The YouTube API quota is 10,000 units/day. Read = 1 unit, write = 50 units

## Adding or modifying categories

Categories live in two places:

1. `src/core/config.py` - `Config._get_default_categories()` defines the defaults as `CategoryConfig` objects with `keywords`, `exclude_keywords`, `channels`, and `priority` fields.
2. `config/organizer_config.json` - user's saved config overrides defaults.

To add a category, add a `CategoryConfig` entry to `_get_default_categories()` and a matching keyword list. Pick a `priority` value (0-100). Higher priority categories are evaluated first. Add exclude_keywords if your keywords could match other categories (e.g., "alien" should not match "AI & Technology").

## Commit messages

Use conventional commits:

```
feat(categorizer): add channel-based override rules
fix(auth): handle token expiry during batch run
docs(readme): update CLI examples
test(config): add serialization roundtrip test
```

## Branch naming

- `feature/short-description`
- `fix/issue-description`
- `docs/what-changed`
- `refactor/component-name`

## Pull requests

- Include what the change does and why
- Reference issues if applicable
- Make sure `pytest tests/ -v` passes
- If you change categorization logic, run the categorizer test to confirm nothing regressed: `python tests/test_categorizer.py`

## Security

Never commit `config/client_secret.json`, `config/token.pickle`, or any file containing OAuth tokens. These are already in `.gitignore` but double-check before opening a PR.

See [SECURITY.md](SECURITY.md) for reporting vulnerabilities.
