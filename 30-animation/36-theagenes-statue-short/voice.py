"""Guide narration from 44.02-theagenes-statue.txt: python voice.py MODEL_DIR writes voice.wav and timing.json."""
import pathlib, sys
from narration import speak

HERE = pathlib.Path(__file__).parent
# caption phrases per script line; the number is the pause after the phrase, in seconds
LINES = [
    [("This exile", 0), ("was made of bronze.", .35), ("His crime was murder.", .6)],
    [("In life he was", 0), ("Theagenes of Thasos,", .15), ("a fighter said to have won", 0), ("fourteen hundred crowns.", .45)],
    [("When he died,", .12), ("a statue of him", 0), ("stood in his city.", .45)],
    [("But one man", 0), ("had hated him alive...", .4), ("and was not finished.", .5)],
    [("Every night,", .15), ("he came to the statue", 0), ("and whipped it.", .55)],
    [("Until the night", 0), ("it fell on him,", .35), ("and killed him.", .75)],
    [("His sons took", 0), ("the statue to court.", .35), ("The charge was murder.", .6)],
    [("The city followed", 0), ("the laws of Draco.", .35), ("Even a lifeless thing", 0), ("could be banished", 0), ("for killing a man.", .5)],
    [("So they took", 0), ("their champion out...", .4), ("and dropped him", 0), ("to the bottom of the sea.", .8)],
    [("Then the harvests failed.", .5)],
    [("Starving,", .15), ("they asked the oracle", 0), ("at Delphi what to do.", .4), ("Take back your exiles.", .55)],
    [("So they did.", .3), ("The banished came home.", .5)],
    [("And still,", .25), ("nothing grew.", .6)],
    [("They went back to Delphi.", .35), ("We obeyed, they said.", .3), ("Why are the gods", 0), ("still angry?", .5)],
    [("The priestess answered.", .5), ("\"You have forgotten", 0), ("your great Theagenes.\"", .9)],
    [("Nobody knew", 0), ("how to bring him up.", .5)],
    [("Then some fishermen", 0), ("pulled in their net...", .5), ("and he was in it.", .7)],
    [("They stood him back", 0), ("in his old place,", .15), ("and sacrificed to him", 0), ("as a god.", .7)],
    [("The story was written down", 0), ("about six hundred years", 0), ("after his victories.", .4), ("Nobody can prove the trial.", .55)],
    [("But in Thasos,", .12), ("archaeologists found", 0), ("his altar...", .35), ("and near it, a stone box", 0), ("for offerings.", .6)],
    [("Four centuries", 0), ("after his last crown,", .2), ("people were still", 0), ("paying him.", 1.6)],
]
SAY = {"Theagenes": "θiːˈædʒənˌiːz", "Thasos": "θˈeɪsɒs", "Draco": "dɹˈeɪkəʊ", "Delphi": "dˈɛlfaɪ"}

if __name__ == "__main__":
    speak(LINES, SAY, HERE / "../../40-data/44-scripts/44.02-theagenes-statue.txt", pathlib.Path(sys.argv[1]), HERE)
