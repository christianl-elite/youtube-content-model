"""Guide narration from 44.03-zopyrus.txt: python narration.py MODEL_DIR writes voice.wav and timing.json. See 35-ea-nasir-short/narration.py."""
import importlib.util, pathlib, sys

HERE = pathlib.Path(__file__).parent
SCRIPT = HERE / "../../40-data/44-scripts/44.03-zopyrus.txt"
# caption phrases per script line; the number is the pause after the phrase, in seconds
LINES = [
    [("He told Babylon", 0), ("his king did this.", .4), ("He did it to himself.", .6)],
    [("His name was Zopyrus,", .15), ("a Persian noble.", .4), ("His king, Darius,", .12), ("had been outside Babylon", 0), ("for nineteen months.", .5)],
    [("The walls held.", .4), ("From the top,", .12), ("a man shouted down.", .4)],
    [("\"You will take our city...", .4), ("when mules give birth.\"", .7)],
    [("Then one of Zopyrus's mules", 0), ("gave birth.", .9)],
    [("He took it as a sign.", .45), ("He cut off his own nose", 0), ("and ears,", .2), ("shaved his head,", .2), ("and whipped himself.", .7)],
    [("Darius leapt", 0), ("from his throne.", .35), ("\"Who did this to you?\"", .6)],
    [("\"I did.\"", .9)],
    [("Then he walked", 0), ("to the gates of Babylon.", .4), ("\"My king did this,\"", .12), ("he said.", .3), ("\"Help me", 0), ("make him pay.\"", .55)],
    [("They gave him soldiers.", .5)],
    [("He led them out,", .15), ("and killed", 0), ("a thousand Persians.", .45), ("Then two thousand.", .45), ("Then four thousand.", .8)],
    [("Babylon made him", 0), ("commander of its army,", .15), ("and guardian", 0), ("of its walls.", .55)],
    [("What nobody inside knew...", .4), ("was that Darius", 0), ("had put those men there", 0), ("to die.", .7)],
    [("They carried only daggers.", .45), ("Zopyrus had asked for it.", .7)],
    [("Seven thousand", 0), ("of his own side...", .4), ("to buy", 0), ("one city's trust.", .7)],
    [("Then the whole Persian army", 0), ("attacked.", .4), ("Babylon ran", 0), ("to its walls.", .55)],
    [("And Zopyrus", 0), ("opened the gates.", 1.4)],
    [("Darius gave him the city", 0), ("for life.", .45), ("But he said", 0), ("he would rather have", 0), ("Zopyrus whole...", .4), ("than twenty more Babylons.", .8)],
    [("That is how", 0), ("Herodotus tells it.", .45), ("Babylon's own tablets", 0), ("name a different governor.", .5)],
    [("They never mention Zopyrus.", .7)],
    [("The man who fooled Babylon...", .5), ("may never have been there.", 1.6)],
]
SAY = {"Zopyrus": "zˈɒpɪɹəs", "Zopyrus's": "zˈɒpɪɹəsɪz", "Darius": "dəɹˈaɪəs", "Herodotus": "hɛɹˈɒdətəs"}

if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("guide", HERE.parent / "35-ea-nasir-short/narration.py"); guide = importlib.util.module_from_spec(spec); spec.loader.exec_module(guide)
    guide.speak(LINES, SAY, SCRIPT, pathlib.Path(sys.argv[1]), HERE)
