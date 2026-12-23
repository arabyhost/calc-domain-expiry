"""Asks the registry of each domain when it ends, over RDAP, the public service that replaced WHOIS."""
import datetime
import json
import os
import re
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

# The list, kept by IANA, of the registry that answers for each ending. Another list is only for tests.
LIST = os.environ.get("DOMAIN_DATES_REGISTRIES") or "https://data.iana.org/rdap/dns.json"
AGENT = "DomainExpiryDatesForCalc/1.0 (+https://github.com/arabyhost/calc-domain-expiry)"
TIMEOUT = 12
AT_ONCE = 6
AT_ONE_REGISTRY = 2
PATIENCE = 10
STATES = (("redemption", "redemption"), ("pendingdelete", "deleted_soon"), ("clienthold", "held"), ("serverhold", "held"))


class Unreachable(Exception):
    pass


class Answer:
    """`expires` is a date or None; `note` is a key of texts.py, or empty when there is nothing to say."""

    def __init__(self, note="", expires=None, registrar="", domain=""):
        self.note, self.expires, self.registrar, self.domain = note, expires, registrar, domain


def secure():
    context = ssl.create_default_context()
    if sys.platform == "darwin" and os.path.exists("/etc/ssl/cert.pem"):
        # The Python inside LibreOffice for Mac brings no list of trusted certificates
        context.load_verify_locations("/etc/ssl/cert.pem")
    return context


class Registries:
    def __init__(self):
        self.servers, self.lines, self.lock, self.context = None, {}, threading.Lock(), None

    def get(self, address):
        """(status, body). A busy registry is asked once more, after the pause it asks for."""
        request = urllib.request.Request(address, headers={"User-Agent": AGENT, "Accept": "application/rdap+json, application/json"})
        self.context = self.context or secure()
        for again in (True, False):
            try:
                with urllib.request.urlopen(request, timeout=TIMEOUT, context=self.context if address.startswith("https:") else None) as reply:
                    return reply.status, json.loads(reply.read(3000000).decode("utf-8", "replace"))
            except urllib.error.HTTPError as error:
                error.close()
                if error.code in (429, 503) and again:
                    pause = error.headers.get("Retry-After") or ""
                    time.sleep(min(int(pause) if pause.isdecimal() else 3, PATIENCE))
                    continue
                return error.code, {}
            except (OSError, ValueError):
                # No connection, no certificate, or an answer that is not JSON
                raise Unreachable()

    def load(self):
        with self.lock:
            if self.servers is None:
                status, body = self.get(LIST)
                servers = {}
                for endings, addresses in ((row[0], row[1]) for row in body.get("services", []) if len(row) > 1):
                    best = next((address for address in addresses if address.startswith("https:")), addresses[0] if addresses else None)
                    for ending in endings if best else ():
                        servers[ending.lower()] = best.rstrip("/") + "/"
                if status != 200 or not servers:
                    raise Unreachable()
                self.servers = servers

    def ask(self, name):
        """`name` is the domain itself, or any name under it, in ASCII"""
        labels = name.split(".")
        server = self.servers.get(labels[-1])
        if server is None:
            return Answer("no_registry")
        with self.lock:
            line = self.lines.setdefault(server, threading.Semaphore(AT_ONE_REGISTRY))
        found = Answer("unknown")
        # shop.example.co.uk: first co.uk, which is nobody's domain, then example.co.uk. Some registries answer for co.uk
        # too, without a date, so an answer like that is only taken when no longer name has one.
        for take in range(2, min(len(labels), 4) + 1):
            domain = ".".join(labels[-take:])
            with line:
                status, body = self.get(server + "domain/" + domain)
            if status == 200 and body.get("objectClassName") == "domain":
                found = read(body, domain)
                if found.expires:
                    return found
            elif status == 429:
                return Answer("busy")
            elif status not in (200, 400, 404, 422):
                return Answer("unreachable")
        return found

    def ask_safely(self, name):
        try:
            return self.ask(name)
        except Unreachable:
            return Answer("unreachable")

    def ask_all(self, names, progress=lambda done: None):
        """{name: Answer}. `progress` is called in this thread, a few times a second."""
        self.load()
        with ThreadPoolExecutor(AT_ONCE) as workers:
            work = {name: workers.submit(self.ask_safely, name) for name in dict.fromkeys(names)}
            while True:
                done = sum(task.done() for task in work.values())
                progress(done)
                if done == len(work):
                    return {name: task.result() for name, task in work.items()}
                time.sleep(0.15)


def read(body, domain):
    expires = None
    for event in body.get("events") or ():
        if event.get("eventAction") == "expiration":
            day = re.match(r"(\d{4})-(\d\d)-(\d\d)", str(event.get("eventDate")))
            if day:
                expires = datetime.date(*map(int, day.groups()))
    states = {re.sub("[^a-z]", "", str(state).lower()) for state in body.get("status") or ()}
    note = next((note for word, note in STATES if any(word in state for state in states)), "")
    return Answer(note or ("" if expires else "unpublished"), expires, registrar(body), domain)


def registrar(body):
    for entity in body.get("entities") or ():
        if "registrar" in (entity.get("roles") or ()):
            for row in (entity.get("vcardArray") or (0, ()))[1]:
                if row[0] == "fn" and isinstance(row[3], str):
                    return row[3].strip()
    return ""
