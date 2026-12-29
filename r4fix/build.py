import os,pathlib,subprocess as sp,sys,re
P=pathlib.Path
base=P(__file__).parent.resolve()
r=base.parent
clang=r/'state/clang/bin/clang-cl.exe'
sdk=P('C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0')
for cpu,arch in [('x86_64','AMD64'),('i686','x86')]:
 obj=r/('atomix-'+cpu)
 mk=(obj/'config/autoconf.mk').read_text()
 os.environ['LIB']=re.search(r'^LIB = (.*)$',mk,re.M)[1]
 os.environ['INCLUDE']=';'.join(str(p) for p in [r/'vc/include',sdk/'ucrt',sdk/'shared',sdk/'um',sdk/'winrt'])
 dest=base/arch
 dest.mkdir(exist_ok=True)
 cc=[clang,'--target='+cpu+'-pc-windows-msvc','/nologo','/std:c++17','/O2','/guard:cf','/D_WIN32_WINNT=0x0602']
 def run(args,cwd=dest):sp.run(args,check=True,cwd=cwd)
 run(cc+['/MT','/DATOMIX_TEST_WIN7',base/'win7rt.cpp',base/'check.cpp','/Fecheck.exe','-fuse-ld=lld','/link','/subsystem:console,6.01','delayimp.lib','runtimeobject.lib','/delayload:api-ms-win-core-winrt-l1-1-0.dll','/delayload:api-ms-win-core-winrt-string-l1-1-0.dll'])
 run([dest/'check.exe'])
 run(cc+['/MD','/c',base/'win7rt.cpp','/Fowin7rt.obj'])
 for logfile,sub,filename in [(base/('app-'+cpu+'.log'),'browser/app','firefox.exe'),(r/'artifacts'/('fixlink-'+cpu+'.log'),'toolkit/library/build','xul.dll')]:
  cmd=next(l for l in logfile.read_text().splitlines() if 'lld-link.exe ' in l)
  args=[x for x in cmd.split() if not x.startswith(('-OUT:','-IMPLIB:','-PDB:'))]
  args[1:1]=[str(dest/'win7rt.obj'),'-OUT:'+str(dest/filename),'-IMPLIB:'+str(dest/(filename+'.lib')),'-MAP:'+str(dest/(filename+'.map'))]
  run(args,obj/sub)
  assert '__pfnDliNotifyHook2' in (dest/(filename+'.map')).read_text(errors='replace')
