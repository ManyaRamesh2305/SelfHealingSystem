from healer import Healer, RESTART_DELAY, START_GRACE

class FakeProc:
    def __init__(self): self.dead = False
    def poll(self): return 1 if self.dead else None
    def kill(self): self.dead = True
    def wait(self): pass

def make(tmp_path, healthy=lambda n, p: True):
    h = Healer(start=lambda n, p: FakeProc(), check=healthy, log_file=tmp_path / "i.log")
    h.launch()
    h.tick(100)
    return h

def state(h): return h.services["payment"]["status"]

def test_services_start_up(tmp_path):
    assert state(make(tmp_path)) == "UP"

def test_crash_is_detected_and_healed(tmp_path):
    h = make(tmp_path)
    h.kill("payment")
    h.tick(101)
    assert state(h) == "DOWN"
    h.tick(101 + RESTART_DELAY)
    assert state(h) == "RESTARTING"
    h.tick(102 + RESTART_DELAY)
    assert state(h) == "UP"
    assert h.services["payment"]["restarts"] == 1
    assert "recovered" in (tmp_path / "i.log").read_text()

def test_hung_service_is_detected(tmp_path):
    ok = [True]
    h = make(tmp_path, lambda n, p: ok[0])
    ok[0] = False
    h.tick(101)
    assert state(h) == "DOWN"

def test_failed_restart_is_retried(tmp_path):
    ok = [True]
    h = make(tmp_path, lambda n, p: ok[0])
    ok[0] = False
    h.tick(101)
    h.tick(101 + RESTART_DELAY)
    h.tick(101 + RESTART_DELAY + START_GRACE)
    assert state(h) == "DOWN"

def test_unknown_service_cannot_be_killed(tmp_path):
    assert make(tmp_path).kill("nope") is False
