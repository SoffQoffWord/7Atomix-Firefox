from pathlib import Path
import subprocess as sp,sys,shutil,struct,ctypes as ct,pefile,zipfile,json,os
base=Path(__file__).resolve().parent
r=base.parent
brand=r/'src/browser/branding/official'
arch=sys.argv[1]
obj=r/('atomix-'+{'AMD64':'x86_64','x86':'i686'}[arch])
stage=base/arch
stage.mkdir(exist_ok=True)
core=stage/'core'

gen=base/('gen'+arch)
seven=r/'mb/bin/7z.exe'
def run(*a,cwd=stage):
 result=sp.run(a,cwd=cwd,stdout=sp.PIPE,stderr=sp.STDOUT)
 if result.returncode:print(result.stdout[-1800:]);raise SystemExit(1)
def ns(file):
 run(r/'state/nsis/bin/makensis.exe','/V2','/DMOZ_BUILDID='+(obj/'buildid.h').read_text().split()[-1],file,cwd=gen)
def locales():
 packs=sorted(x.stem for x in (r/'packs').glob('*.xpi'))
 assert 'fr' in packs and len(packs)>100
 lines=['StrCmp $locale "'+x+'" ready' for x in packs]
 aliases={'zh-HK':'zh-TW','zh-MO':'zh-TW','zh-Hant':'zh-TW','es-US':'es-MX','es-419':'es-MX','en-AU':'en-GB','en-NZ':'en-GB','en-IE':'en-GB','ca-ES-valencia':'ca-valencia'}
 for tag,v in aliases.items():
  lines.extend(['StrCmp $locale "'+tag+'" 0 +3','StrCpy $locale "'+v+'"','Goto ready'])
 lines+=['StrCpy $3 $locale 2']
 langs={x.split('-')[0]:x for x in packs if len(x.split('-')[0])==2}
 langs.update({'es':'es-ES','en':'en-US','zh':'zh-CN','no':'nb-NO','pt':'pt-PT','ca':'ca'})
 for tag,v in langs.items():
  lines.extend(['StrCmp $3 "'+tag+'" 0 +3','StrCpy $locale "'+v+'"','Goto ready'])
 (gen/'locales.nsh').write_text('\n'.join(lines))
