import sys,tarfile,zipfile,json,collections,pathlib,hashlib
R=pathlib.Path(sys.argv[1]); site=pathlib.Path(sys.argv[2])
w=zipfile.ZipFile(next((R/'dist').glob('*.whl'))); wf={n:w.read(n) for n in w.namelist() if n.startswith('reqspindle/')}
t=tarfile.open(next((R/'dist').glob('*.tar.gz'))); tf={(m.name.split('/src/',1)[1] if '/src/' in m.name else 'reqspindle/'+m.name.split('/',1)[1]):t.extractfile(m).read() for m in t.getmembers() if m.isfile() and ('/src/reqspindle/' in m.name or m.name.split('/',2)[1]=='schemas')}
src=lambda n:R/'clone'/n.removeprefix('reqspindle/') if n.startswith('reqspindle/schemas/') else R/'clone/src'/n
bad=[n for n,b in wf.items() if not (src(n).read_bytes()==b==tf.get(n)==(site/n).read_bytes())]
extra=sorted(set(tf)-set(wf))
print(json.dumps({'version':'0.5.4','package_files':len(wf),'by_extension':collections.Counter(pathlib.Path(n).suffix for n in wf),'source_sdist_wheel_installed_mismatches':bad,'sdist_only':extra},indent=1))
