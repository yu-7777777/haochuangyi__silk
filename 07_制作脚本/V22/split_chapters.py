import argparse
import ctypes
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import shutil
import unicodedata

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
import torch
import whisper

from generate_reference_voices import ROOT, read_lines
from generate_chapters import GROUPS


def atoms(text, language):
    text = unicodedata.normalize("NFKC", text).lower().replace("’", "'")
    if language == "zh":
        output = ctypes.create_unicode_buffer(len(text) * 3 + 2)
        if text and ctypes.windll.kernel32.LCMapStringW(0x0804, 0x02000000, text, len(text), output, len(output)):
            text = output.value
        text = text.translate(str.maketrans("後妳祂喫", "后你他吃"))
        return re.findall(r"[\u3400-\u9fff]|[a-z]+|\d+", text)
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text)


def timestamps(segments, language):
    tokens, times = [], []
    for segment in segments:
        for w in segment.get("words", []):
            parts = atoms(w["word"], language)
            for i, part in enumerate(parts):
                lo, hi = w["start"], w["end"]
                tokens.append(part)
                times.append((lo+(hi-lo)*i/len(parts),lo+(hi-lo)*(i+1)/len(parts)))
    return tokens,times


def paired_tokens(expected, actual):
    """Use substitutions to retain phonemes Whisper misrecognizes near sentence edges."""
    m, n = len(expected), len(actual)
    dp = np.zeros((m+1,n+1), np.float32)
    dp[:,0] = np.arange(m+1)
    dp[0,:] = np.arange(n+1)
    how = np.zeros((m+1,n+1), np.uint8)
    for i in range(1,m+1):
        for j in range(1,n+1):
            same = expected[i-1] == actual[j-1]
            opts=(dp[i-1,j-1]+(0 if same else 0.89),dp[i-1,j]+1,dp[i,j-1]+1)
            k=min(range(3),key=lambda index:opts[index])
            how[i,j]=k
            dp[i,j]=opts[k]
    links={}
    i,j=m,n
    while i and j:
        kind=how[i,j]
        if kind==0:
            links[i-1]=j-1
            i-=1
            j-=1
        elif kind==1:
            i-=1
        else:
            j-=1
    return links


def align(model, source, language, group, script):
    sr, pcm = wavfile.read(source)
    if pcm.ndim != 1:
        raise ValueError(f"Expected mono input: {source}")
    data = resample_poly(pcm.astype(np.float32)/32768, 2, 3)
    decoded = model.transcribe(data, language=language, fp16=False, word_timestamps=True,
                               condition_on_previous_text=False, temperature=0,
                               initial_prompt="简体中文电影旁白。" if language=="zh" else None)
    actual, timing = timestamps(decoded["segments"], language)
    expected = []
    span = {}
    for cue in group:
        start = len(expected)
        expected.extend(atoms(script[cue], language))
        span[cue] = (start, len(expected))
    matches = paired_tokens(expected, actual)
    evidence = []
    for cue in group:
        a,b=span[cue]
        mapped=sorted(matches[x] for x in range(a,b) if x in matches)
        evidence.append({
            "cue":cue, "coverage":sum(expected[x]==actual[matches[x]] for x in range(a,b) if x in matches)/max(1,b-a),
            "observed":" ".join(actual[j] for j in mapped),
            "first":timing[mapped[0]][0] if mapped else None,
            "last":timing[mapped[-1]][1] if mapped else None,
        })
    length=len(pcm)/sr
    for i,row in enumerate(evidence):
        if row["coverage"] < (0.57 if language=="en" else 0.47) or row["first"] is None:
            continue
        start,end=row["first"],row["last"]
        previous=evidence[i-1]["last"] if i else None
        following=evidence[i+1]["first"] if i+1<len(evidence) else None
        left = max(0, start-0.20, (previous+start)/2 if previous is not None else 0)
        right = min(length, end+0.23, (following+end)/2 if following is not None else length)
        if right-left < 0.50 or right-left > 14:
            continue
        row["cut"]=[left,right]
    return sr,pcm,evidence


def split(model, language, group, script, replace):
    label=f"{group[0]:02}-{group[-1]:02}"
    source=ROOT/"chapter-voices"/language/f"{label}.wav"
    out_dir=ROOT/f"{language}-cues"
    out_dir.mkdir(exist_ok=True)
    if not source.is_file():
        return []
    if source.with_suffix(".alignment.json").exists() and not replace:
        return []
    sr,pcm,evidence=align(model,source,language,group,script)
    missing=[]
    for row in evidence:
        cue=row["cue"]
        destination=out_dir/f"ryan-{cue:02}.wav"
        if language=="en" and cue==3:
            shutil.copy2(ROOT/"reference"/"english-016.wav",destination)
            continue
        if destination.is_file() and not replace:
            continue
        if "cut" not in row:
            missing.append(cue)
            continue
        a,b=row["cut"]
        wavfile.write(destination,sr,pcm[round(a*sr):round(b*sr)])
    source.with_suffix(".alignment.json").write_text(
        json.dumps({"matched":evidence,"missing":missing},ensure_ascii=False,indent=2),encoding="utf-8"
    )
    print(language,label,"retakes",missing,flush=True)
    return missing


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("subtitles",type=Path)
    parser.add_argument("--replace",action="store_true")
    parser.add_argument("--only",nargs="+")
    args=parser.parse_args()
    model_file=ROOT.parent/".speech-check"/"base.pt"
    torch.set_num_threads(2)
    model=whisper.load_model(str(model_file),device="cpu")
    entries=read_lines(args.subtitles)
    for group in GROUPS:
        for idx,lang in enumerate(("zh","en")):
            if args.only and f"{lang}-{group[0]:02}" not in args.only:
                continue
            split(model,lang,group,{number:(zh,en)[idx] for number,zh,en in entries},args.replace)

