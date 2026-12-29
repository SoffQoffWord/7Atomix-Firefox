param($cpu)
. "$PSScriptRoot\..\env.ps1"
$env:MOZCONFIG="$root\atomix-$cpu.mozconfig"
Set-Location "$root\atomix-$cpu\browser\app"
& "$root\state\mozmake\mozmake.exe" -n -W nsBrowserApp.obj ../../dist/bin/firefox.exe > "$root\r4fix\app-$cpu.log"
