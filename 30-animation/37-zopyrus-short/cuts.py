"""When each shot starts: the caption phrase it begins on. Times come from timing.json, so a new voice re-times the film."""
import json, pathlib

STARTS = [
    ("01a", "He told Babylon"), ("01b", "He did it to himself."), ("02a", "His name was Zopyrus,"), ("02b", "His king, Darius,"),
    ("02c", "had been outside Babylon"), ("03a", "The walls held."), ("03b", "From the top,"), ("04a", "\"You will take our city..."),
    ("04b", "when mules give birth.\""), ("05a", "Then one of Zopyrus's mules"), ("05b", "gave birth."), ("06a", "He took it as a sign."),
    ("06b", "He cut off his own nose"), ("06c", "shaved his head,"), ("06d", "and whipped himself."), ("07a", "Darius leapt"),
    ("07b", "\"Who did this to you?\""), ("08", "\"I did.\""), ("09a", "Then he walked"), ("09b", "\"My king did this,\""),
    ("09c", "\"Help me"), ("10", "They gave him soldiers."), ("11a", "He led them out,"), ("11b", "a thousand Persians."),
    ("11c", "Then two thousand."), ("11d", "Then four thousand."), ("12a", "Babylon made him"), ("12b", "and guardian"),
    ("13a", "What nobody inside knew..."), ("13b", "was that Darius"), ("14a", "They carried only daggers."), ("14b", "Zopyrus had asked for it."),
    ("15a", "Seven thousand"), ("15b", "to buy"), ("16a", "Then the whole Persian army"), ("16b", "Babylon ran"),
    ("17", "And Zopyrus"), ("18a", "Darius gave him the city"), ("18b", "But he said"), ("18c", "Zopyrus whole..."),
    ("18d", "than twenty more Babylons."), ("19a", "That is how"), ("19b", "Babylon's own tablets"), ("20", "They never mention Zopyrus."),
    ("21a", "The man who fooled Babylon..."), ("21b", "may never have been there."),
]
TIMING = json.loads((pathlib.Path(__file__).parent / "timing.json").read_text())
LAST = round((TIMING[-1][3] + .45) * 30)  # the picture cuts to black here
END = LAST + 66  # after a beat of black, the channel name


def cuts():
    """[(shot, first video frame, end frame)] at 30 frames a second"""
    at = {p[1]: p[2] for p in TIMING}
    first = [round(max(at[p] - .07, 0) * 30) for _, p in STARTS] + [LAST]
    return [(s, a, b) for (s, _), a, b in zip(STARTS, first, first[1:])]
