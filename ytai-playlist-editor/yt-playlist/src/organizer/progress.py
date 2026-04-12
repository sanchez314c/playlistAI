#!/usr/bin/env python3
"""
Progress Tracking System
Allows resuming interrupted organization runs and tracks operation history.
"""

import contextlib
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent.parent))
from core.config import get_project_paths
from core.logger import get_logger


class OperationStatus(str, Enum):
    """Status of an organization operation."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class VideoOperation:
    """Record of a single video operation."""

    video_id: str
    video_title: str
    source_playlist_id: str
    target_category: str
    target_playlist_id: str = ""
    status: OperationStatus = OperationStatus.PENDING
    error_message: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "video_id": self.video_id,
            "video_title": self.video_title,
            "source_playlist_id": self.source_playlist_id,
            "target_category": self.target_category,
            "target_playlist_id": self.target_playlist_id,
            "status": self.status.value,
            "error_message": self.error_message,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VideoOperation":
        return cls(
            video_id=data["video_id"],
            video_title=data["video_title"],
            source_playlist_id=data["source_playlist_id"],
            target_category=data["target_category"],
            target_playlist_id=data.get("target_playlist_id", ""),
            status=OperationStatus(data.get("status", "pending")),
            error_message=data.get("error_message", ""),
            timestamp=data.get("timestamp", datetime.now().isoformat()),
        )


@dataclass
class OrganizationProgress:
    """Overall progress of an organization run."""

    run_id: str
    started_at: str
    status: OperationStatus = OperationStatus.IN_PROGRESS

    # Configuration used
    source_playlists: List[str] = field(default_factory=list)
    dry_run: bool = False

    # Playlists created during this run
    created_playlists: Dict[str, str] = field(default_factory=dict)  # category -> playlist_id

    # Video operations
    operations: List[VideoOperation] = field(default_factory=list)

    # Statistics
    total_videos: int = 0
    processed_videos: int = 0
    successful_moves: int = 0
    failed_moves: int = 0
    skipped_duplicates: int = 0
    uncategorized: int = 0

    # Timing
    completed_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "started_at": self.started_at,
            "status": self.status.value,
            "source_playlists": self.source_playlists,
            "dry_run": self.dry_run,
            "created_playlists": self.created_playlists,
            "operations": [op.to_dict() for op in self.operations],
            "total_videos": self.total_videos,
            "processed_videos": self.processed_videos,
            "successful_moves": self.successful_moves,
            "failed_moves": self.failed_moves,
            "skipped_duplicates": self.skipped_duplicates,
            "uncategorized": self.uncategorized,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OrganizationProgress":
        return cls(
            run_id=data["run_id"],
            started_at=data["started_at"],
            status=OperationStatus(data.get("status", "in_progress")),
            source_playlists=data.get("source_playlists", []),
            dry_run=data.get("dry_run", False),
            created_playlists=data.get("created_playlists", {}),
            operations=[VideoOperation.from_dict(op) for op in data.get("operations", [])],
            total_videos=data.get("total_videos", 0),
            processed_videos=data.get("processed_videos", 0),
            successful_moves=data.get("successful_moves", 0),
            failed_moves=data.get("failed_moves", 0),
            skipped_duplicates=data.get("skipped_duplicates", 0),
            uncategorized=data.get("uncategorized", 0),
            completed_at=data.get("completed_at", ""),
        )

    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.processed_videos == 0:
            return 0.0
        return (self.successful_moves / self.processed_videos) * 100

    def get_pending_operations(self) -> List[VideoOperation]:
        """Get operations that haven't been completed."""
        return [op for op in self.operations if op.status == OperationStatus.PENDING]

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the progress."""
        return {
            "run_id": self.run_id,
            "status": self.status.value,
            "progress": f"{self.processed_videos}/{self.total_videos}",
            "success_rate": f"{self.success_rate:.1f}%",
            "successful_moves": self.successful_moves,
            "failed_moves": self.failed_moves,
            "skipped_duplicates": self.skipped_duplicates,
            "uncategorized": self.uncategorized,
            "playlists_created": len(self.created_playlists),
            "dry_run": self.dry_run,
        }


class ProgressTracker:
    """
    Tracks and persists organization progress for resumable operations.
    """

    def __init__(self):
        self.logger = get_logger("progress_tracker")
        self.paths = get_project_paths()
        self.progress_dir = self.paths["progress"]
        self._current_progress: Optional[OrganizationProgress] = None

    def _get_progress_file(self, run_id: str) -> Path:
        """Get path to progress file for a run."""
        return self.progress_dir / f"progress_{run_id}.json"

    def start_new_run(
        self, source_playlists: List[str], dry_run: bool = False
    ) -> OrganizationProgress:
        """
        Start a new organization run.

        Returns:
            New OrganizationProgress instance
        """
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        self._current_progress = OrganizationProgress(
            run_id=run_id,
            started_at=datetime.now().isoformat(),
            source_playlists=source_playlists,
            dry_run=dry_run,
        )

        self.save()
        self.logger.info(f"Started new organization run: {run_id}")

        return self._current_progress

    def load_run(self, run_id: str) -> Optional[OrganizationProgress]:
        """
        Load an existing run for resuming.

        Returns:
            OrganizationProgress if found, None otherwise
        """
        progress_file = self._get_progress_file(run_id)

        if not progress_file.exists():
            self.logger.warning(f"Progress file not found: {progress_file}")
            return None

        try:
            with open(progress_file, encoding="utf-8") as f:
                data = json.load(f)

            self._current_progress = OrganizationProgress.from_dict(data)
            proc = self._current_progress.processed_videos
            total = self._current_progress.total_videos
            self.logger.info(f"Loaded run {run_id}: {proc}/{total} processed")

            return self._current_progress

        except Exception as e:
            self.logger.error(f"Failed to load progress: {e}")
            return None

    def get_latest_incomplete_run(self) -> Optional[str]:
        """
        Find the most recent incomplete run.

        Returns:
            Run ID if found, None otherwise
        """
        progress_files = sorted(self.progress_dir.glob("progress_*.json"), reverse=True)

        for progress_file in progress_files:
            try:
                with open(progress_file, encoding="utf-8") as f:
                    data = json.load(f)

                if data.get("status") == OperationStatus.IN_PROGRESS.value:
                    run_id = data.get("run_id")
                    self.logger.info(f"Found incomplete run: {run_id}")
                    return run_id

            except Exception:
                continue

        return None

    def save(self):
        """Save current progress to disk atomically (write-then-rename)."""
        if not self._current_progress:
            return

        progress_file = self._get_progress_file(self._current_progress.run_id)
        tmp_file = progress_file.with_suffix(".tmp")

        try:
            with open(tmp_file, "w", encoding="utf-8") as f:
                json.dump(self._current_progress.to_dict(), f, indent=2, ensure_ascii=False)
            tmp_file.replace(progress_file)
        except OSError as e:
            run_id = self._current_progress.run_id
            self.logger.error(f"Failed to save progress for run {run_id}: {e}")
            if tmp_file.exists():
                with contextlib.suppress(OSError):
                    tmp_file.unlink()

    @property
    def current(self) -> Optional[OrganizationProgress]:
        """Get current progress."""
        return self._current_progress

    def set_total_videos(self, count: int):
        """Set the total number of videos to process."""
        if self._current_progress:
            self._current_progress.total_videos = count
            self.save()

    def add_operation(self, operation: VideoOperation):
        """Add a video operation to track."""
        if self._current_progress:
            self._current_progress.operations.append(operation)

    def update_operation(
        self,
        video_id: str,
        status: OperationStatus,
        target_playlist_id: str = "",
        error_message: str = "",
    ):
        """Update the status of a video operation."""
        if not self._current_progress:
            return

        for op in self._current_progress.operations:
            if op.video_id == video_id:
                # Only count as processed if transitioning from PENDING to a terminal state.
                # Guard prevents double-counting if update_operation is called twice for the
                # same video_id.
                was_pending = op.status == OperationStatus.PENDING

                op.status = status
                op.target_playlist_id = target_playlist_id or op.target_playlist_id
                op.error_message = error_message
                op.timestamp = datetime.now().isoformat()

                if was_pending:
                    self._current_progress.processed_videos += 1

                    if status == OperationStatus.COMPLETED:
                        self._current_progress.successful_moves += 1
                    elif status == OperationStatus.FAILED:
                        self._current_progress.failed_moves += 1
                    elif status == OperationStatus.SKIPPED:
                        self._current_progress.skipped_duplicates += 1

                break

        # Auto-save every 10 processed videos to limit data-loss window.
        if self._current_progress.processed_videos % 10 == 0:
            self.save()

    def record_uncategorized(self, count: int):
        """Record count of uncategorized videos."""
        if self._current_progress:
            self._current_progress.uncategorized = count
            self.save()

    def record_created_playlist(self, category: str, playlist_id: str):
        """Record a playlist created during this run."""
        if self._current_progress:
            self._current_progress.created_playlists[category] = playlist_id
            self.save()

    def complete_run(self, success: bool = True):
        """Mark the current run as complete."""
        if self._current_progress:
            self._current_progress.status = (
                OperationStatus.COMPLETED if success else OperationStatus.FAILED
            )
            self._current_progress.completed_at = datetime.now().isoformat()
            self.save()

            self.logger.info(
                f"Run {self._current_progress.run_id} completed: "
                f"{self._current_progress.successful_moves} moved, "
                f"{self._current_progress.failed_moves} failed"
            )

    def list_runs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """List recent organization runs."""
        progress_files = sorted(self.progress_dir.glob("progress_*.json"), reverse=True)

        runs = []
        for progress_file in progress_files[:limit]:
            try:
                with open(progress_file, encoding="utf-8") as f:
                    data = json.load(f)

                runs.append(
                    {
                        "run_id": data.get("run_id"),
                        "status": data.get("status"),
                        "started_at": data.get("started_at"),
                        "total_videos": data.get("total_videos", 0),
                        "successful_moves": data.get("successful_moves", 0),
                        "dry_run": data.get("dry_run", False),
                    }
                )
            except Exception:
                continue

        return runs


if __name__ == "__main__":
    # Test progress tracking
    tracker = ProgressTracker()

    # Check for incomplete runs
    incomplete = tracker.get_latest_incomplete_run()
    if incomplete:
        print(f"Found incomplete run: {incomplete}")
        progress = tracker.load_run(incomplete)
        if progress:
            print(f"Summary: {progress.get_summary()}")
    else:
        print("No incomplete runs found")

    # List recent runs
    print("\nRecent runs:")
    for run in tracker.list_runs(5):
        print(f"  - {run['run_id']}: {run['status']} ({run['successful_moves']} moved)")
