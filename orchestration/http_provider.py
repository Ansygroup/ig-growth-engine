import json
import os
import urllib.request
import urllib.error
from datetime import datetime
from typing import Dict, Any

class HttpHookProvider:
    def __init__(self, host: str = None, port: int = None):
        self.host = host or os.getenv("ORCHESTRATOR_HOST", "127.0.0.1")
        self.port = port or int(os.getenv("ORCHESTRATOR_PORT", "8000"))
        self.base_url = f"http://{self.host}:{self.port}"

    def send_event(self, event_type: str, payload: Dict[str, Any] = None):
        """
        Send an event to the orchestrator via HTTP POST.
        """
        if payload is None:
            payload = {}
        event = {
            "type": event_type,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "payload": payload
        }
        data = json.dumps(event).encode('utf-8')
        req = urllib.request.Request(
            f"{self.base_url}/events",
            data=data,
            headers={'Content-Type': 'application/json'}
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                response.read()  # we don't need the response body
        except urllib.error.URLError as e:
            # In a production system, we might want to retry or log to a file
            # For now, we just print and continue so the main job doesn't fail
            print(f"Warning: Failed to send event to orchestrator: {e}")
        except Exception as e:
            print(f"Unexpected error sending event: {e}")

# Singleton instance for ease of use
hook_provider = HttpHookProvider()