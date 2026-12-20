param([ValidateSet('zh','en')][string]$Edition)
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$inputs="V22/$Edition-cues"
$mixFolder="V22/$Edition-mix"
if((Get-ChildItem $inputs -Filter '*.wav' | Measure-Object).Count -ne 30){throw "Expected 30 narration cues in $inputs."}
$env:PYTHONPATH=(Resolve-Path .voice-tools).Path
python V22/mix_reference_voices.py V18/v14-stems V17/Silk-v17.srt $inputs Aling-Ink-original.mp4 V15 V17/mix_v17.py $mixFolder
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
$ff=python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"
$trackLanguage=if($Edition -eq 'zh'){'zho'}else{'mul'}
$file=if($Edition -eq 'zh'){'V22/Silk-v22-Chinese-D.mp4'}else{'V22/Silk-v22-English-016.mp4'}
& $ff -nostdin -v error -y -i V18/Silk-v18-restored-sound.mp4 -i "$mixFolder/Silk-v22-mix.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -metadata:s:a:0 "language=$trackLanguage" -movflags +faststart $file
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
foreach($start in 0,14,32,117,148,175){
 & $ff -nostdin -hide_banner -v error -xerror -ss $start -i $file -t 5 -f null NUL
 if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
}
Get-Item -LiteralPath $file | Select-Object Name,Length
