from pathlib import Path
import json,zipfile,hashlib,subprocess,sys
root=Path('D:/fx162w7/work')
ver=sys.argv[1]
cat=next(Path('C:/ProgramData/Microsoft/VisualStudio/Packages/_Instances').glob('*/catalog.json'))
for arch in ('x86','x64'):
    name='Microsoft.VC.'+ver+'.CRT.Redist.'+arch.upper()+'.base'
    pkg=next(x for x in json.loads(cat.read_text('utf-8-sig'))['packages'] if x['id']==name)
    out=root/('crt-'+ver)/arch
    out.mkdir(exist_ok=True,parents=True)
    for p in pkg['payloads']:
        f=root/p['fileName']
        if not f.exists():subprocess.run(['curl.exe','-fsSL','--retry','3','-o',str(f),p['url']],check=True)
        assert hashlib.sha256(f.read_bytes()).hexdigest()==p['sha256']
        with zipfile.ZipFile(f) as z:
            for n in z.namelist():
                if n.lower().endswith('.dll') and '/'+arch+'/' in n.lower() and '.crt/' in n.lower() and 'onecore' not in n.lower():
                    (out/Path(n).name).write_bytes(z.read(n))
    print(arch,[p.name for p in out.glob('*.dll')])
