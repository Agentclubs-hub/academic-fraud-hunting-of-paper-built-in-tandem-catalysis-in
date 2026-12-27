import sys, json, openpyxl, zipfile, re
p=sys.argv[1]
z=zipfile.ZipFile(p)
print(z.read('docProps/core.xml').decode()[:700]); print(z.read('docProps/app.xml').decode()[:400])
wb=openpyxl.load_workbook(p, data_only=False)
tot=0; out=[]
for ws in wb.worksheets:
    n=f=s=0; cols={}
    for row in ws.iter_rows():
        for c in row:
            v=c.value
            if v is None: continue
            if isinstance(v,str) and v.startswith('='): f+=1
            elif isinstance(v,(int,float)) and not isinstance(v,bool): n+=1; cols[c.column]=cols.get(c.column,0)+1
            else: s+=1
    tot+=n
    out.append((ws.title, ws.dimensions, n, f, s, len(cols)))
    print(f"{ws.title!r:40} {ws.dimensions:12} num={n:7} formulas={f} text={s} numcols={len(cols)}")
print('TOTAL numeric', tot)
