import importlib.util
import re
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_script():
    stubs = {"pytesseract": types.ModuleType("pytesseract"), "PIL": types.ModuleType("PIL")}
    stubs["PIL"].Image = stubs["PIL"].ImageDraw = None
    saved = {name: sys.modules.get(name) for name in stubs}
    sys.modules.update(stubs)
    try:
        spec = importlib.util.spec_from_file_location("redact", ROOT / "scripts/maintenance/redact-screenshots.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        for name, module_before in saved.items():
            if module_before is None:
                sys.modules.pop(name)
            else:
                sys.modules[name] = module_before


redact = load_script()


class Sensitive(unittest.TestCase):
    def check(self, words, expected, keywords=None):
        for word in words:
            with self.subTest(word=word):
                self.assertEqual(redact.sensitive(word, keywords), expected)

    def test_public_addresses_are_redacted(self):
        self.check(["203.0.113.7", "203.0.113.7:443", "203,0,113,7"], True)

    def test_lab_addresses_are_kept(self):
        self.check(["10.30.0.10", "192.168.1.3", "127.0.0.1"], False)

    def test_ipv6_is_redacted_even_when_short(self):
        self.check(["2001:db8:1:2:3:4:5:6", "2001:db8::1", "fe80::1", "fe80::1%eth0", "(2001:db8::1)", "2001:db8::/32"], True)

    def test_times_are_not_ipv6(self):
        self.check(["12:34:56", "09:15"], False)

    def test_mac_addresses_are_redacted(self):
        self.check(["00:00:5e:00:53:01", "00-00-5E-00-53-01"], True)

    def test_vendor_domains_and_subdomains_are_kept(self):
        self.check(["splunk.com", "download.splunk.com", "GitHub.com"], False)

    def test_lookalike_domains_are_redacted(self):
        self.check(["notgoogle.com", "evil-github.com", "splunk.com.example.net"], True)

    def test_keywords_are_redacted(self):
        self.check(["hostname-01"], True, re.compile("hostname", re.I))
        self.check(["ordinary"], False, re.compile("hostname", re.I))


if __name__ == "__main__":
    unittest.main()
