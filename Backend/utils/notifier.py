
import requests
import json
import logging

class Notifier:
    def __init__(self, webhook_urls=None):
        self.webhook_urls = webhook_urls or []

    def notify(self, message: str, detail: dict = None):
        payload = {
            "text": f"[ERROR] {message}",
            "attachments": [
                {"text": json.dumps(detail, indent=2)} if detail else {}
            ]
        }

        for url in self.webhook_urls:
            try:
                requests.post(url, json=payload, timeout=3)
            except Exception as e:
                logging.error(f"Failed to send webhook: {e}")