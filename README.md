# YouTube content model

Plans faceless YouTube videos packaging first: research, concept, title and thumbnail, score, script, promise check, results.

| Folder | What it holds |
|---|---|
| `10-instructions/11-brief` | The brief Claude follows, stage by stage |
| `20-engine/21-packaging` | Research, scoring, thumbnail checks and feedback, with settings in `config.json` |
| `30-animation/31-never-say-sorry` | Episode one's 3D scenes, captions, sound and edit scripts, plus `covers.py` for covers |
| `30-animation/34-ancient-history-covers` | Draws the ancient history covers: `node render_covers.js` (needs Playwright) |
| `40-data` | Packages, results, research snapshots and narration scripts |

## Commands

Run these in `20-engine/21-packaging`. They need Python 3.10+, `pillow`, `numpy` and, for research, `yt-dlp`. There are no paid services or keys.

```
python research.py scan ../../40-data/43-research/43.04-topic.json "phrase" --shorts
python packaging.py rank ../../40-data/41-packages/41.01-never-say-sorry.json
python packaging.py select ../../40-data/41-packages/41.01-never-say-sorry.json
python packaging.py promise ../../40-data/41-packages/41.01-never-say-sorry.json crushed-hat
python feedback.py report
python -m unittest
```

## Not in Git

`voice.wav`, the rendered frames and the finished episode are in the project files under `20-production/21-never-say-sorry`. Copy `voice.wav` into `30-animation/31-never-say-sorry` before rendering.
