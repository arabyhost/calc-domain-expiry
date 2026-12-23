"""Finds the domain in what people paste: an address, an email, a name in Arabic letters."""
import re
import unicodedata

INVISIBLE = re.compile("[\u200b\u200e\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:(//)?", re.I)


class Wrong(ValueError):
    """There is no domain in the text"""


def host(text):
    """https://www.Example.com:443/a?b -> example.com, sales@example.com -> example.com"""
    text = INVISIBLE.sub("", str(text)).strip()
    if SCHEME.match(text) and not re.match(r"^[^/:]+:\d+(/|$)", text):
        text = SCHEME.sub("", text)
    text = re.split(r"[/?#\\\s]", text, maxsplit=1)[0].rsplit("@", 1)[-1]
    text = unicodedata.normalize("NFKC", re.sub(r":\d*$", "", text).replace("\u3002", ".")).lower().strip(".")
    if text.startswith("www.") and text.count(".") > 1:
        text = text[4:]
    labels = text.split(".")
    if len(labels) < 2 or labels[-1].isdecimal() or not all(map(is_label, labels)) or len(ascii_name(text)) > 253:
        raise Wrong(text)
    return text


def is_label(label):
    good = all(sign in "-_\u200c\u200d" or unicodedata.category(sign)[0] in "LMN" for sign in label)
    return bool(label) and good and label[0] != "-" and label[-1] != "-" and len(ascii_label(label)) <= 63


def ascii_label(label):
    return label if label.isascii() else "xn--" + label.encode("punycode").decode("ascii")


def ascii_name(name):
    """\u0645\u062b\u0627\u0644.com -> xn--mgbh0fb.com, the way DNS keeps it"""
    return ".".join(map(ascii_label, name.split(".")))


def native_name(name):
    """xn--mgbh0fb.com -> \u0645\u062b\u0627\u0644.com, the way people read it"""
    labels = []
    for label in name.split("."):
        if label.startswith("xn--"):
            try:
                label = label[4:].encode("ascii").decode("punycode")
            except UnicodeError:
                raise Wrong(name)
        labels.append(label)
    return ".".join(labels)
