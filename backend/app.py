from flask import Flask,request,session,abort,send_file,jsonify
import csv,io,sqlite3,os,secrets,re,datetime,sys
from pathlib import Path
from openpyxl import Workbook,load_workbook
from itsdangerous import URLSafeTimedSerializer,BadSignature

root=Path(__file__).resolve().parents[1]
app=Flask(__name__)
app.secret_key=os.environ['SECRET_KEY']
app.config.update(MAX_CONTENT_LENGTH=3000000,SESSION_COOKIE_SAMESITE='Strict',SESSION_COOKIE_SECURE=os.getenv('HTTPS')=='1',PERMANENT_SESSION_LIFETIME=datetime.timedelta(hours=6))
tokens=URLSafeTimedSerializer(app.secret_key,salt='agents')
fields='sku name price stock sold'.split()
def db():
    c=sqlite3.connect(os.getenv('DATABASE','stockroom.db'))
    c.row_factory=sqlite3.Row
    return c

def save(c,row,mode='merge'):
    sku,name,price,stock,sold=[str(row[k]).strip() for k in fields]
    sku=sku.upper()
    if not re.fullmatch('[A-Z0-9][A-Z0-9_-]{0,39}',sku) or not name or name[0] in '=+-@' or len(name)>250 or name=='None':
        raise ValueError('Check SKU or product name')
    if not re.fullmatch(r'\d{1,7}(\.\d{1,2})?',price) or not all(re.fullmatch(r'\d{1,7}',n) for n in [stock,sold]):
        raise ValueError('Use positive amounts or zero and whole units')
    params=(sku,name,float(price),int(stock),int(sold))
    if mode=='edit':
        if not c.execute('update items set name=?,price=?,stock=?,sold=? where sku=?',params[1:]+(sku,)).rowcount: raise ValueError('Unknown SKU')
    else:
        c.execute('insert into items(sku,name,price,stock,sold) values(?,?,?,?,?)'+(' on conflict(sku) do update set name=excluded.name,price=excluded.price,stock=excluded.stock,sold=excluded.sold' if mode=='merge' else ''),params)
with db() as c:
    new=not c.execute("select 1 from sqlite_master where name='items'").fetchone()
    c.executescript((root/'backend/schema.sql').read_text())
    if new:
        for r in csv.DictReader(open(root/'sample-data/catalog.csv',encoding='utf8')):
            save(c,r)
            c.execute('update items set image=? where sku=?',(r.get('image',''),r['sku'].upper()))

def items():
    with db() as c:return [dict(r) for r in c.execute('select * from items order by rowid desc')]
def stock_change(sku,units):
    with db() as c:
        if type(units)!=int or not 0<=units<=9999999 or not c.execute('update items set stock=? where sku=?',(units,sku.upper())).rowcount:raise ValueError('Invalid stock or SKU')
    return dict(sku=sku.upper(),stock=units)

def auth(header):
    try:
        if not header.startswith('Bearer '):return None
        return tokens.loads(header[7:],max_age=3600)
    except BadSignature:return None

@app.before_request
def guard():
    if request.method!='GET' and not (request.is_json or request.headers.get('X-Stockroom')=='1'):abort(415)
    if request.path in ['/','/login','/agent/login'] or request.path.startswith('/agent/'):return
    if not session.get('role'):abort(401)
    if request.method!='GET' and request.path!='/logout':
        if session['role']=='Analyst' or (request.path=='/delete' and session['role']!='Admin'):abort(403)
@app.after_request
def headers(resp):
    resp.headers.update({'Cache-Control':'no-store','X-Frame-Options':'SAMEORIGIN','X-Content-Type-Options':'nosniff'})
    return resp
@app.errorhandler(ValueError)
@app.errorhandler(KeyError)
@app.errorhandler(sqlite3.IntegrityError)
def error(e):return jsonify(error=str(e) if isinstance(e,ValueError) else 'Duplicate SKU or missing column'),400
@app.get('/')
def home():return send_file(root/'frontend/index.html')
@app.post('/login')
def login():
    role=request.json.get('role')
    if role not in ['Admin','Manager','Analyst'] or not secrets.compare_digest(str(request.json.get('password')).encode(),os.environ[role.upper()].encode()):abort(401)
    session.clear()
    session.permanent=True
    session['role']=role
    return dict(role=role)
@app.post('/logout')
def logout():
    session.clear()
    return {}
@app.get('/data')
def data():return dict(role=session['role'],rows=items(),brand=os.getenv('BRAND','Allbirds'))
@app.post('/save')
def change():
    with db() as c:save(c,request.json,'edit' if request.json.get('edit') else 'add')
    return {}
@app.post('/delete')
def delete():
    with db() as c:
        if not c.execute('delete from items where sku=?',(request.json['sku'],)).rowcount:abort(404)
    return {}
@app.post('/import')
def upload():
    f=request.files['file']
    try:
        if f.filename.lower().endswith('.xlsx'):
            from zipfile import ZipFile
            if sum(z.file_size for z in ZipFile(f).infolist())>15000000:raise Exception()
            rows=iter(load_workbook(f,read_only=True,data_only=True).active.values)
        else:rows=csv.reader(io.StringIO(f.read().decode('utf-8-sig')))
        keys=[str(k).lower().strip() for k in next(rows)]
        count=0
        with db() as c:
            for row in rows:
                if not any(row):continue
                count+=1
                if count>10000:raise ValueError('Maximum 10000 rows')
                save(c,dict(zip(keys,row)))
            if not count:raise ValueError('Empty file')
        return dict(count=count)
    except ValueError:raise
    except Exception:raise ValueError('Expected CSV or XLSX with sku, name, price, stock, sold')
@app.get('/export/<fmt>')
def export(fmt):
    rows=[fields]+[[r[k] for k in fields] for r in items()]
    b=io.BytesIO()
    if fmt=='xlsx':
        w=Workbook()
        for r in rows:w.active.append(r)
        w.save(b)
    else:
        out=io.StringIO()
        csv.writer(out).writerows(rows)
        b.write(out.getvalue().encode('utf-8-sig'))
    b.seek(0)
    return send_file(b,as_attachment=True,download_name='Stockroom.'+fmt)
@app.get('/files/<name>')
def files(name):
    if name=='upload.xlsx':return send_file(root/'sample-data/upload.xlsx',as_attachment=True)
    if session['role']!='Admin' or name not in ('Stockroom.zip','Demo.mp4') or not os.getenv('FILES'):abort(404)
    return send_file(Path(os.environ['FILES'])/name,as_attachment=True)
@app.post('/agent/login')
def agent():
    for role in ['READER','WRITER']:
        if secrets.compare_digest(str(request.json.get('key')).encode(),os.environ[role].encode()):
            return dict(token=tokens.dumps(role),scope=role,expires_in=3600)
    abort(401)
@app.route('/agent/<section>',methods=['GET','PATCH'])
def api(section):
    role=auth(request.headers.get('Authorization',''))
    if not role:abort(401)
    if request.method=='PATCH':
        if role!='WRITER' or section!='inventory':abort(403)
        return stock_change(request.json['sku'],request.json['stock'])
    if section=='admin':return dict(brand=os.getenv('BRAND','Allbirds'),scope=role,products=len(items()))
    cols={'inventory':fields,'sales':['sku','sold','price'],'catalog':['sku','name','price','image']}
    if section not in cols:abort(404)
    return jsonify([{k:r[k] for k in cols[section]} for r in items() if not request.args.get('sku') or r['sku']==request.args['sku']])
