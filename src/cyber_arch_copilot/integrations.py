"""Abstract delivery interface. Concrete chat/ticketing systems are meant to be thin
subclasses that map `payload` to their own schema; only a generic JSON webhook is shipped."""
import json
import os
import urllib.request


class Notifier:
    def send(self, title, body, payload=None):
        raise NotImplementedError


class StdoutNotifier(Notifier):
    def send(self, title, body, payload=None):
        print("== %s ==\n%s" % (title, body))


class WebhookNotifier(Notifier):
    """POST {"title","text","data"} as JSON to the URL in WEBHOOK_URL."""

    def __init__(self, url=None, timeout=15):
        self.url = url or os.environ.get("WEBHOOK_URL", "")
        self.timeout = timeout

    def send(self, title, body, payload=None):
        if not self.url:
            raise RuntimeError("WEBHOOK_URL not set")
        data = json.dumps({"title": title, "text": body, "data": payload or {}}).encode()
        req = urllib.request.Request(self.url, data=data, method="POST",
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return r.status
