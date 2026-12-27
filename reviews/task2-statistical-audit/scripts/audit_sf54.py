"""Statistical audit of 'Supplementary Figure 54' (41467_2026_70329_MOESM3_ESM.xlsx).
Usage: python3 audit_sf54.py sf54.csv out.json
Original code, Apache-2.0. Deterministic (seeded controls)."""
import sys, csv, json, numpy as np
from scipy import stats
rows=list(csv.reader(open(sys.argv[1])))
hdr=rows[0]; d=np.array([[float(x) for x in r] for r in rows[1:] if r and r[0]],float)
cols={h:d[:,i] for i,h in enumerate(hdr)}
t=cols[hdr[0]]
meas=['gas_flow','T_top','T_mid','T_bottom','X_C2H2']
step={'gas_flow':0.016,'T_top':0.1,'T_mid':0.1,'T_bottom':0.1,'X_C2H2':0.001}
out={'n_rows':int(len(d)),'n_measured_values':int(len(d)*len(meas)),
     'time':{'min':t.min(),'max':t.max(),'steps':{str(k):int(v) for k,v in zip(*np.unique(np.round(np.diff(t),6),return_counts=True))}},
     'GHSV_over_gas_flow_unique':sorted(set(np.round(cols['GHSV']/cols['gas_flow'],10).tolist()))}
rng=np.random.default_rng(20261227)
def lag_ac(x,k=1):
    x=x-x.mean(); return float(np.dot(x[:-k],x[k:])/np.dot(x,x))
def runs_test(x):
    m=np.median(x); s=x>m; s=s[x!=m]; n1=s.sum(); n2=len(s)-n1
    r=1+np.sum(s[1:]!=s[:-1]); mu=2*n1*n2/(n1+n2)+1
    var=2*n1*n2*(2*n1*n2-n1-n2)/((n1+n2)**2*(n1+n2-1)); z=(r-mu)/np.sqrt(var)
    return float(z), float(2*stats.norm.sf(abs(z)))
res={}
for c in meas:
    x=cols[c]; q=step[c]
    k=np.round(x/q).astype(int)
    on_grid=bool(np.allclose(k*q,x,atol=q*1e-3))
    lo,hi=k.min(),k.max(); L=hi-lo+1
    # discrete-uniform chi-square on grid levels, binned into 20 equal bins
    bins=np.linspace(lo-0.5,hi+0.5,21); obs,_=np.histogram(k,bins)
    chi=stats.chisquare(obs)
    # KS vs continuous uniform on [min-q/2, max+q/2]
    a=x.min()-q/2; b=x.max()+q/2
    ks=stats.kstest(x,'uniform',args=(a,b-a))
    sw=stats.normaltest(x)
    exp_unique=L*(1-(1-1/L)**len(x))
    ac=[lag_ac(x,k_) for k_ in (1,2,5,10,48)]
    # Ljung-Box Q(20)
    n=len(x); r=[lag_ac(x,k_) for k_ in range(1,21)]
    Q=n*(n+2)*sum(rr**2/(n-i-1) for i,rr in enumerate(r)); pQ=float(stats.chi2.sf(Q,20))
    rz,rp=runs_test(x)
    # rolling-mean drift: slope over time
    sl=stats.linregress(t,x)
    res[c]={'min':float(x.min()),'max':float(x.max()),'mean':float(x.mean()),'sd':float(x.std(ddof=1)),
      'sd_expected_if_uniform':float((b-a)/np.sqrt(12)),'grid_step':q,'on_grid':on_grid,'grid_levels':int(L),
      'unique':int(len(np.unique(k))),'unique_expected_if_iid_uniform':float(exp_unique),
      'excess_kurtosis':float(stats.kurtosis(x)),'excess_kurtosis_uniform':-1.2,
      'chi2_20bins':[float(chi.statistic),float(chi.pvalue)],'KS_uniform':[float(ks.statistic),float(ks.pvalue)],
      'normality_DAgostino_p':float(sw.pvalue),'autocorr_lags_1_2_5_10_48':ac,'LjungBox_Q20':[float(Q),pQ],
      'runs_test_z_p':[rz,rp],'linear_trend_per_100h':float(sl.slope*100),'trend_p':float(sl.pvalue)}
out['columns']=res
M=np.column_stack([cols[c] for c in meas])
out['pearson_corr']={meas[i]+'~'+meas[j]:float(np.corrcoef(M[:,i],M[:,j])[0,1]) for i in range(5) for j in range(i+1,5)}
out['spearman_X_vs_GHSV']=list(map(float,stats.spearmanr(cols['GHSV'],cols['X_C2H2'])))
# ordering T_top>T_mid>T_bottom
out['frac_T_top_gt_T_mid']=float(np.mean(cols['T_top']>cols['T_mid']))
out['frac_T_mid_gt_T_bottom']=float(np.mean(cols['T_mid']>cols['T_bottom']))
out['frac_T_mid_lt_T_bottom']=float(np.mean(cols['T_mid']<cols['T_bottom']))
# Terminal digit
td={}
for c in meas:
    k=np.round(cols[c]/step[c]).astype(int)%10
    o=np.bincount(k,minlength=10); td[c]={'counts':o.tolist(),'chi2_p':float(stats.chisquare(o).pvalue)}
out['terminal_digit']=td
# Exact duplicate rows / repeated blocks
tup=[tuple(r) for r in M]; out['duplicate_rows_measured']=len(tup)-len(set(tup))
blk=0
for c in meas:
    x=cols[c]; seen={}
    for i in range(len(x)-4):
        key=tuple(x[i:i+5]); 
        if key in seen: blk+=1
        seen[key]=i
out['repeated_length5_blocks_any_column']=blk
# Controls: (A) synthetic iid uniform with same bounds/grid -> stats; (B) synthetic realistic process (AR(1) phi=0.9 + small white noise, rounded)
def ctrl_stats(x):
    n=len(x); r=[lag_ac(x,k_) for k_ in range(1,21)]
    Q=n*(n+2)*sum(rr**2/(n-i-1) for i,rr in enumerate(r))
    a=x.min(); b=x.max(); return {'ac1':lag_ac(x,1),'LB_Q20':float(Q),'kurt':float(stats.kurtosis(x)),'sd_over_range_sqrt12':float(x.std(ddof=1)/((b-a)/np.sqrt(12)))}
ctrl={}
for c in meas:
    x=cols[c]; q=step[c]; n=len(x)
    A=np.round(rng.uniform(x.min(),x.max(),n)/q)*q
    e=np.zeros(n); 
    for i in range(1,n): e[i]=0.9*e[i-1]+rng.normal()
    B=np.round((x.mean()+x.std()*0.8*e/e.std()+rng.normal(0,x.std()*0.2,n))/q)*q
    ctrl[c]={'observed':ctrl_stats(x),'iid_uniform_control':ctrl_stats(A),'AR1_process_control':ctrl_stats(B)}
out['controls_synthetic']=ctrl
json.dump(out,open(sys.argv[2],'w'),indent=1,default=float)
print(json.dumps(out,indent=1,default=float)[:9000])
