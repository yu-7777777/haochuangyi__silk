import asyncio
from dataclasses import dataclass
from pathlib import Path
import subprocess
import tempfile

import edge_tts
import imageio_ffmpeg


@dataclass
class Beat:
    text: str
    rate: str
    pitch: str
    rest: float


BEATS = (
    Beat("A gold thread snapped. She traced the stitches with her fingertip. A second bird came into view.", "-2%", "+2Hz", 0.68),
    Beat("Then the loom fell silent.", "-13%", "-8Hz", 0.72),
    Beat("The ring broke in two. Where was the blue bird?", "-7%", "-3Hz", 0.98),
    Beat("As the scans lined up, the birds met again.", "-3%", "+4Hz", 0.74),
    Beat("A thousand years on, the flowers still bloom on the silk.", "-7%", "+0Hz", 0.30),
)
VOICES = {
    "Libby": "en-GB-LibbyNeural",
    "Ryan": "en-GB-RyanNeural",
}
FOLDER = Path(__file__).resolve().parent


def ffmpeg(*args, cwd=None):
    subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
        check=True, cwd=cwd,
    )


async def synthesize(voice, beat, output):
    for attempt in range(3):
        try:
            await edge_tts.Communicate(beat.text, voice, rate=beat.rate, pitch=beat.pitch).save(str(output))
            return
        except Exception:
            if attempt == 2:
                raise
            await asyncio.sleep(2 * (attempt + 1))


async def audition(name, voice):
    with tempfile.TemporaryDirectory(dir=FOLDER) as directory:
        work = Path(directory)
        listing = []
        for index, beat in enumerate(BEATS):
            raw = work / f"raw-{index}.mp3"
            await synthesize(voice, beat, raw)
            segment = f"beat-{index}.wav"
            ffmpeg("-i", raw, "-af", f"apad=pad_dur={beat.rest}", "-ar", 48000, "-ac", 1, work / segment)
            listing.append(f"file '{segment}'")
        playlist = work / "beats.txt"
        playlist.write_text("\n".join(listing) + "\n", encoding="ascii")
        ffmpeg(
            "-f", "concat", "-safe", 0, "-i", playlist.name,
            "-af", "loudnorm=I=-18:TP=-2:LRA=9", "-ar", 48000, "-b:a", "160k",
            FOLDER / f"Silk-story-{name}.mp3", cwd=work,
        )
    print(f"Finished {name}", flush=True)


async def main():
    await asyncio.gather(*(audition(name, voice) for name, voice in VOICES.items()))


if __name__ == "__main__":
    asyncio.run(main())
