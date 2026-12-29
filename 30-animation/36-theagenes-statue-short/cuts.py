"""When each shot starts: the caption phrase it begins on. Times come from timing.json, so a new voice re-times the film."""
import json, pathlib

STARTS = [
    ("01a", "This exile"), ("01b", "His crime was murder."), ("02a", "In life he was"), ("02b", "a fighter said to have won"), ("02c", "fourteen hundred crowns."),
    ("03", "When he died,"), ("04a", "But one man"), ("04b", "and was not finished."), ("05a", "Every night,"), ("05b", "and whipped it."),
    ("06a", "Until the night"), ("06b", "and killed him."), ("07a", "His sons took"), ("07b", "The charge was murder."), ("08a", "The city followed"),
    ("08b", "Even a lifeless thing"), ("08c", "could be banished"), ("09a", "So they took"), ("09b", "and dropped him"), ("10", "Then the harvests failed."),
    ("11a", "Starving,"), ("11b", "at Delphi what to do."), ("11c", "Take back your exiles."), ("12a", "So they did."), ("12b", "The banished came home."),
    ("13", "And still,"), ("14a", "They went back to Delphi."), ("14b", "We obeyed, they said."), ("14c", "Why are the gods"), ("15a", "The priestess answered."),
    ("15b", "\"You have forgotten"), ("16", "Nobody knew"), ("17a", "Then some fishermen"), ("17b", "and he was in it."), ("18a", "They stood him back"),
    ("18b", "and sacrificed to him"), ("19a", "The story was written down"), ("19b", "after his victories."), ("19c", "Nobody can prove the trial."), ("20a", "But in Thasos,"),
    ("20b", "archaeologists found"), ("20c", "and near it, a stone box"), ("21a", "Four centuries"), ("21b", "people were still"),
]
HERE = pathlib.Path(__file__).parent
TIMING = json.loads((HERE / "timing.json").read_text())
RENDERED = json.loads((HERE / "timing_rendered.json").read_text())  # the voice timing the pictures were rendered for
last = lambda timing: round((timing[-1][3] + .45) * 30)
LAST = last(TIMING)  # the picture cuts to black here
END = LAST + 66  # after a beat of black, the channel name


def cuts(timing=TIMING):
    """[(shot, first video frame, end frame)] at 30 frames a second"""
    at = {p[1]: p[2] for p in timing}
    first = [round(max(at[p] - .07, 0) * 30) for _, p in STARTS] + [last(timing)]
    return [(s, a, b) for (s, _), a, b in zip(STARTS, first, first[1:])]


KEEP = {}  # shots whose first frames keep their speed when a new voice stretches them; read by retime.py
rendered_length = {s: b - a for s, a, b in cuts(RENDERED)}
pace = {s: (b - a) / rendered_length[s] for s, a, b in cuts()}  # above 1: slower than rendered
