# Native rewrite status

The three CLIs share a setup wizard, DNS lookup, bounded TCP connect scan, and Base64 encoding. Rust adds SHA-256 and the macOS app embeds its executable through a small process interface. Settings are written to `~/.config/kaput/settings.conf` on Unix systems. Windows defaults are documented as per-user configuration; consult the application behavior on your target Windows environment.

Current native scope is intentionally narrower than the Python project. In particular, there is no feature parity for OSINT, web crawling/fuzzing, CVE catalog checks, packet capture, or reporting. Do not infer that omitted features work because the Python legacy contains similarly named modules.
