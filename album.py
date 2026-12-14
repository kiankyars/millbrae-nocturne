import subprocess as sp

from PIL import Image as I

from film import bay, bg, chart_layer, phrase, stamp
from release import metadata, safe
from stops import dest, work

# A square sleeve. Keep all of the constellation in view.
cover = bg.copy()
bay(cover, 46)
chart_layer(cover, 88)
cover = cover.crop((392, 0, 1472, 1080))
stamp(cover, phrase("Millbrae, 2:02", 94, "fff4d9", "italic"), 540, 927)
stamp(cover, phrase("A NOCTURNE FOR FIFTY STATIONS", 16, "e9dcbb", "sans", 4), 540, 1020)
cover.save(work / "cover.jpg", quality=97, subsampling=0)
cover.resize((650, 650), I.Resampling.LANCZOS).save(work / "album.jpg", quality=97)
sp.run(
    [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(work / "music.wav"),
        "-i",
        str(work / "cover.jpg"),
        "-map",
        "0:a",
        "-map",
        "1:v",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "320k",
        "-c:v",
        "copy",
        "-disposition:v",
        "attached_pic",
        "-id3v2_version",
        "3",
        *metadata,
        "-metadata:s:v",
        "title=Album cover",
        "-metadata:s:v",
        "comment=Cover (front)",
        str(dest / (safe + ".mp3")),
    ],
    check=True,
)
