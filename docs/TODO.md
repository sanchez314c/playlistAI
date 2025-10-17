# TODO

Known gaps and planned improvements.

## High priority

### Resume correctness for large libraries

When resuming an interrupted run, `collect_source_videos()` is not re-called. The tool uses the `VideoOperation` list already saved in the progress file. This means if new videos were added to the source playlist between the original run and the resume, they won't be processed until the next fresh run.

**Fix**: On resume, compare the current source playlist contents against the saved operation list and add new operations for any videos not already tracked.

### Quota tracking persistence

`QuotaTracker` resets when the process exits. If you run the tool twice in one day, the second run doesn't know how much quota the first run used. This means you can accidentally exceed the daily limit.

**Fix**: Persist quota usage to a daily JSON file in `data/`. Load it on init and combine with in-memory tracking.

## Medium priority

### Channel-based category rules in default config

`CategoryConfig` supports a `channels` field, but none of the default categories use it. Users who regularly watch specific channels could get much better categorization by assigning channels to categories.

**Fix**: Document a pattern for users to add channel rules to their config, and add a few examples in the default config comments.

### Consolidation plan generalization

`src/consolidate.py` has a hardcoded `CONSOLIDATION_PLAN` dict tied to the developer's specific playlist names. Anyone else using it needs to manually edit the source file.

**Fix**: Move the consolidation plan to a JSON config file similar to `organizer_config.json`. Add a CLI flag to specify the consolidation plan file.

### Test coverage for `progress.py`

There are tests for categorization and config but no tests for `ProgressTracker`. Resume logic is one of the most important features and has no automated coverage.

**Fix**: Add `tests/test_progress.py` covering: start_new_run, save/load roundtrip, update_operation stats, get_latest_incomplete_run, list_runs.

### Test coverage for `api/client.py`

The YouTube API client has no tests (it needs actual API credentials to run). Add unit tests with mocked HTTP responses.

**Fix**: Use `unittest.mock` to mock `googleapiclient.discovery.build` and patch the HTTP responses. Test quota tracking, error handling paths, and the fallback in `get_watch_later_videos()`.

## Low priority

### Windows path handling in run-source-windows.bat

The Windows batch file is a basic template. It doesn't create a venv or handle the case where Python isn't in PATH.

**Fix**: Rewrite `run-source-windows.bat` to use `py -3` launcher, check for venv, activate it, and handle errors with informative messages.

### Log rotation

Log files accumulate indefinitely in `logs/`. There's no rotation or cleanup.

**Fix**: Add log rotation (e.g., keep 30 days) or at least document that users should periodically clean `logs/`.

### `--dry-run` progress file cleanup

Dry runs save a progress file in `data/progress/`. These are meaningless for resume purposes (a dry run can't be resumed into a live run) but accumulate alongside real run files.

**Fix**: Either don't save progress for dry runs, or write to a different directory like `data/progress/dry-runs/`.

### Interactive setup completeness

The interactive setup in `interactive_setup()` only handles add/remove/reset for categories. It doesn't expose other config options like `source_playlists`, `preserve_playlists`, `api_delay_seconds`, or `remove_from_source`.

**Fix**: Expand the interactive setup to expose more config options, or build a separate `--config-wizard` mode.

## Deferred

### LLM-based categorization

Using an LLM API to categorize videos would handle edge cases better but adds API cost and latency per video. Not planned unless keyword matching proves consistently inadequate.

### GUI

No GUI planned. This is a CLI tool. If a web UI is needed, it would be a separate project.

### OAuth token refresh notification

When the refresh token expires (rare, but happens if the app is revoked), the automated run fails silently. A notification mechanism (email, desktop notification) would help.
