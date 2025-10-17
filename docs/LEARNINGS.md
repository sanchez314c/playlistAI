# Learnings

Things discovered during development that changed how the tool works.

## Watch Later is restricted via the API

The YouTube Data API's Watch Later playlist (ID: `WL`) is not accessible to third-party apps for most accounts. Attempts to call `playlistItems().list(playlistId="WL")` return a 403. The v1 scripts hit this immediately and had to work around it by looking for user-created "Watch Later 2" playlists.

The v2 client handles this in `get_watch_later_videos()` with an automatic fallback: try `WL`, and if it fails, search all playlists for one with "watch later" in the name.

**Lesson**: YouTube API documentation does not always reflect what actually works for regular user accounts. Test with a real account, not just the reference docs.

## OAuth token management needs its own directory

In v1, the `token.pickle` was written to the working directory. This caused problems when running from different directories. The tool couldn't find its own token when called from a cron job or a different working directory.

The fix: `get_project_paths()` in `core/config.py` resolves all paths using `Path(__file__).resolve()` from the config file's own location, not from `os.getcwd()`. The config file knows where it lives, so it can always resolve `config/` relative to the project root.

**Lesson**: Never use the working directory for persistent state. Use paths relative to the file, not relative to where the user ran the script.

## Keyword scoring needs title weighting

Early versions treated title and description keywords equally. This caused videos about, say, Bitcoin (mentioned once in the description of an AI video) to get miscategorized. The title is a much stronger signal than the description.

The fix: title matches get a 3x weight multiplier. Multi-word phrases (e.g., "near death experience") also get a 2x bonus because they're more specific than single words.

**Lesson**: Not all text is equal. The structure of the data matters for scoring.

## Exclusion rules must be on title only

Initial exclusion rules checked both title and description. This caused legitimate videos to be excluded because their description mentioned an excluded term in passing (e.g., a tech video that mentioned "alien technology" in a description). Exclusions now only apply to the title.

**Lesson**: Overly aggressive filtering creates false negatives. Apply exclusions to the most specific, user-visible signal only.

## The consolidation plan is account-specific

`src/consolidate.py` has a hardcoded `CONSOLIDATION_PLAN` dict that maps specific playlist names from the developer's YouTube account. This is not a general-purpose consolidation tool. It reflects the actual playlist structure that existed at development time.

Anyone else using this tool would need to customize `CONSOLIDATION_PLAN` for their own playlists.

**Lesson**: Data-specific code should be clearly labeled as such and not presented as a reusable generic feature.

## Progress must be saved frequently

Early versions saved progress only on completion. A crashed run lost all intermediate state. The fix: save after every 10 operations in `update_operation()`, and save on `KeyboardInterrupt` in `main()`.

**Lesson**: For long-running API operations, treat each unit of work as a potential failure point. Save state often.

## YouTube API rate limiting is real

Hitting the API without delays triggered 429 responses and intermittent 500 errors. The fix: a 1-second `time.sleep()` after every API call in `_api_call()`. For 500/503 errors, exponential backoff (2^attempt seconds) up to `max_retries`.

**Lesson**: The YouTube API is not fast. Budget for 1-2 seconds per video operation. A 500-video library takes 15-30 minutes to organize.

## Backup before any live run

The v1 batch scripts didn't always back up before running. One run moved videos to wrong playlists and there was no easy way to undo it. The v2 engine always calls `create_backup()` before the first live operation.

**Lesson**: Destructive operations on someone's data need a rollback path. Build it before building the feature.

## Config must round-trip cleanly

Early config serialization had subtle issues where loading a saved config produced different behavior than the original (e.g., category ordering changed, None vs empty list). The fix: explicit `to_dict()` and `from_dict()` on all config classes, with test coverage in `tests/test_config.py`.

**Lesson**: Any config you save must be testable via a roundtrip test. If save/load isn't tested, it will drift.
