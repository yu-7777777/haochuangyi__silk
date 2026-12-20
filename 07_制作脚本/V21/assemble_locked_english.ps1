$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$model='V19/acting-demos/offline-cache/models/qwen-talker-1.7b-customvoice-Q4_K_M.gguf'
$deadline=(Get-Date).AddMinutes(18)
while(!(Test-Path -LiteralPath $model)){
 if((Get-Date) -gt $deadline){throw 'Fixed voice model download did not finish.'}
 Start-Sleep -Seconds 8
}
python V21/generate_locked_english.py V17/Silk-v17.srt V19/acting-demos/offline-cache --workers 1
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
$env:PYTHONPATH=(Resolve-Path .voice-tools).Path
python V21/mix_locked_english.py V18/v14-stems V17/Silk-v17.srt V21/english-cues Aling-Ink-original.mp4 V15 V17/mix_v17.py V21
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
$ff=python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"
& $ff -nostdin -v error -y -i V18/Silk-v18-restored-sound.mp4 -i V21/Silk-v21-mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -metadata:s:a:0 language=mul -movflags +faststart V21/Silk-v21-english-single-voice.mp4
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
foreach($start in 0,32,117,148,176){
 & $ff -nostdin -v error -xerror -ss $start -i V21/Silk-v21-english-single-voice.mp4 -t 4 -f null NUL
 if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
}
Get-Item V21/Silk-v21-english-single-voice.mp4 | Select-Object Length
