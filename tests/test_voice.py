import json
import queue
from http.client import HTTPConnection

import pytest

from braille_reader.app import App
from braille_reader.display import MockDisplay
from braille_reader.sources import FixedTextSource
from braille_reader.voice import VoicePanel


@pytest.fixture
def panel():
    p = VoicePanel(queue.Queue(), 0)
    try:
        yield p
    finally:
        p.close()


def request(panel, path, method="GET", **headers):
    c = HTTPConnection(*panel.server.server_address, timeout=3)
    try:
        c.request(method, path, headers={"X-Panel": "1", **headers})
        r = c.getresponse()
        return r.status, r.read()
    finally:
        c.close()


def test_commands_and_hardware(panel):
    app = App(MockDisplay(), FixedTextSource("가나다"), panel.events)
    app.voice = panel
    assert request(panel, "/")[0] == 200

    def command(name):
        assert request(panel, "/" + name, "POST")[0] == 200
        app.handle(panel.events.get_nowait())
        return json.loads(request(panel, "/state")[1])

    assert command("capture")["char"] == "가"
    assert command("next")["char"] == "나"
    assert command("prev")["char"] == "가"
    assert command("auto_start")["auto"]
    app.handle("next")
    assert app.auto and app.nav.index == 0
    assert command("next")["index"] == 2
    assert not app.auto
    assert command("repeat")["char"] == "나"
    assert command("reset")["index"] == 1
    command("auto_start")
    app.auto_step()
    assert panel.state["char"] == "나"
    assert not command("auto_stop")["auto"]
    assert not command("auto_stop")["auto"]


def test_local_only(panel):
    assert panel.server.server_address[0] == "127.0.0.1"
    assert request(panel, "/quit", "POST")[0] == 400
    assert request(panel, "/capture", "POST", Origin="https://example.org")[0] == 403
    assert request(panel, "/state", Host="example.org")[0] == 403
    assert request(panel, "/capture", "POST", **{"X-Panel": ""})[0] == 403
    assert panel.events.empty()


def test_multiple_cells(panel):
    app = App(MockDisplay(), FixedTextSource("한 2"), panel.events)
    app.voice = panel
    app.handle("capture")
    assert panel.state["char"] == "한"
    app.handle("next")
    assert panel.state["char"] == "한"
    app.handle("next")
    assert panel.state["char"] == " "
    app.handle("next")
    assert panel.state["char"] == "2"

def test_typed_document(panel):
    app = App(MockDisplay(), FixedTextSource("가나다"), panel.events)
    app.voice = panel
    def submit(text):
        conn = HTTPConnection(*panel.server.server_address, timeout=3)
        try:
            conn.request("POST", "/text", text.encode(), {"X-Panel": "1"})
            return conn.getresponse().status
        finally:
            conn.close()
    assert submit(" ") == submit("가" * 301) == 400
    assert submit("나무") == 200
    app.handle(panel.events.get_nowait())
    assert panel.state["document"] == "나무"
    assert panel.state["char"] == "나"
    assert panel.state["dots"] == [1, 4]
    app.handle("next")
    assert panel.state["char"] == "무"
    app.handle("capture")
    assert panel.state["version"] == 2
    assert panel.state["document"] == "가나다"
    assert panel.state["char"] == "가"

def test_school_buttons_and_release(panel):
    app = App(MockDisplay(), FixedTextSource("가나다"), panel.events)
    app.voice = panel
    masks = []
    app.display.show = masks.append
    def sync(mask):
        code, result = request(panel, "/sync/lesson/" + str(mask), "POST")
        assert code == 200
        return json.loads(result)
    assert request(panel, "/sync/lesson/64", "POST")[0] == 400
    assert sync(43) == []
    app.handle(panel.events.get_nowait())
    assert masks == [43]
    assert request(panel, "/sync/other/1", "POST")[0] == 409
    app.handle("next")
    app.handle("prev")
    assert sync(43) == ["next", "prev"]
    assert panel.events.empty()
    sync("off")
    app.handle(panel.events.get_nowait())
    app.handle("capture")
    assert panel.state["char"] == "가"
    sync(2)
    app.handle(panel.events.get_nowait())
    panel.until = 0
    app.handle("next")
    assert panel.state["char"] == "나"


def test_web_capture_while_lesson_still_owns_buttons(panel):
    app = App(MockDisplay(), FixedTextSource("가나다"), panel.events)
    app.voice = panel
    panel.sync("lesson", 1)
    app.handle(panel.events.get_nowait())
    app.handle("capture")
    assert panel.sync("lesson", 1) == ["capture"]
    assert request(panel, "/capture", "POST")[0] == 200
    app.handle(panel.events.get_nowait())
    assert panel.state["document"] == "가나다"
    assert panel.sync("lesson", 1) == []


def test_button_four_gpio(monkeypatch):
    import sys
    from types import SimpleNamespace
    from braille_reader.controls import GpioControls

    buttons = {}
    def button(pin, **kwargs):
        buttons[pin] = SimpleNamespace(**kwargs)
        return buttons[pin]

    monkeypatch.setitem(sys.modules, "gpiozero", SimpleNamespace(Button=button))
    events = queue.Queue()
    GpioControls(events)
    guide = buttons[23]
    guide.when_pressed()
    guide.when_released()
    assert events.get_nowait() == "describe"
    guide.when_pressed()
    guide.when_held()
    guide.when_released()
    assert events.get_nowait() == "help"
    assert events.empty()


@pytest.mark.parametrize("key", ["describe", "help"])
def test_button_four_preserves_position(panel, key):
    app = App(MockDisplay(), FixedTextSource("가나다"), panel.events)
    app.voice = panel
    app.handle(key)
    assert panel.state["guide"] == key and not panel.state["count"]
    app.handle("capture")
    app.handle("next")
    app.handle("auto_start")
    app.handle(key)
    assert not app.auto
    assert panel.state["index"] == 2 and panel.state["guide"] == key
    app.handle("next")
    assert panel.state["index"] == 3 and panel.state["guide"] is None
    panel.sync("lesson", 1)
    app.handle(key)
    assert panel.sync("lesson", 1) == [key]
    assert panel.sync("lesson", 1) == []


def test_finished_book_keeps_text_and_replays_last_cell(panel):
    app = App(MockDisplay(), FixedTextSource("가나"), panel.events)
    app.voice = panel
    app.handle("capture")
    app.handle("next")
    app.auto_step()
    assert panel.state["finished"] and panel.state["dots"] == []
    assert panel.state["document"] == "가나" and panel.state["index"] == 2
    app.handle("describe")
    assert not panel.state["finished"] and panel.state["dots"] == [1, 4]
    app.auto_step()
    app.handle("auto_start")
    assert panel.state["auto"] and panel.state["index"] == 1
