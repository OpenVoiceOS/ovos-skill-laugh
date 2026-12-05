"""random_laugh keeps working when it is asked for more than once in one boot.

Regression test for #142. The scheduled laugh event and random_laugh.intent
must not share a bus topic: cancel_scheduled_event removes every handler on
its topic, so a shared name removed the intent handler and the next
random_laugh request hung until the dispatcher's 300s handler timeout.
"""
import pytest
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovoscope import CaptureSession, get_minicroft

SKILL_ID = "ovos-skill-laugh.openvoiceos"
LANG = "en-US"
INTENT_PIPELINE = [
    "ovos-padatious-pipeline-plugin-high",
    "ovos-padacioso-pipeline-plugin-high",
]
RANDOM_LAUGH = "random laugh"
STOP_LAUGHING = "stop the random laughing"
# A hung handler never emits handler.start; a working one does so in well under a second.
CAPTURE_TIMEOUT = 15


@pytest.fixture()
def minicroft():
    croft = get_minicroft([SKILL_ID], lang=LANG)
    yield croft
    croft.stop()


def _handler_started(minicroft, text):
    session = Session("test-session")
    session.lang = LANG
    session.pipeline = INTENT_PIPELINE
    utterance = Message(
        "recognizer_loop:utterance",
        {"utterances": [text], "lang": LANG},
        {"session": session.serialize(), "source": "A", "destination": "B"},
    )
    capture = CaptureSession(minicroft)
    capture.capture(utterance, timeout=CAPTURE_TIMEOUT)
    return "mycroft.skill.handler.start" in [m.msg_type for m in capture.finish()]


@pytest.mark.parametrize(
    "sequence",
    [
        [RANDOM_LAUGH, STOP_LAUGHING, RANDOM_LAUGH],
        [RANDOM_LAUGH, RANDOM_LAUGH],
    ],
    ids=["after-stop", "back-to-back"],
)
def test_every_random_laugh_request_reaches_its_handler(minicroft, sequence):
    for step, text in enumerate(sequence, start=1):
        assert _handler_started(minicroft, text), f"step {step} ({text!r}) never started a handler"
