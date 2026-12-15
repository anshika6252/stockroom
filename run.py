import os,secrets,runpy
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
if not Path('.env').exists():
    with open(os.open('.env',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'w') as f:
        for k in 'SECRET_KEY ADMIN MANAGER ANALYST READER WRITER'.split():print(k+'='+secrets.token_urlsafe(24),file=f)
    print('Your private login details are in .env')
for line in Path('.env').read_text().splitlines():
    if '=' in line and not line.startswith('#'):
        k,v=line.split('=',1)
        os.environ.setdefault(k,v)
for k in 'SECRET_KEY ADMIN MANAGER ANALYST READER WRITER'.split():
    if len(os.getenv(k,''))<14:raise SystemExit('Configure '+k)
runpy.run_path('mcp-server/server.py',run_name='__main__')
