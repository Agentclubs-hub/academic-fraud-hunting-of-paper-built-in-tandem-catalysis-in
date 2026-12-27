import sys, openpyxl, csv
wb=openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
ws=wb['Supplementary Figure 54']
w=csv.writer(open(sys.argv[2],'w',newline=''))
for row in ws.iter_rows(values_only=True): w.writerow(row)
