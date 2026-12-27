"""In-workbook controls: lag-1 autocorrelation, sd/(range/sqrt12), excess kurtosis for other
time/temperature series in the same workbook. Usage: python3 workbook_controls.py book.xlsx out.json"""
import sys, json, openpyxl, numpy as np
from scipy import stats
wb=openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
targets={'Figure 1b':'BCD','Figure1c':'BCD','Figure 3d':'BCD','Supplementary Figure 4':'BC',
 'Supplementary Figure 10':'BCD','Supplementary Figure 42':'BCDEF','Supplementary Figure 55':'BD',
 'Figure1d':'BCDE','Supplementary Figure 9':'BCDEFG','Supplementary Figure 54':'BDEFG'}
out={}
for sh,cs in targets.items():
    ws=wb[sh]; data={c:[] for c in cs}
    from openpyxl.utils import get_column_letter
    for row in ws.iter_rows(values_only=True):
        for j,val in enumerate(row):
            L=get_column_letter(j+1)
            if L in data and isinstance(val,(int,float)) and not isinstance(val,bool):
                data[L].append(float(val))
    for c,v in data.items():
        x=np.array(v)
        if len(x)<15 or x.std()==0: continue
        xm=x-x.mean(); ac1=float(np.dot(xm[:-1],xm[1:])/np.dot(xm,xm))
        # detrended ac1 using first differences variance ratio (von Neumann ratio)
        vn=float(np.sum(np.diff(x)**2)/np.sum(xm**2))
        out[f'{sh}!{c}']={'n':len(x),'ac1':ac1,'von_neumann_ratio(iid=2)':vn,
          'sd_over_range_sqrt12':float(x.std(ddof=1)/((x.max()-x.min())/np.sqrt(12))),'excess_kurtosis':float(stats.kurtosis(x))}
json.dump(out,open(sys.argv[2],'w'),indent=1)
for k,v in out.items(): print(f"{k:32} n={v['n']:5} ac1={v['ac1']:+.3f} VN={v['von_neumann_ratio(iid=2)']:.3f} sd/unif={v['sd_over_range_sqrt12']:.3f} kurt={v['excess_kurtosis']:+.2f}")
