import csv, io, json, datetime as dt, pathlib, urllib.request
P=pathlib.Path(__file__).resolve().parents[1]/'holidays.json'
URL='https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv'
old=json.loads(P.read_text())
with urllib.request.urlopen(URL,timeout=45) as r: raw=r.read(2000000)
for enc in ('utf-8-sig','cp932'):
    try: content=raw.decode(enc);break
    except UnicodeDecodeError: pass
else: raise ValueError('encoding')
rows=list(csv.reader(io.StringIO(content))); years={}
for row in rows[1:]:
    if not row or not any(row): continue
    d,name=row
    date=dt.datetime.strptime(d.strip(),'%Y/%m/%d').date(); name=name.strip()
    if not name or len(name)>80: raise ValueError(row)
    y=str(date.year); k=date.isoformat(); h=years.setdefault(y,{})
    if k in h: raise ValueError('duplicate')
    h[k]=name
if not set(old['years'])<=set(years) or min(map(int,years))!=1955 or any(len(h)<8 for h in years.values()): raise ValueError('incomplete dataset')
for h in years.values():
    for k,n in list(h.items()):
        if n=='休日':
            d=dt.date.fromisoformat(k); prev=d-dt.timedelta(days=1)
            while prev.isoformat() in h and h[prev.isoformat()] not in ('休日','振替休日','国民の休日'):
                if prev.weekday()==6: break
                prev-=dt.timedelta(days=1)
            h[k]='振替休日' if prev.weekday()==6 and prev.isoformat() in h else '国民の休日'
if years!=old['years']:
    data={'source':URL,'updated':dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date().isoformat(),'years':years}
    tmp=P.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');tmp.replace(P)
