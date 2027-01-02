from pathlib import Path
import base64,json,shutil
r=Path(__file__).resolve().parent.parent
dist=r/'dist'
if dist.exists():shutil.rmtree(dist)
(dist/'server').mkdir(parents=True);(dist/'.openai').mkdir()
assets={'/'+str(p.relative_to(r/'public')):base64.b64encode(p.read_bytes()).decode() for p in (r/'public').rglob('*') if p.is_file()}
s='const ASSETS='+json.dumps(assets,separators=(',',':'))+';\n'+(r/'public/sync-core.js').read_text()+'\n'+(r/'worker/index.js').read_text()
(dist/'server/index.js').write_text(s)
shutil.copy(r/'.openai/hosting.json',dist/'.openai/hosting.json')
shutil.copytree(r/'drizzle',dist/'drizzle')
print('Built Worker,',len(assets),'assets,',len(s.encode()),'bytes')
