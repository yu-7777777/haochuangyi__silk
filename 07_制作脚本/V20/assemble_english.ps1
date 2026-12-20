$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$deadline = (Get-Date).AddMinutes(30)
while ((Get-ChildItem V20/english-cues -Filter '*.wav' |Measure-Object).Count -lt 30) {
 if((Get-Date) -gt $deadline){throw 'English cues did not finish in the expected window.'}
 Start-Sleep -Seconds 8
}
$env:PYTHONPATH=(Resolve-Path .voice-tools).Path
python V20/mix_english_performance.py V18/v14-stems V17/Silk-v17.srt V20/english-cues Aling-Ink-original.mp4 V15 V17/mix_v17.py V20
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
$ff=python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"
& $ff -nostdin -v error -y -i V18/Silk-v18-restored-sound.mp4 -i V20/Silk-v20-mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -metadata:s:a:0 language=mul -movflags +faststart V20/Silk-v20-english-performance.mp4
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
& $ff -nostdin -v error -xerror -ss 32 -i V20/Silk-v20-english-performance.mp4 -t 7 -f null NUL
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
& $ff -nostdin -v error -xerror -ss 173 -i V20/Silk-v20-english-performance.mp4 -f null NUL
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
Get-Item V20/Silk-v20-english-performance.mp4 | Select-Object Length
