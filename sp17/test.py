from pathlib import Path
import tempfile,subprocess as sp,shutil,re,hashlib
base=Path(__file__).resolve().parent
r=base.parent
for arch in ['AMD64','x86']:
 g=base/('gen'+arch)
 stage=base/arch
 assert sorted(p.name for p in stage.iterdir())==['core','packs','setup.exe']
 code=(g/'installer.nsi').read_bytes()
 assert code.index(b'Page custom FxChoose FxLeave')<code.index(b'!insertmacro MUI_PAGE_WELCOME')
 assert b'install.exe' not in (g/'language.nsh').read_bytes()
 labels=(g/'fxitems.nsh').read_text('utf-8-sig').splitlines()
 tags=[re.search(r'\[([a-zA-Z0-9-]+)\]"$',line)[1] for line in labels]
 assert len(tags)==len(set(tags))==103
 with tempfile.TemporaryDirectory(dir=base) as tmp:
  d=Path(tmp)
  (d/'packs').mkdir()
  (d/'core').mkdir()
  nsi=['Unicode true','RequestExecutionLevel user','SilentInstall silent',f'OutFile "{d}/check.exe"','!include MUI.nsh','Page custom FxChoose FxLeave','!insertmacro MUI_PAGE_INSTFILES','!insertmacro MUI_LANGUAGE "English"','Var PageName','!include language.nsh','Section','Call FxDetect','StrCpy $FxWinLang "fr"']
  for idx,tag in enumerate(['fr']+tags):
   nsi += [f'StrCpy $FxSelection {idx}','Call FxResolve',f'StrCmp $FxLang "{tag}" +3','SetErrorLevel 1','Quit']
  for tag in ['fr','de','en-US','fr']:
   if tag!='en-US':shutil.copy(stage/'packs'/(tag+'.xpi'),d/'packs')
   nsi += [f'StrCpy $FxSelection {tags.index(tag)+1}','Call FxResolve','Call FxStage','StrCmp $FxError 0 +3','SetErrorLevel 2','Quit']
  nsi+=['SectionEnd']
  (g/'check.nsi').write_text('\n'.join(nsi),encoding='utf-8-sig')
  sp.run([r/'state/nsis/bin/makensis.exe','/V1','check.nsi'],cwd=g,check=True)
  sp.run([d/'check.exe','/S'],cwd=d,check=True,timeout=25)
  assert (d/'core/browser/defaults/preferences/windows-locale.js').read_text().strip()=='pref("intl.locale.requested", "fr");'
  print(arch,'103 labels and Windows choice, fr -> de -> en-US -> fr OK')
