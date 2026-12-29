$ErrorActionPreference='Stop'
$root='D:\fx162w7\work'
$env:RUSTUP_HOME="$root\rustup"
$env:CARGO_HOME="$root\cargo"
$tc="$env:RUSTUP_HOME\toolchains\1.100.1-x86_64-pc-windows-msvc"
$env:PATH="$tc\bin;$env:PATH"
$env:RUSTC_BOOTSTRAP="1"
Set-Location $root
if (!(Test-Path std7)) {cargo new --lib std7 --vcs none}
Set-Location std7
foreach ($cpu in 'x86_64','i686') {
 $t="$cpu-win7-windows-msvc"
 cargo build --release --target $t -Z build-std=std,panic_abort -j 6 *> "$root\std-$cpu.log"
 if ($LASTEXITCODE) {Get-Content "$root\std-$cpu.log" -Tail 10;continue}
 $lib="$tc\lib\rustlib\$t\lib"
 New-Item -ItemType Directory -Force $lib | Out-Null
 Get-ChildItem "target\$t\release" -Recurse -Filter *.rlib | Where-Object Name -NotLike "libstd7*" | Copy-Item -Destination $lib
 rustc --target $t --crate-type lib src/lib.rs --out-dir "target\$t"
}

