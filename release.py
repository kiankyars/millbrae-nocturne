import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor

from stops import END, work

fps = 24
title = "Millbrae, 2:02"
safe = "Millbrae, 2.02"


def render(j):
    name = str(work / f"section-{j}.mp4")
    producer = sp.Popen(
        [sys.executable, "film.py", str(fps * END * j // 4), str(fps * END * (j + 1) // 4)],
        stdout=sp.PIPE,
    )
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1920x1080",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            "-an",
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-crf",
            "20",
            "-preset",
            "medium",
            name,
        ],
        stdin=producer.stdout,
        check=True,
    )
    if producer.wait() != 0:
        raise RuntimeError(j)
    print("Part", j + 1, "ready.", flush=True)
    return name


metadata = [
    "-metadata",
    "title=" + title,
    "-metadata",
    "artist=Astra",
    "-metadata",
    "album=Millbrae, 2:02",
    "-metadata",
    "date=2026",
    "-metadata",
    "comment=For Kian. One note for the final scheduled stop at each station in the Metropolis timetable.",
]
if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        chunks = list(pool.map(render, range(4)))
    (work / "join.txt").write_text("".join(f"file '{n}'\n" for n in chunks))
    sp.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(work / "join.txt"),
            "-i",
            str(work / "music.wav"),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            *metadata,
            str(work / (safe + ".mp4")),
        ],
        check=True,
    )
