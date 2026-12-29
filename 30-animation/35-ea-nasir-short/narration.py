"""Guide narration from 44.01-ea-nasir.txt: python narration.py MODEL_DIR writes voice.wav and timing.json.

MODEL_DIR holds kokoro.onnx and voices-v1.0.bin (Kokoro 1.0, Apache 2.0). To use a recording instead, replace voice.wav
and put its phrase times in timing.json: every phrase is [line, text, start, end] in seconds.
"""
import json, pathlib, re, sys
import numpy as np, soundfile as sf

HERE = pathlib.Path(__file__).parent
SCRIPT = HERE / "../../40-data/44-scripts/44.01-ea-nasir.txt"
VOICE, SPEED, SR = "bm_george", 1.2, 24000
PACE = .8  # scales every pause
# caption phrases per script line; the number is the pause after the phrase, in seconds
LINES = [
    [("Around 1750 BC,", .12), ("a copper merchant", 0), ("insulted the wrong customer.", .45)],
    [("His name was Ea-nasir.", .3), ("He sold copper", 0), ("in the city of Ur,", .12), ("in what is now Iraq.", .4)],
    [("The customer was Nanni.", .3), ("He had been promised", 0), ("fine ingots.", .45)],
    [("His messenger was shown", 0), ("bad ones...", .4), ("and told this.", .45)],
    [("\"If you want to take them,", .1), ("take them.", .4), ("If you do not want", 0), ("to take them,", .12), ("go away!\"", .7)],
    [("So Nanni sent men", 0), ("for his money.", .3), ("They crossed", 0), ("enemy territory...", .4), ("and came back", 0), ("with nothing.", .6)],
    [("Now he had his anger", 0), ("pressed into wet clay.", .5)],
    [("\"What do you take me for,", .15), ("that you treat", 0), ("somebody like me", 0), ("with such contempt?\"", .7)],
    [("From now on,", .12), ("he would inspect", 0), ("every ingot himself,", .15), ("and reject", 0), ("what he did not like.", .45)],
    [("Whether he ever got", 0), ("his money back,", .15), ("nobody knows.", .7)],
    [("But more than", 0), ("thirty-six centuries later,", .15), ("archaeologists dug up", 0), ("a house in Ur,", .12), ("thought to be his.", .45)],
    [("The letter was still there.", .5), ("And it was not alone.", .5)],
    [("One man was still waiting", 0), ("for his copper.", .3), ("Another was tired", 0), ("of being sent bad copper.", .6)],
    [("But there is a line", 0), ("in Nanni's letter", 0), ("that most people skip.", .5)],
    [("It seems to say", 0), ("that he owed", 0), ("Ea-nasir silver.", .8)],
    [("So maybe Ea-nasir", 0), ("was a cheat.", .4), ("Or maybe he was a man", 0), ("who had not been paid.", .6)],
    [("We only have one side.", .35), ("His city is a ruin.", .35), ("His copper is gone.", .6)],
    [("What survived...", .5), ("was the complaint.", 1.6)],
]
SAY = {"Ea-nasir": "ˌeɪə nˈɑːsˌɪɹ", "Nanni": "nˈɑːni", "Nanni's": "nˈɑːniz", "1750": "sˈɛvəntiːn fˈɪfti", "BC": "bˌiːsˈiː"}


def expose(folder):
    """Adds the per-phoneme length output to the model by appending a graph output to the protobuf."""
    ld = lambda tag, b: bytes([tag, len(b)]) + b
    p = folder / "kokoro-timed.onnx"
    if not p.exists():
        p.write_bytes((folder / "kokoro.onnx").read_bytes() + ld(0x3A, ld(0x62, ld(0x0A, b"/encoder/Round_output_0"))))
    return p


def speak(lines, say, script, folder, here):
    """Reads the lines aloud and saves voice.wav and timing.json in here."""
    import onnxruntime as ort
    from kokoro_onnx.tokenizer import Tokenizer
    flat = lambda s: re.sub(r"\s+", " ", s).strip()
    assert flat(" ".join(p for l in lines for p, _ in l)) == flat(script.read_text()), "phrases differ from the script"
    net, tok = ort.InferenceSession(str(expose(folder)), providers=["CPUExecutionProvider"]), Tokenizer()
    style = np.load(folder / "voices-v1.0.bin")[VOICE]

    def word(w):
        bare = re.sub(r'[".,?!]', "", w)
        return say.get(bare) or tok.phonemize(bare, "en-gb").strip()
    out, timing, t = [], [], 0
    for i, line in enumerate(lines, 1):
        k = 0
        while k < len(line):  # speak up to the next pause in one breath, so the melody runs on
            e = next(j for j in range(k, len(line)) if line[j][1])
            chunk, ids, own = line[k:e + 1], [], []
            for n, (text, _) in enumerate(chunk):
                words = text.split()
                ph = " ".join(word(w) for w in words)
                end = words[-1].rstrip('"')
                ph += "…" if end.endswith("...") else end[-1] if end[-1] in ".,?!" else ""
                q = tok.tokenize((" " if n else "") + ph)
                ids += q; own += [n] * len(q)
            audio, frames = net.run(None, {"tokens": np.array([[0, *ids, 0]], np.int64), "style": np.array(style[len(ids)], "f4").reshape(1, 256), "speed": np.array([SPEED], "f4")})[:2]
            audio, frames = audio.ravel(), np.asarray(frames).ravel()
            edge = np.r_[0, np.cumsum(frames)] * len(audio) / frames.sum() / SR
            loud = np.where(np.convolve(np.abs(audio), np.ones(240) / 240, "same") > .008)[0]
            a, b = max(loud[0] - 400, 0), min(loud[-1] + 900, len(audio))
            for n, (text, _) in enumerate(chunk):
                s = edge[1 + own.index(n)] if n else a / SR
                f = edge[1 + own.index(n + 1)] if n + 1 < len(chunk) else b / SR
                timing.append([i, text, round(t + s - a / SR, 3), round(t + f - a / SR, 3)])
            clip = audio[a:b].copy(); clip[-400:] *= np.linspace(1, 0, 400)
            out += [clip, np.zeros(int(line[e][1] * PACE * SR))]; t += (len(clip) + len(out[-1])) / SR
            k = e + 1
    v = np.concatenate(out); v *= .11 / np.sqrt((v[np.abs(v) > .01] ** 2).mean())
    sf.write(here / "voice.wav", v, SR)
    (here / "timing.json").write_text(json.dumps(timing, ensure_ascii=False).replace("], [", "],\n ["))
    for r in timing: print(f"{r[0]:2d} {r[2]:6.2f} {r[3] - r[2]:.2f} {r[1]}")
    print("total", round(t, 2))


if __name__ == "__main__":
    speak(LINES, SAY, SCRIPT, pathlib.Path(sys.argv[1]), HERE)
