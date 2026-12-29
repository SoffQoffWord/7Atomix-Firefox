from pathlib import Path
import concurrent.futures,hashlib,subprocess
d=Path('packs');d.mkdir(exist_ok=True)
def get(row):
 h,p=row.split()
 f=d/Path(p).name
 if not f.exists():subprocess.run(['curl.exe','-fsSL','--retry','2','-o',str(f),'https://archive.mozilla.org/pub/firefox/releases/162.0.1/'+p],check=True)
 assert hashlib.sha512(f.read_bytes()).hexdigest()==h
 return f.stem
with concurrent.futures.ThreadPoolExecutor(8) as ex:print(list(ex.map(get,[r for r in Path('sums162').read_text().splitlines() if '  win64/xpi/' in r and r.endswith('.xpi')])))
