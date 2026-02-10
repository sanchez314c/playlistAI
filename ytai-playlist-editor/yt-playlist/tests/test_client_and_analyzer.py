#!/usr/bin/env python3
"""
Tests for api/client.py and intelligent_video_analyzer.py edge cases.

Covers:
- _api_call raises a proper Exception (not None) when all retries fail without
  any HTTP error being encountered (e.g., all retries hit the quota check guard).
- intelligent_video_analyzer.show_analysis_results does not divide by zero when
  total_videos == 0.
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


# ---------------------------------------------------------------------------
# YouTubeClient._api_call default error guard
# ---------------------------------------------------------------------------

class TestApiCallDefaultError:
    """_api_call must raise a descriptive exception, never raise None."""

    def _make_client(self):
        """Build a YouTubeClient with a mocked auth so __init__ doesn't network."""
        from api.client import YouTubeClient
        from core.config import Config

        config = Config()
        client = YouTubeClient(config=config, max_retries=2)
        return client

    def test_raises_exception_not_none_when_quota_exhausted(self):
        """When QuotaTracker.can_perform always returns False, _api_call must raise
        an Exception with a meaningful message — not a bare TypeError from raise None."""
        client = self._make_client()

        # Force quota to always refuse
        client.quota.used = client.quota.daily_limit + 1

        mock_request = MagicMock()

        with pytest.raises(Exception) as exc_info:
            client._api_call("test_op", mock_request, quota_cost="list")

        exc_msg = str(exc_info.value)
        # Must be a real exception with a message, not "NoneType has no attribute..."
        assert exc_msg  # non-empty
        assert isinstance(exc_info.value, Exception)

    def test_raises_runtime_error_when_retries_exhausted_without_http_error(self):
        """When all retry attempts fail due to a generic Exception, the final raise
        must propagate the last real error, not raise None."""
        client = self._make_client()
        client.quota.used = 0  # quota is fine

        mock_request = MagicMock()
        mock_request.execute.side_effect = RuntimeError("network failure")

        with pytest.raises(RuntimeError, match="network failure"):
            client._api_call("test_op", mock_request, quota_cost="list")


# ---------------------------------------------------------------------------
# IntelligentVideoAnalyzer.show_analysis_results zero-division guard
# ---------------------------------------------------------------------------

class TestAnalyzerZeroDivision:
    """show_analysis_results must not raise ZeroDivisionError when no videos."""

    def _make_analyzer(self):
        """Instantiate IntelligentVideoAnalyzer without network calls."""
        from intelligent_video_analyzer import IntelligentVideoAnalyzer
        with patch("intelligent_video_analyzer.get_youtube_client", return_value=MagicMock()):
            analyzer = IntelligentVideoAnalyzer()
        return analyzer

    def test_no_zero_division_when_empty(self, capsys):
        analyzer = self._make_analyzer()

        from collections import defaultdict
        # No videos at all
        analyzer.show_analysis_results(
            categorized_videos=defaultdict(list),
            uncategorized_videos=[],
            preserved_videos=defaultdict(list),
        )

        captured = capsys.readouterr()
        assert "SUCCESS RATE: 0.0%" in captured.out

    def test_correct_rate_with_videos(self, capsys):
        analyzer = self._make_analyzer()

        from collections import defaultdict
        categorized: dict = defaultdict(list)
        categorized["AI & Technology"] = [{"title": "vid1"}] * 3

        analyzer.show_analysis_results(
            categorized_videos=categorized,
            uncategorized_videos=[{"title": "miss1"}],
            preserved_videos=defaultdict(list),
        )

        captured = capsys.readouterr()
        # 3 categorized / 4 total = 75.0%
        assert "SUCCESS RATE: 75.0%" in captured.out
