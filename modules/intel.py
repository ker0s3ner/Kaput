"""Compatibility imports; OSINT implementation lives in modules.osint."""

from .osint import (
    breach_check,
    gravatar_lookup,
    crt_sh_lookup,
    paste_search,
    phone_enrich,
)

__all__ = ["breach_check", "gravatar_lookup", "crt_sh_lookup", "paste_search", "phone_enrich"]
