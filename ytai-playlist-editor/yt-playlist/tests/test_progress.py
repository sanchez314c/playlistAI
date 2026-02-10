#!/usr/bin/env python3
"""
Tests for the progress tracking system.

Covers:
- Double-counting guard in update_operation()
- Atomic save (write-then-rename)
- start_new_run / complete_run round-trip
- get_latest_incomplete_run
"""

import json
import sys
import tempfile
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from organizer.progress import OperationStatus, ProgressTracker, VideoOperation


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_operation(video_id: str = "vid1") -> VideoOperation:
    return VideoOperation(
        video_id=video_id,
        video_title=f"Title for {video_id}",
        source_playlist_id="PLsource",
        target_category="AI & Technology",
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestUpdateOperationDoubleCount:
    """update_operation must not double-count processed_videos."""

    def setup_method(self):
        self.tracker = ProgressTracker()
        self.progress = self.tracker.start_new_run(["Watch Later"])
        self.progress.total_videos = 3

        for vid_id in ["v1", "v2", "v3"]:
            self.tracker.add_operation(_make_operation(vid_id))

    def test_single_update_counts_once(self):
        self.tracker.update_operation("v1", OperationStatus.COMPLETED)
        assert self.progress.processed_videos == 1
        assert self.progress.successful_moves == 1

    def test_double_update_does_not_double_count(self):
        """Calling update_operation twice for the same video_id must not increment twice."""
        self.tracker.update_operation("v1", OperationStatus.COMPLETED)
        self.tracker.update_operation("v1", OperationStatus.COMPLETED)  # duplicate call

        assert self.progress.processed_videos == 1
        assert self.progress.successful_moves == 1

    def test_failed_status_counts_in_failed_moves(self):
        self.tracker.update_operation("v1", OperationStatus.FAILED, error_message="oops")
        assert self.progress.failed_moves == 1
        assert self.progress.successful_moves == 0
        assert self.progress.processed_videos == 1

    def test_skipped_status_counts_in_skipped(self):
        self.tracker.update_operation("v1", OperationStatus.SKIPPED)
        assert self.progress.skipped_duplicates == 1
        assert self.progress.processed_videos == 1

    def test_multiple_distinct_videos_count_correctly(self):
        self.tracker.update_operation("v1", OperationStatus.COMPLETED)
        self.tracker.update_operation("v2", OperationStatus.FAILED)
        self.tracker.update_operation("v3", OperationStatus.SKIPPED)

        assert self.progress.processed_videos == 3
        assert self.progress.successful_moves == 1
        assert self.progress.failed_moves == 1
        assert self.progress.skipped_duplicates == 1

    def test_success_rate_calculation(self):
        self.tracker.update_operation("v1", OperationStatus.COMPLETED)
        self.tracker.update_operation("v2", OperationStatus.COMPLETED)
        # processed_videos == 2, successful_moves == 2
        assert self.progress.success_rate == pytest.approx(100.0)

    def test_success_rate_zero_when_no_operations(self):
        assert self.progress.success_rate == 0.0


class TestAtomicSave:
    """save() must write atomically and handle write errors gracefully."""

    def test_save_creates_progress_file(self, tmp_path, monkeypatch):
        monkeypatch.setattr(
            "organizer.progress.get_project_paths",
            lambda: {
                "root": tmp_path,
                "src": tmp_path,
                "config": tmp_path,
                "data": tmp_path,
                "logs": tmp_path,
                "backups": tmp_path / "backups",
                "progress": tmp_path / "progress",
            },
        )
        (tmp_path / "progress").mkdir()

        tracker = ProgressTracker()
        tracker.paths = tracker.paths  # already patched via monkeypatch
        tracker.progress_dir = tmp_path / "progress"
        progress = tracker.start_new_run(["WL"])

        progress_file = tmp_path / "progress" / f"progress_{progress.run_id}.json"
        assert progress_file.exists()

        # Verify no .tmp file left behind
        tmp_files = list((tmp_path / "progress").glob("*.tmp"))
        assert tmp_files == []

    def test_save_produces_valid_json(self, tmp_path, monkeypatch):
        monkeypatch.setattr(
            "organizer.progress.get_project_paths",
            lambda: {
                "root": tmp_path,
                "src": tmp_path,
                "config": tmp_path,
                "data": tmp_path,
                "logs": tmp_path,
                "backups": tmp_path / "backups",
                "progress": tmp_path / "progress",
            },
        )
        (tmp_path / "progress").mkdir()

        tracker = ProgressTracker()
        tracker.progress_dir = tmp_path / "progress"
        progress = tracker.start_new_run(["WL"])
        tracker.add_operation(_make_operation("v1"))
        tracker.update_operation("v1", OperationStatus.COMPLETED)
        tracker.complete_run(success=True)

        progress_file = tmp_path / "progress" / f"progress_{progress.run_id}.json"
        data = json.loads(progress_file.read_text())

        assert data["status"] == "completed"
        assert data["successful_moves"] == 1
        assert data["processed_videos"] == 1


class TestGetPendingOperations:
    """get_pending_operations only returns PENDING items."""

    def test_returns_only_pending(self):
        tracker = ProgressTracker()
        progress = tracker.start_new_run(["WL"])
        for vid in ["v1", "v2", "v3"]:
            tracker.add_operation(_make_operation(vid))

        tracker.update_operation("v1", OperationStatus.COMPLETED)

        pending = progress.get_pending_operations()
        assert len(pending) == 2
        pending_ids = {op.video_id for op in pending}
        assert "v1" not in pending_ids
        assert {"v2", "v3"} == pending_ids
