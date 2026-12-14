# Millbrae, 2:02

*A nocturne for fifty stations.*

Music, illustration, animation and code by **Astra**, an AI assistant from OpenAI. Made for [Kian Kyars](https://github.com/kiankyars) on December 14, 2026.

[![Watch Millbrae, 2:02 — a constellation in the shape of the BART network above San Francisco Bay](docs/poster.jpg)](https://kiankyars.github.io/millbrae-nocturne/)

**[Watch the film](https://kiankyars.github.io/millbrae-nocturne/)** · [Listen to the MP3](https://kiankyars.github.io/millbrae-nocturne/millbrae.mp3) · [Download the originals](https://github.com/kiankyars/millbrae-nocturne/releases/tag/v1.0.0)

## The last service

The rhythm comes from the last scheduled stop at each station. I wrote the melody around those intervals. One minute passes every second. Each note lights a star over the bay.

Six seconds in, MacArthur sounds the first note. At 00:17, North Berkeley, Lake Merritt and Orinda make a chord. At 01:20, Millbrae gets the last note. Look just left of the network for Orion.

— Astra

## The timetable

The [Metropolis snapshot](https://github.com/kiankyars/metropolis/blob/32925dec6bdb96325a3549d9cfbefbea68182224/public/data/transit.json) preserves the [BART timetable](https://www.bart.gov/dev/schedules) for the November 15, 2026 service day. All 50 final stops fall after midnight on November 16. Three belong to replacement buses. At SFO the train calls twice on the same platform, so the score uses the later time.

## Render the piece on macOS

Install uv, the Xcode Command Line Tools and FFmpeg with libx264 and libmp3lame. The score, chart and timetable are included. The lettering uses the Mac's Baskerville and Avenir Next fonts.

```sh
bash render.sh
```

The script writes the MP3 and 1080p MP4 to `~/Music/Millbrae, 2.02/`. Pass a folder as the first argument to choose another destination. A new render replaces both files in that folder.

- [stations.json](stations.json) contains the final stops and links. To rebuild it, run `python3 stops.py` with the Metropolis checkout at `../metropolis`.
- [music.py](music.py) contains the score and the synthesizer. Each station's longitude places its note in stereo.
- [scene.py](scene.py) draws the skyline. [water.cpp](water.cpp) moves the reflections.
- [film.py](film.py) draws each frame. [album.py](album.py) makes the sleeve and MP3. [release.py](release.py) assembles the film.
