#!/usr/bin/env python3
"""
Tests for configuration management.
"""

import sys
import tempfile
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.config import CategoryConfig, Config, get_project_paths


class TestConfig:
    """Test cases for configuration."""

    def test_default_config(self):
        """Test default configuration creation."""
        config = Config()

        assert config.categories is not None
        assert len(config.categories) > 0
        assert config.version == "2.0.0"

    def test_default_categories(self):
        """Test default categories are present."""
        config = Config()

        expected_categories = [
            "AI & Technology",
            "Space & Astronomy",
            "Cryptocurrency",
            "UFO & Aliens",
        ]

        for cat in expected_categories:
            assert cat in config.categories, f"Missing category: {cat}"

    def test_category_config(self):
        """Test CategoryConfig dataclass."""
        cat = CategoryConfig(
            name="Test Category",
            keywords=["test", "example"],
            exclude_keywords=["exclude"],
            priority=75,
        )

        assert cat.name == "Test Category"
        assert len(cat.keywords) == 2
        assert cat.priority == 75

    def test_category_serialization(self):
        """Test category to/from dict."""
        original = CategoryConfig(
            name="Test",
            keywords=["a", "b"],
            exclude_keywords=["c"],
            channels=["Channel1"],
            priority=80,
        )

        as_dict = original.to_dict()
        restored = CategoryConfig.from_dict(as_dict)

        assert restored.name == original.name
        assert restored.keywords == original.keywords
        assert restored.exclude_keywords == original.exclude_keywords
        assert restored.channels == original.channels
        assert restored.priority == original.priority

    def test_config_save_load(self):
        """Test config save and load."""
        # Create config with custom values
        config = Config()
        config.dry_run = True
        config.api_delay_seconds = 2.5

        # Save to temp file
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = Path(f.name)

        try:
            config.save(temp_path)

            # Load it back
            loaded = Config.load(temp_path)

            assert loaded.dry_run == config.dry_run
            assert loaded.api_delay_seconds == config.api_delay_seconds
            assert len(loaded.categories) == len(config.categories)
        finally:
            temp_path.unlink()

    def test_sorted_categories(self):
        """Test category sorting by priority."""
        config = Config()

        sorted_cats = config.get_sorted_categories()

        # Verify sorted by priority descending
        for i in range(len(sorted_cats) - 1):
            assert sorted_cats[i].priority >= sorted_cats[i + 1].priority

    def test_project_paths(self):
        """Test project path resolution."""
        paths = get_project_paths()

        assert "root" in paths
        assert "src" in paths
        assert "config" in paths
        assert "data" in paths
        assert "logs" in paths
        assert "backups" in paths

        # Verify paths exist (should be created)
        for name in ["config", "data", "logs", "backups"]:
            assert paths[name].exists(), f"Path should exist: {name}"


def run_tests():
    """Run all tests manually."""
    print("Running config tests...")
    print("=" * 60)

    tests = TestConfig()

    test_methods = [
        ("Default config", tests.test_default_config),
        ("Default categories", tests.test_default_categories),
        ("CategoryConfig", tests.test_category_config),
        ("Category serialization", tests.test_category_serialization),
        ("Config save/load", tests.test_config_save_load),
        ("Sorted categories", tests.test_sorted_categories),
        ("Project paths", tests.test_project_paths),
    ]

    passed = 0
    failed = 0

    for name, test_func in test_methods:
        try:
            test_func()
            print(f"✅ {name}")
            passed += 1
        except AssertionError as e:
            print(f"❌ {name}: {e}")
            failed += 1
        except Exception as e:
            print(f"❌ {name}: {type(e).__name__}: {e}")
            failed += 1

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
