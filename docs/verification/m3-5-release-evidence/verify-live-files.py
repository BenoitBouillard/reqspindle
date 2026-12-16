import ssl,sys,json,hashlib,time,urllib.request,urllib.parse,concurrent.futures as cf,pathlib
R=pathlib.Path(sys.argv[1]); base='https://benoitbouillard.github.io/reqspindle/'; out=R/'official-portal'
def get(p):
    for n in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(base+urllib.parse.quote(p),headers={'Cache-Control':'no-cache'}),timeout=30,context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")).read()
        except Exception as e:
            if n==2: return repr(e).encode()
            time.sleep(2)
want=(out/'manifest.json').read_bytes()
for i in range(60):
    if get('manifest.json')==want: break
    time.sleep(8)
else: sys.exit('live manifest never matched')
files=sorted(str(p.relative_to(out)) for p in out.rglob('*') if p.is_file())
def check(f): b=get(f); return f if b!=(out/f).read_bytes() else None
with cf.ThreadPoolExecutor(8) as ex: bad=[x for x in ex.map(check,files) if x]
proof=json.loads(get('generation.json'))
print(json.dumps({'url':base,'files':len(files),'mismatches':bad,'manifest_sha256':hashlib.sha256(want).hexdigest(),'generator_version':proof['input']['generator_version']},indent=1))
