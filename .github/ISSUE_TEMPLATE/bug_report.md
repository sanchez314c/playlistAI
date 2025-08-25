---
name: Bug report
about: Something is broken or behaving unexpectedly
title: "[BUG] "
labels: bug
assignees: sanchez314c
---

## What happened

Describe what went wrong. Be specific about what the tool did vs. what you expected.

## Steps to reproduce

1. Command run (include all flags):
   ```
   python src/main.py --...
   ```
2. What happened next:
3. What you expected instead:

## Error output

Paste the full error or unexpected output here. Log files are in `ytai-playlist-editor/yt-playlist/logs/`.

```
paste error here
```

## Environment

- OS:
- Python version (`python --version`):
- Package versions (`pip show google-api-python-client google-auth-oauthlib`):
- PlaylistAI version (check `src/core/config.py` line `version = ...`):

## Config

If relevant, paste your `config/organizer_config.json` with any sensitive fields removed (the `categories` section is usually what matters).

## Additional context

Anything else that might be relevant — did it work before a certain change, is it intermittent, does `--dry-run` show the same issue, etc.