def main():
 import hashlib
 f=next((obj/'dist').glob('firefox-162.0.1.en-US.*.installer.exe'))
 conf=(obj/'config/autoconf.mk').read_text()
 for key in ['MOZ_APP_DISPLAYNAME = Firefox','MOZ_BRANDING_DIRECTORY = browser/branding/official','MOZ_UPDATE_CHANNEL = release','MOZ_OFFICIAL_BRANDING = 1','RELEASE_OR_BETA = 1']:
  assert key in conf,key
 run(seven,'x','-y',f)
 shutil.copyfile(obj/'dist/bin/xul.dll',core/'xul.dll')
 assert not (stage/'install.exe').exists()
 shutil.copytree(obj/'browser/installer/windows/instgen',gen,dirs_exist_ok=True)
 assert '"Mozilla Firefox"' in (gen/'branding.nsi').read_text()
 assert 'GetExistingInstallPath' in (gen/'installer.nsi').read_text()
 import configparser
 ini=configparser.ConfigParser()
 ini.read(core/'application.ini')
 app=ini['App']
 assert app['Name']=='Firefox' and app.get('CodeName','Firefox')=='Firefox' and app['RemotingName']=='firefox' and app['Version']=='162.0.1'
 pe=pefile.PE(str(core/'firefox.exe'))
 assert pe.FILE_HEADER.Machine=={'AMD64':0x8664,'x86':0x14c}[arch]
 assert pe.OPTIONAL_HEADER.MajorSubsystemVersion==6 and pe.OPTIONAL_HEADER.MinorSubsystemVersion==1
 assert pe.FileInfo[0][0].StringTable[0].entries[b'ProductName']==b'Firefox'
 with zipfile.ZipFile(core/'browser/omni.ja') as z:
  assert z.testzip() is None
  assert b'7Atomix' in z.read('chrome/browser/content/browser/aboutDialog.xhtml')
  assert b'-brand-short-name = Firefox' in z.read('localization/en-US/branding/brand.ftl')
  assert z.read('chrome/browser/content/branding/about-logo.svg')==(brand/'content/about-logo.svg').read_bytes()
 for p in ['firefox.exe','xul.dll','mozglue.dll']:
  assert hashlib.sha256((core/p).read_bytes()).digest()==hashlib.sha256((obj/'dist/bin'/p).read_bytes()).digest()
 sums={Path(row.split()[1]).name:row.split()[0] for row in (r/'sums162').read_text().splitlines() if '  win64/xpi/' in row and row.endswith('.xpi')}
 (stage/'packs').mkdir(exist_ok=True)
 for name,h in sums.items():
  if name=='en-US.xpi':continue
  p=r/'packs'/name
  assert hashlib.sha512(p.read_bytes()).hexdigest()==h
  shutil.copy(p,stage/'packs'/name)
 locales()
 shutil.copy(base/'language.nsh',gen/'language.nsh')
 (gen/'locales.nsh').write_text((gen/'locales.nsh').read_text().replace('$locale','$FxWinLang'))
 entries=[]
 for pack in (r/'packs').glob('*.xpi'):
  with zipfile.ZipFile(pack) as z:
   meta=json.loads(z.read('manifest.json'))
   assert meta['langpack_id']==pack.stem
   label=meta['name'].removeprefix('Language: ').replace('$','$$').replace('"',"'")
   entries.append((label,pack.stem))
 entries.sort(key=lambda x:x[0].casefold())
 assert len(entries)==103
 items=[]
 codes=[]
 for idx,(label,tag) in enumerate(entries,1):
  items.append('$'+'{NSD_CB_AddString} $FxList "'+label+' ['+tag+']"')
  codes.extend([f'StrCmp $FxSelection {idx} 0 +2',f'StrCpy $FxLang "{tag}"'])
 (gen/'fxitems.nsh').write_text(chr(10).join(items),encoding='utf-8-sig')
 (gen/'fxcodes.nsh').write_text(chr(10).join(codes))
 p=gen/'installer.nsi'
 code=p.read_bytes()
 assert code.count(b'; Welcome Page')==1
 code=code.replace(b'; Welcome Page',b'Page custom FxChoose FxLeave\n; Welcome Page')
 code=code.replace(b'Function preWelcome',b'!include "language.nsh"\nFunction preWelcome')
 assert code.count(b' -first-startup"')==2
 code=code.replace(b' -first-startup"',b' -first-startup -purgecaches"')
 p.write_bytes(code)
 # Ship the complete Microsoft app-local Universal CRT before any post-install action.
 sdk=Path('C:/Program Files (x86)/Windows Kits/10/Redist/10.0.26100.0/ucrt/DLLs')/('x64' if arch=='AMD64' else 'x86')
 assert (sdk/'api-ms-win-crt-runtime-l1-1-0.dll').exists() and (sdk/'ucrtbase.dll').exists()
 for dll in sdk.glob('*.dll'):
  with pefile.PE(str(dll),fast_load=True) as dep:
   assert dep.FILE_HEADER.Machine==pe.FILE_HEADER.Machine
  shutil.copyfile(dll,core/dll.name)

 ns('installer.nsi')
 shutil.copy(gen/'setup.exe',stage/'setup.exe')
 # Update only Firefox's Windows chrome stylesheet.
 path=core/'browser/omni.ja'
 name='chrome/browser/skin/classic/browser/browser-aero.css'
 css=(base/'glass.css').read_bytes()
 tmp=path.with_suffix('.tmp')
 with zipfile.ZipFile(path) as old,zipfile.ZipFile(tmp,'w') as new:
  assert name in old.namelist()
  for item in old.infolist():
   data=old.read(item)
   if item.filename==name:
    data=data.split(b'/* 7Atomix R3.')[0].rstrip()+b'\n\n'+css
   new.writestr(item,data)
 os.replace(tmp,path)
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and z.read(name).endswith(css)
 print('staged',arch,flush=True)
 shutil.copyfile(base/'atomix-render.js',core/'defaults/pref/atomix-render.js')
 from multilocale import merge
 merge(core,stage/'packs')
 a=base/(arch+'.7z')
 if a.exists():a.unlink()
 run(seven,'a','-t7z','-mx=7','-m0=BCJ2','-m1=LZMA:d25','-m2=LZMA:d19','-m3=LZMA:d19','-mb0:1','-mb0s1:2','-mb0s2:3','-mmt=2',a,'core','setup.exe')
 data=f.read_bytes()
 pos=data.index(b"7z\xbc\xaf\x27\x1c",130000)
 assert b'RunProgram="setup.exe"' in data[pos-150:pos]
 out=base/('Firefox-7Atomix-162.0.1-Windows7-'+arch+'-R4-SP1.exe')
 with out.open('wb') as o,a.open('rb') as pack:o.write(data[:pos]);shutil.copyfileobj(pack,o)
 run(seven,'t','-t7z',out)
 print('OK',out.stat().st_size)
if __name__=='__main__':main()


