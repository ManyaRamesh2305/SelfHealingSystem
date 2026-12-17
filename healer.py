"""Watches the services and restarts any that stop responding."""
import http.client, json, subprocess, sys, threading, time
from datetime import datetime
from pathlib import Path

SERVICES = {"payment": 5101, "login": 5102, "inventory": 5103}
RESTART_DELAY = 4   # seconds a service stays down, so you can see it
START_GRACE = 5     # seconds allowed for a restart before retrying
BASE = Path(__file__).parent
LOG = BASE / "logs" / "incidents.log"

def start_process(name, port):
    return subprocess.Popen([sys.executable, str(BASE / "service.py"), name, str(port)])

def is_healthy(name, port):
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
        conn.request("GET", "/health")
        data = json.loads(conn.getresponse().read())
        conn.close()
        return data["service"] == name
    except (OSError, ValueError, KeyError, http.client.HTTPException):
        return False

class Healer:
    def __init__(self, start=start_process, check=is_healthy, log_file=LOG):
        self.start, self.check, self.log_file = start, check, Path(log_file)
        self.lock = threading.Lock()
        self.events = []
        self.services = {}

    def launch(self):
        now = time.time()
        for name, port in SERVICES.items():
            self.services[name] = {"port": port, "proc": self.start(name, port),
                                   "status": "STARTING", "since": now,
                                   "down_at": None, "restarts": 0}

    def log(self, level, message):
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S} - {level} - {message}"
        self.events = ([line] + self.events)[:30]
        self.log_file.parent.mkdir(exist_ok=True)
        with self.log_file.open("a", encoding="utf-8") as f:
            f.write(line + "\n")

    def tick(self, now=None):
        now = now or time.time()
        with self.lock:
            for name, s in self.services.items():
                alive = s["proc"].poll() is None
                if alive and self.check(name, s["port"]):
                    if s["down_at"]:
                        self.log("INFO", f"{name} recovered automatically in {now - s['down_at']:.1f}s")
                    s.update(status="UP", down_at=None)
                elif s["status"] == "UP":
                    cause = "it is not answering health checks" if alive else "its process stopped"
                    s.update(status="DOWN", since=now, down_at=now)
                    self.log("CRITICAL", f"{name} is down because {cause}")
                elif s["status"] == "DOWN" and now - s["since"] >= RESTART_DELAY:
                    self.stop(s)
                    s.update(proc=self.start(name, s["port"]), status="RESTARTING", since=now)
                    s["restarts"] += 1
                    self.log("WARNING", f"Restarting {name}")
                elif s["status"] in ("STARTING", "RESTARTING") and now - s["since"] >= START_GRACE:
                    s.update(status="DOWN", since=now, down_at=s["down_at"] or now)
                    self.log("ERROR", f"{name} did not start, will retry")

    def stop(self, s):
        if s["proc"].poll() is None:
            s["proc"].kill()
        s["proc"].wait()

    def kill(self, name):
        with self.lock:
            if name not in self.services:
                return False
            self.stop(self.services[name])
            return True

    def status(self):
        with self.lock:
            return {"services": [{"name": n, "port": s["port"], "status": s["status"],
                                  "restarts": s["restarts"]} for n, s in self.services.items()],
                    "events": list(self.events)}

    def run(self):
        while True:
            self.tick()
            time.sleep(1)

    def shutdown(self):
        for s in self.services.values():
            self.stop(s)
