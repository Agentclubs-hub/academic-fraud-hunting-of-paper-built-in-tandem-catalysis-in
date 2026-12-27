import sys, openpyxl, json
wb=openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
res={}
for ws in wb.worksheets:
    cnt={}
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value,(int,float)) and not isinstance(c.value,bool):
                cnt[c.column_letter]=cnt.get(c.column_letter,0)+1
    res[ws.title]=cnt
json.dump(res,open(sys.argv[2],'w'),indent=0)
