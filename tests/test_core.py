import socket
import threading
import unittest

from modules.crypto_tools import EncryptionTools, EncodingTools
from modules.scanner import PortScanner
from modules.utils import NetworkUtils
from modules.vuln_scanner import CVEScanner
from modules.osint import SmartPersonLookup


class CoreTests(unittest.TestCase):
    def test_port_range_validation(self):
        self.assertEqual(NetworkUtils.parse_port_range("80, 443, 80"), [80, 443])
        with self.assertRaises(ValueError):
            NetworkUtils.parse_port_range("80-nope")
        with self.assertRaises(ValueError):
            NetworkUtils.parse_port_range("0")

    def test_crypto_round_trips(self):
        text = "pässword / 42"
        key = EncryptionTools.generate_key()
        encrypted = EncryptionTools.aes_encrypt(text, key)
        self.assertEqual(EncryptionTools.aes_decrypt(encrypted, key), text)
        encoded = EncodingTools.hex_encode(text)
        self.assertEqual(EncodingTools.hex_decode(encoded), text)

    def test_tcp_scan_reports_open_and_closed(self):
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        port = listener.getsockname()[1]
        thread = threading.Thread(target=lambda: listener.accept()[0].close(), daemon=True)
        thread.start()
        try:
            results = PortScanner(timeout=0.3).scan("127.0.0.1", f"{port},{port + 1}", threads=2)
            self.assertEqual(results[port], "open")
            self.assertIn(results[port + 1], {"closed", "open"})
        finally:
            listener.close()

    def test_cve_matching_uses_banner_service_name(self):
        findings = CVEScanner()._scan_service("HTTP - Apache 2.4.49", 80, "HTTP - Apache 2.4.49")
        self.assertTrue(any(item["cve"] == "CVE-2021-41773" for item in findings))

    def test_osint_scope_is_bounded_and_dates_filter_posts(self):
        scope = SmartPersonLookup._select_platforms(["GitHub", "Reddit"])
        self.assertEqual(set(scope), {"GitHub", "Reddit"})
        posts = SmartPersonLookup._collect_posts([
            {"platform": "GitHub", "url": "https://github.com/example", "detail": {
                "public_posts": [
                    {"url": "https://example.test/old", "published_at": "2020-01-01"},
                    {"url": "https://example.test/new", "published_at": "2025-01-01"},
                ]
            }}
        ], since="2024-01-01", max_posts=1)
        self.assertEqual([post["url"] for post in posts], ["https://example.test/new"])

    def test_osint_username_identity_summary_is_public_and_attributed(self):
        found = [
            {
                "platform": "GitHub",
                "url": "https://github.com/alice-dev",
                "username": "alice-dev",
                "confidence": "web-confirmed",
                "confidence_score": 0.95,
                "detail": {"display_name": "Alice Example", "bio": "alice@example.org"},
            },
            {
                "platform": "Steam",
                "url": "https://steamcommunity.com/id/alice_playz",
                "username": "alice_playz",
                "confidence": "pattern",
                "confidence_score": 0.35,
                "detail": {"real_name": "Alice Example"},
            },
        ]
        self.assertEqual(SmartPersonLookup._collect_alias_usernames(found, "alice"), ["alice-dev", "alice_playz"])
        names = SmartPersonLookup._collect_public_names(found, "alice")
        self.assertEqual([item["name"] for item in names], ["Alice Example"])
        self.assertEqual({src["platform"] for src in names[0]["sources"]}, {"GitHub", "Steam"})


if __name__ == "__main__":
    unittest.main()
