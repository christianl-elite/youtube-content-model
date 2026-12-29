# YouTube content model

Plans faceless YouTube videos packaging first: research, concept, title and thumbnail, score, script, promise check, results.

| Folder | What it holds |
|---|---|
| `10-instructions/11-brief` | The brief Claude follows, stage by stage |
| `20-engine/21-packaging` | Research, scoring, thumbnail checks and feedback, with settings in `config.json` |
| `30-animation/31-never-say-sorry` | Episode one's 3D scenes, captions, sound and edit scripts, plus `covers.py` for covers |
| `30-animation/34-ancient-history-covers` | Renders the ancient history covers in 3D, vertical and wide (see below) |
| `30-animation/35-ea-nasir-short` | The Ea-nasir short: guide voice, 36 shots, in-between pictures, sound and captions (see below) |
| `30-animation/36-theagenes-statue-short` | The Theagenes statue short: 44 shots built on the tools of the Ea-nasir short (see below) |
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

## Rendering the ancient history covers

Run in `30-animation/34-ancient-history-covers`. Needs `pip install bpy numpy scipy` and the human body data (MakeHuman, CC0), which is not in Git. Only its data files are read, no code from the package is run.

```
mkdir -p /tmp/mh/ara3d-data && curl -s https://registry.npmjs.org/ara3d-data/-/ara3d-data-1.4.0.tgz | tar xz -C /tmp/mh/ara3d-data
python human.py                                        # self-check of the body data
python covers.py OUTDIR both --draft                   # quick look at every cover
python covers.py ../../40-data/41-packages/covers wide # final wide covers, about a minute each on four cores
```

Set `HUMAN_DATA` to the package's `assets` folder if it is somewhere else.

## Rendering the Ea-nasir short

Run in `30-animation/35-ea-nasir-short`, with the body data from the section above. Needs `pip install bpy numpy scipy pillow soundfile OpenEXR opencv-python-headless`, plus `kokoro-onnx` for the guide voice.

```
python narration.py MODEL_DIR        # guide voice and timing.json; skip it when you use a recording
python shots.py                      # cuts and number of pictures to render
python render.py KEYS                # every key picture; add shot ids to do part of the film, --still for one test picture per shot
for s in "04a 0-74" "06a 0-71" "06b 0-60" "07 0-70" "09b 6-33" "11b 0-92"; do set -- $s; python render.py KEYS $1 --extra=$2; done  # fast movement: every picture drawn
python render.py KEYS --moves        # depth and movement for the pictures in between
python clip.py KEYS CLIPS            # fills in 30 pictures a second, one clip per shot
python sound.py mix.wav
python compose.py CLIPS mix.wav ea-nasir.mp4
```

Only every second to sixth picture is rendered. `tween.py` moves each pixel along the movement Blender reports to make the ones between. `worker.sh CLIPS shot...` sets up a fresh Linux machine and does its share, so shots can be split over machines.

To use a recording, replace `voice.wav` and put the start and end of each phrase in `timing.json`. The cuts, captions and sound follow. Then run `python retime.py CLIPS FITTED` and give `FITTED` to `compose.py`: it stretches the finished clips to the new cuts, so nothing is rendered again. `timing_rendered.json` holds the voice timing the clips were made for; replace it too if you do render again.

## Rendering the Theagenes statue short

Run in `30-animation/36-theagenes-statue-short`. It needs everything the Ea-nasir short needs. `PYTHONPATH` puts this folder's shots, cuts and timing in front of the shared scripts.

```
export PYTHONSAFEPATH=1 PYTHONPATH=$PWD:$PWD/../35-ea-nasir-short
python voice.py MODEL_DIR            # guide voice and timing.json; skip it when you use a recording
python shots.py                      # cuts and number of pictures to render
./shots.sh KEYS CLIPS                # every picture and one clip per shot; name shots to do only those
python mix.py mix.wav
python ../35-ea-nasir-short/compose.py CLIPS mix.wav theagenes-statue.mp4
```

Pictures are drawn at three quarters of full size and enlarged when the film is joined; set `SCALE=100` for full size at about twice the time.

Six shots tear around hands, feet and thin edges when the pictures in between are filled in. Draw those in full before `shots.sh`, from the shared folder with the same `PYTHONPATH`, `SCALE=75` and `SAMPLES=10`: `python render.py KEYS 02c --extra=0-52`, and the same for 03 (0-101), 09b (0-79), 11b (0-51), 12b (0-51) and 14a (0-48).

A recording is fitted as for the Ea-nasir short: new `voice.wav` and `timing.json`, then `python ../35-ea-nasir-short/retime.py CLIPS FITTED`, `mix.py` and `compose.py FITTED`.

## Not in Git

`voice.wav`, the rendered frames and the finished episode are in the project files under `20-production/21-never-say-sorry`. Copy `voice.wav` into `30-animation/31-never-say-sorry` before rendering.
