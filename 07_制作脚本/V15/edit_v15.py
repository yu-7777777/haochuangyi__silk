import argparse
from pathlib import Path
import subprocess
import tempfile

from imageio_ffmpeg import get_ffmpeg_exe

FFMPEG = get_ffmpeg_exe()
FPS = 24
# Times are V14 source frame numbers. The 25-frame shuttle insert is omitted.
SECTIONS = [
    (0, 1056, 1.0),          # opening through the encounter with the gold bird
    (1056, 1200, 1.15),      # Chang'an city gate
    (1200, 2712, 1.0),       # desert, trade and the two weavers
    (2712, 2856, 1.20),      # sea voyage
    (2856, 2988, 1.15),      # silk map
    (3013, 3072, 1.0),       # deserted loom and its narration
    (3072, 3216, 1.20),      # silk losing its colour
    (3216, 3336, 1.15),      # the broken ring
    (3336, 3648, 1.0),       # Shen Zhi holds the threads and returns to the lab
    (3648, 3792, 1.15),      # incoming photo and fragment
    (3792, 3936, 1.0),
    (3936, 4080, 1.15),      # train and birds
    (4080, 4680, 1.0),       # reunion and closing title
]


def ffmpeg(*args, cwd=None):
    subprocess.run(
        [FFMPEG, '-hide_banner', '-nostdin', '-loglevel', 'error', '-y', *map(str, args)],
        check=True, cwd=cwd,
    )


def render(source, destination, sections):
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        scratch = Path(tmp)
        listing = []
        for index, (start, end, speed) in enumerate(sections):
            print(f'Section {index + 1}/{len(sections)}', flush=True)
            video_duration = round((end - start) / speed) / FPS
            frame_count = round(video_duration * FPS)
            # Align each audio segment to the video frame count.
            out = scratch / f'part-{index:02}.mp4'
            # The input starts at a frame boundary. Read slightly past the requested
            # end for atempo, then cap both streams at the intended output duration.
            duration = (end - start) / FPS
            video = f'setpts=(PTS-STARTPTS)/{speed},fps={FPS}'
            audio = (
                f'aresample=48000,atempo={speed},'

                f'afade=t=in:d=0.012,afade=t=out:st={max(0,video_duration-0.012):.9f}:d=0.012'
            )
            ffmpeg(
                '-ss', f'{start/FPS:.9f}', '-threads', 4, '-i', source,
                '-t', f'{video_duration:.9f}',
                '-map', '0:v:0', '-map', '0:a:0', '-vf', video, '-af', audio,
                '-filter_threads', 3,
                '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', 18, '-threads:v', 6,
                '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-video_track_timescale', 24000,
                '-c:a', 'aac', '-b:a', '256k', '-ar', 48000, out,
            )
            listing.append(f"file '{out.name}'")
        concat = scratch / 'parts.txt'
        concat.write_text('\n'.join(listing) + '\n', encoding='ascii')
        ffmpeg('-f', 'concat', '-safe', 0, '-i', concat.name, '-c', 'copy', '-movflags', '+faststart', destination, cwd=scratch)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--transition-only', action='store_true')
    args = parser.parse_args()
    sections = SECTIONS if not args.transition_only else [
        (2880, 2988, 1.15), (3013, 3072, 1.0), (3072, 3156, 1.20)
    ]
    render(args.source.resolve(), args.destination.resolve(), sections)


