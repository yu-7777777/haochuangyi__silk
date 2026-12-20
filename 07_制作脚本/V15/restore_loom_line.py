import argparse
from pathlib import Path

from edit_v15 import FPS, SECTIONS, ffmpeg

# The V14 narration starts at 125.060, before the deleted insert ends.
# Start its audio bed slightly early and play it against the deserted loom.
LOOM_AUDIO_START = 124.98
LOOM_FRAME_COUNT = 59


def restore_loom_line(source, rough_cut, output, transition_only):
    preceding = [(2880, 2988, 1.15)] if transition_only else SECTIONS[:5]
    # Find the loom section by frame number, including all preceding speed changes.
    if not transition_only:
        preceding = SECTIONS[:next(i for i, section in enumerate(SECTIONS) if section[0] == 3013)]
    loom_start = sum(round((end - start) / speed) for start, end, speed in preceding) / FPS
    loom_duration = LOOM_FRAME_COUNT / FPS
    end = loom_start + loom_duration
    graph = (
        f'[0:a]atrim=end={loom_start:.9f},asetpts=PTS-STARTPTS,'
        f'afade=t=out:st={loom_start-0.012:.9f}:d=0.012[before];'
        f'[1:a]atrim=duration={loom_duration:.9f},asetpts=PTS-STARTPTS,'
        f'afade=t=in:d=0.012,afade=t=out:st={loom_duration-0.012:.9f}:d=0.012[loom];'
        f'[0:a]atrim=start={end:.9f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012[after];'
        '[before][loom][after]concat=n=3:v=0:a=1[voice]'
    )
    ffmpeg(
        '-i', rough_cut, '-ss', f'{LOOM_AUDIO_START:.9f}', '-t', f'{loom_duration+0.1:.9f}', '-i', source,
        '-filter_complex', graph, '-map', '0:v', '-map', '[voice]',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', output,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for argument in ('source', 'rough_cut', 'output'):
        parser.add_argument(argument, type=Path)
    parser.add_argument('--transition-only', action='store_true')
    args = parser.parse_args()
    restore_loom_line(args.source, args.rough_cut, args.output, args.transition_only)
