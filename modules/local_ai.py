"""Compatibility imports; OSINT implementation lives in modules.osint."""

from .osint import (
    list_models,
    configured_model,
    best_model,
    analyze_osint,
)

__all__ = ["list_models", "configured_model", "best_model", "analyze_osint"]
