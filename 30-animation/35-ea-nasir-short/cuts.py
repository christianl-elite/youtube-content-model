"""When each shot starts: the caption phrase it begins on. Times come from timing.json, so a new voice re-times the film."""
import json, pathlib

STARTS = [
    ("01a", "Around 1750 BC,"), ("01b", "insulted the wrong customer."), ("02a", "His name was Ea-nasir."), ("02b", "He sold copper"),
    ("02c", "in the city of Ur,"), ("03a", "The customer was Nanni."), ("03b", "He had been promised"), ("04a", "His messenger was shown"),
    ("04b", "and told this."), ("05a", "\"If you want to take them,"), ("05b", "If you do not want"), ("05c", "go away!\""),
    ("06a", "So Nanni sent men"), ("06b", "They crossed"), ("06c", "and came back"), ("07", "Now he had his anger"),
    ("08a", "\"What do you take me for,"), ("08b", "somebody like me"), ("09a", "From now on,"), ("09b", "and reject"),
    ("10a", "Whether he ever got"), ("10b", "nobody knows."), ("11a", "But more than"), ("11b", "archaeologists dug up"),
    ("12a", "The letter was still there."), ("12b", "And it was not alone."), ("13a", "One man was still waiting"), ("13b", "Another was tired"),
    ("14", "But there is a line"), ("15", "It seems to say"), ("16a", "So maybe Ea-nasir"), ("16b", "Or maybe he was a man"),
    ("17a", "We only have one side."), ("17b", "His city is a ruin."), ("17c", "His copper is gone."), ("18", "What survived..."),
]
TIMING = json.loads((pathlib.Path(__file__).parent / "timing.json").read_text())
LAST = round((TIMING[-1][3] + .45) * 30)  # the picture cuts to black here
END = LAST + 66  # after a beat of black, the channel name


def cuts():
    """[(shot, first video frame, end frame)] at 30 frames a second"""
    at = {p[1]: p[2] for p in TIMING}
    first = [round(max(at[p] - .07, 0) * 30) for _, p in STARTS] + [LAST]
    return [(s, a, b) for (s, _), a, b in zip(STARTS, first, first[1:])]
