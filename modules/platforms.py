"""Compatibility imports; OSINT implementation lives in modules.osint."""

from .osint import OUR_PLATFORMS, get_platforms, get_platform_count, load_sherlock

__all__ = ["OUR_PLATFORMS", "get_platforms", "get_platform_count", "load_sherlock"]
