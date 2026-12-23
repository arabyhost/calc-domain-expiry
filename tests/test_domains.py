import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "extension", "pythonpath"), os.path.join(ROOT, "tests")]
import fake  # noqa: E402

os.environ["DOMAIN_DATES_REGISTRIES"] = fake.start()
from arabyhost_domain_dates import names, registry, texts  # noqa: E402


class Names(unittest.TestCase):
    def test_the_domain_in_what_people_paste(self):
        for text in ("example.com", " Example.COM. ", "www.example.com", "https://www.example.com/a/b?c=d#e", "http://user:pw@example.com:8080/",
                     "sales@example.com", "mailto:sales@example.com", "example.com:443", "//example.com/x".strip("/"), "\u200fexample.com\u200e",
                     "https://example.com?x=a@b.org", "ftp://example.com"):
            self.assertEqual(names.host(text), "example.com", text)
        self.assertEqual(names.host("shop.example.co.uk"), "shop.example.co.uk")
        self.assertEqual(names.host("www.com"), "www.com")

    def test_what_is_not_a_domain(self):
        for text in ("", "example", "192.168.1.1", "a b.com", "-a.com", "a..com", "Domain", "a" * 64 + ".com", "ex!ample.com", "12.5"):
            with self.assertRaises(names.Wrong, msg=text):
                names.host(text)

    def test_names_in_other_letters(self):
        for native, ascii_ in (("مثال.com", "xn--mgbh0fb.com"), ("été.fr", "xn--t-9fab.fr"), ("موقع.السعودية", "xn--4gbrim.xn--mgberp4a5d4ar"),
                               ("bücher.de", "xn--bcher-kva.de"), ("plain.com", "plain.com")):
            self.assertEqual(names.ascii_name(native), ascii_)
            self.assertEqual(names.native_name(ascii_), native)
        self.assertEqual(names.ascii_name(names.host("https://BÜCHER.de/")), "xn--bcher-kva.de")


class Registries(unittest.TestCase):
    def test_what_the_registries_say(self):
        asked, seen = registry.Registries(), []
        wanted = ["fine.test", "www.fine.test", "held.test", "gone.test", "private.test", "nobody.test", "a.shop.co.test", "xn--mgbh0fb.test", "busy.test",
                  "blocked.test", "a.down", "a.broken", "a.nowhere", "fine.test"]
        found = asked.ask_all(wanted, seen.append)
        self.assertEqual(seen[-1], 13)
        for name, note, days in (("fine.test", "", 200), ("www.fine.test", "", 200), ("held.test", "held", 90), ("gone.test", "redemption", -40),
                                 ("private.test", "unpublished", None), ("nobody.test", "unknown", None), ("a.shop.co.test", "", 45),
                                 ("busy.test", "", 70), ("blocked.test", "busy", None), ("a.down", "unreachable", None), ("a.broken", "unreachable", None),
                                 ("a.nowhere", "no_registry", None)):
            self.assertEqual((found[name].note, found[name].expires), (note, None if days is None else fake.after(days)), name)
        self.assertEqual(found["xn--mgbh0fb.test"].registrar, "ArabyHost")
        self.assertEqual(found["a.shop.co.test"].domain, "shop.co.test")
        asked.ask_all(["fine.test"])
        self.assertEqual(fake.Registry.seen.count("dns.json"), 1, "the list is read once")

    def test_every_text_is_in_three_languages(self):
        for key, row in texts.TEXTS.items():
            self.assertEqual((len(row), len({text.count("%d") for text in row})), (3, 1), key)


if __name__ == "__main__":
    unittest.main()
