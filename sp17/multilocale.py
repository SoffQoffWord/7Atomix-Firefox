import zipfile,os,pathlib,json
def merge(core,packs):
 langs={p.stem:p for p in sorted(packs.glob('*.xpi')) if p.stem!='en-US'}
 assert len(langs)==102,len(langs)
 for prefix in ('','browser/'):
  path=core/(prefix+'omni.ja')
  tmp=path.with_suffix('.tmp')
  with zipfile.ZipFile(path) as old,zipfile.ZipFile(tmp,'w') as new:
   for item in old.infolist():
    d=old.read(item)
    if item.filename=='res/multilocale.txt':
     d=(','.join(['en-US',*langs])+'\n').encode()
    if item.filename=='chrome/chrome.manifest':
     lines=[l for l in d.decode().splitlines() if l.startswith('locale ') and ' en-US ' in l]
     d=d.rstrip()+b'\n'+''.join(l.replace('en-US',tag)+'\n' for tag in langs for l in lines).encode()
    new.writestr(item,d)
   for tag,pack in langs.items():
    with zipfile.ZipFile(pack) as z:
     assert json.loads(z.read('manifest.json'))['langpack_id']==tag
     for name in z.namelist():
      if name.startswith((prefix+'chrome/'+tag+'/',prefix+'localization/'+tag+'/')):
       new.writestr(name[len(prefix):],z.read(name))
     assert 'localization/'+tag+('/browser/browser.ftl' if prefix else '/toolkit/global/commonDialog.ftl') in new.NameToInfo
  os.replace(tmp,path)
if __name__=='__main__':
 root=pathlib.Path(__file__).parent
 for arch in ['AMD64','x86']:merge(root/arch/'core',root/arch/'packs')
