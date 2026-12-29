$root='D:\fx162w7\work'
$h="$root\helper"
$vc="$root\vc"
$sdk="C:\Program Files (x86)\Windows Kits\10"
$version="10.0.26100.0"
$env:INCLUDE="$vc\include;$sdk\Include\$version\ucrt;$sdk\Include\$version\shared;$sdk\Include\$version\um"
$env:LIB="$vc\lib\x64;$sdk\Lib\$version\ucrt\x64;$sdk\Lib\$version\um\x64"
$env:PATH="$vc\bin\Hostx64\x64;$env:PATH"
Set-Location $h
New-Item -ItemType Directory -Force base\memory | Out-Null
"#include <memory>`ntemplate<class T> using scoped_ptr = std::unique_ptr<T>;" | Set-Content base\memory\scoped_ptr.h
$src="$root\src\security\sandbox\chromium"
$cc=(Get-ChildItem "$src\sandbox\win\wow_helper\*.cc").FullName
& "$vc\bin\Hostx64\x64\cl.exe" /nologo /O2 /MT /EHsc /DUNICODE /D_UNICODE /I. "/I$src" $cc /Fewow_helper.exe /link /SUBSYSTEM:WINDOWS,6.01 user32.lib *> helper.log
Get-Content helper.log -First 12
