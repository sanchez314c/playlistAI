# Development

## Setup

```bash
git clone https://github.com/sanchez314c/playlistAI.git
cd playlistAI/ytai-playlist-editor/yt-playlist
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install pytest
```

You also need `config/client_secret.json` from Google Cloud Console. See [INSTALLATION.md](INSTALLATION.md).

## Running tests

```bash
# From ytai-playlist-editor/yt-playlist/
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_categorizer.py -v

# Run without pytest installed
python tests/test_categorizer.py
python tests/test_config.py
```

Test coverage includes:
- `tests/test_categorizer.py` - keyword matching, exclusion rules, batch processing, special matchers, analysis output
- `tests/test_config.py` - default config creation, category serialization roundtrips, save/load, path resolution

## Making changes safely

Always use `--dry-run` when testing changes that interact with the YouTube API:

```bash
python src/main.py --dry-run
```

Dry run runs the full categorization pipeline and prints what would happen, without touching any playlists.

## Adding a new category

1. Open `src/core/config.py`
2. Add a `CategoryConfig` entry to `_get_default_categories()`:

```python
'New Category Name': CategoryConfig(
    name='New Category Name',
    keywords=['keyword1', 'keyword2', 'multi word phrase'],
    exclude_keywords=['term that shouldnt match here'],
    channels=['Specific Channel Name'],  # optional
    priority=70  # 0-100, higher = evaluated first
),
```

3. Add a test in `tests/test_categorizer.py`:

```python
def test_new_category_categorization(self):
    video = Video(video_id="test_new", title="Video About Keyword1")
    match = self.categorizer.categorize(video)
    assert match is not None
    assert match.category_name == "New Category Name"
```

4. Run the test to confirm it works
5. Run `--dry-run` to see how the new category affects your actual playlists

## Project path resolution

All file paths go through `get_project_paths()` in `src/core/config.py`. Never use `os.getcwd()` or relative paths. The function uses `Path(__file__).resolve()` to find the project root regardless of working directory.

## Logging

Use `get_logger('component_name')` from `core/logger.py`. Logs write to `logs/component_name_YYYYMMDD.log` and to console.

For operation timing and context:

```python
with OperationLogger(self.logger, "What you're doing") as op:
    # do stuff
    op.add_detail("count", 42)
# logs: "Completed: What you're doing (1.23s) - count=42"
```

## Quota management during development

The YouTube API allows 10,000 units/day. List operations cost 1 unit, writes cost 50. A full organization run on a large library (1000+ videos) can cost 2,000-5,000 units.

During development, use `--dry-run` to avoid consuming quota. If you need to test real API writes, use a test account or a small test playlist.

## Code style

- PEP 8
- Docstrings on all public classes and functions
- Type hints on function signatures
- Handle `HttpError` explicitly: check `e.resp.status` for 403, 404, 500, 503
- No hardcoded paths, no hardcoded credentials

## Branch workflow

```
feature/short-description     # new features
fix/issue-description         # bug fixes
docs/what-changed             # documentation only
refactor/component-name       # internal changes
```

Commit format: `feat(categorizer): add channel-based overrides`

## Running the consolidation tool

`src/consolidate.py` is a separate tool for merging existing playlists into consolidated categories. It has its own `CONSOLIDATION_PLAN` dict defining which source playlists map to which target categories.

```bash
python src/consolidate.py              # dry-run (safe)
python src/consolidate.py --live       # actually execute
python src/consolidate.py --live --no-delete  # execute but don't delete empty playlists
```

The consolidation plan reflects the actual state of the developer's YouTube account as of early 2026 and should be modified before use on a different account.
