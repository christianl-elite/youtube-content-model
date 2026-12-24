"""Shared loading and text helpers."""
import json, pathlib, re

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
STOP = set("a an the of to in on at for and or is it i my your you we our this that with vs v who what how why".split())


def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def config():
    return load(HERE / "config.json")


def words(text):
    return set(re.findall(r"[^\W_]+", text.lower().replace("'", "").replace("’", ""))) - STOP


def similarity(a, b):
    a, b = words(a), words(b)
    return len(a & b) / len(a | b) if a | b else 0
