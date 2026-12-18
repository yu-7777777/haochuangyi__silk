$ErrorActionPreference='Stop'
$cat=New-Object -ComObject SAPI.SpObjectTokenCategory
$cat.SetId('HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices',$false)
$sp=New-Object -ComObject SAPI.SpVoice
foreach($token in $cat.EnumerateTokens()){if($token.Id -match "HuihuiM"){$sp.Voice=$token}}
$sp.Voice.GetDescription()
if($sp.Voice.Id -notmatch "Huihui"){throw 'voice'}
$sp.Rate=-2
$i=2
foreach($line in ('她顺着金线，轻轻一触。另一只鸟，显出了轮廓。')){
$stream=New-Object -ComObject SAPI.SpFileStream
$stream.Open("$PWD\newvoice$i.wav",3,$false)
$sp.AudioOutputStream=$stream
$null=$sp.Speak(($line.Split('|')[0]))
$stream.Close()
$i++
}


