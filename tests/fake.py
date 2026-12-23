"""A registry on this computer, for the tests: it knows a few domains and answers like the real ones."""
import datetime
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DAY = datetime.timedelta(days=1)


def after(days):
    return datetime.date.today() + days * DAY


def domain(name, days=None, states=("client transfer prohibited",), registrar="Example Registrar, Inc."):
    events = [{"eventAction": "registration", "eventDate": "2020-01-01T00:00:00Z"}]
    if days is not None:
        events.append({"eventAction": "expiration", "eventDate": after(days).isoformat() + "T04:00:00Z"})
    return {"objectClassName": "domain", "ldhName": name, "status": list(states), "events": events,
            "entities": [{"roles": ["registrar"], "vcardArray": ["vcard", [["version", {}, "text", "4.0"], ["fn", {}, "text", registrar]]]}]}


KNOWN = {"fine.test": domain("fine.test", 200), "soon.test": domain("soon.test", 12), "held.test": domain("held.test", 90, ("client hold",)),
         "gone.test": domain("gone.test", -40, ("redemptionPeriod",)), "private.test": domain("private.test"), "co.test": domain("co.test"),
         "shop.co.test": domain("shop.co.test", 45), "xn--mgbh0fb.test": domain("xn--mgbh0fb.test", 300, registrar="ArabyHost")}


class Registry(BaseHTTPRequestHandler):
    seen, open_now, most, lock = [], 0, 0, threading.Lock()

    def do_GET(self):
        name = self.path.rsplit("/", 1)[-1]
        with Registry.lock:
            Registry.seen.append(name)
        if self.path == "/dns.json":
            here = "http://127.0.0.1:%d/" % self.server.server_port
            return self.answer(200, {"services": [[["test"], [here + "rdap"]], [["down"], ["http://127.0.0.1:9/"]], [["broken"], [here + "broken/"]]]})
        if name == "busy.test" and Registry.seen.count(name) == 1:
            return self.answer(429, {}, {"Retry-After": "1"})
        if name == "blocked.test":
            return self.answer(429, {}, {"Retry-After": "0"})
        if self.path.startswith("/broken/"):
            return self.answer(200, None)
        found = domain(name, 70) if name == "busy.test" else KNOWN.get(name)
        return self.answer(200 if found else 404, found or {"errorCode": 404})

    def answer(self, status, body, headers=()):
        data = b"<html>" if body is None else json.dumps(body).encode()
        self.send_response(status)
        for key, value in dict(headers).items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def start():
    """Gives the address of its list of registries"""
    server = ThreadingHTTPServer(("127.0.0.1", 0), Registry)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return "http://127.0.0.1:%d/dns.json" % server.server_port
