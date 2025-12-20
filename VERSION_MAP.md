# Version Map

## Active Version

| Version | Location | Status | Notes |
|---------|----------|--------|-------|
| **2.0.0** | `ytai-playlist-editor/yt-playlist/` | Active | Structured v2 engine with CLI, tests, resume support |
| 1.0.0 | `src/` (root) | Stable/no new dev | Original standalone scripts |

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 2.0.0 | 2026-01-04 | Refactored engine: main.py CLI, api/auth.py, api/client.py, core/config.py, core/logger.py, organizer/categorizer.py, organizer/progress.py, pytest suite |
| 1.0.0 | 2026-02-07 | Initial production release: standalone scripts, 15-category scoring, batch automation |

## Entry Points

| Script | Version | Use |
|--------|---------|-----|
| `ytai-playlist-editor/yt-playlist/src/main.py` | 2.0.0 | Primary CLI |
| `run-source-linux.sh` | - | Launch wrapper for Linux |
| `run-source-mac.sh` | - | Launch wrapper for macOS |
| `run-source-windows.bat` | - | Launch wrapper for Windows |
| `src/youtube_organizer_tool.py` | 1.0.0 | Legacy interactive setup |
| `src/intelligent_video_analyzer.py` | 1.0.0 | Legacy video scorer |

## Compliance Audit

| Item | Status |
|------|--------|
| Backup created | archive/20260314_174418.tar.gz |
| .gitignore created | ✓ (Python + OS junk + secrets) |
| .python-version | ✓ 3.11 |
| .editorconfig | ✓ |
| AGENTS.md synced to CLAUDE.md | ✓ |
| Run scripts (all 3 platforms) | ✓ |
| LICENSE (MIT, Jason Paul Michaels) | ✓ |
| OS junk removed | ✓ (._* files, etc.) |
| Empty non-protected dirs removed | ✓ |
| Protected dirs with .gitkeep | ✓ archive/, docs/, resources/icons/, tests/ |

---

*Last Updated: 2026-03-14 (repo-prep fix mode)*
