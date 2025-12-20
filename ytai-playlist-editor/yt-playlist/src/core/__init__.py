# YouTube Playlist Organizer - Core Module
"""Core utilities for path management, configuration, and logging."""

from .config import Config, get_project_paths
from .logger import get_logger, setup_logger

__all__ = ["Config", "get_project_paths", "setup_logger", "get_logger"]
