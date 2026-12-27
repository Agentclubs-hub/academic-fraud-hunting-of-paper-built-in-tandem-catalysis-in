"""Bounded exact-reproduction attempt: does any seed s in [0,N) of common PRNGs reproduce the first
4 rows of SF54 under the hypothesis value = round(U(lo,hi), d)?  Checks every column independently,
start offsets 0..20 and strides 1..7 (row-wise or column-wise generation). A hit requires 4 consecutive
matches (false-positive rate ~1e-9 per trial for T columns). Negative result does NOT exclude RNG
(Excel RAND(), other bounds/recipes, other seeds). Usage: python3 seed_search.py sf54.csv N"""
import sys, csv, random, numpy as np
rows=[r for r in csv.reader(open(sys.argv[1])) if r and r[0]]
d=np.array([[float(x) for x in r] for r in rows[1:]])
N=int(sys.argv[2])
spec={'gas_flow':(1,64,192,0.016),'T_top':(3,553,583,0.1),'T_mid':(4,548,563,0.1),'T_bottom':(5,538,553,0.1),'X_C2H2':(6,98.87,99.32,0.001)}
iv={}
for k,(ci,lo,hi,q) in spec.items():
    v=d[:4,ci]; iv[k]=(((v-q)-lo)/(hi-lo),((v+q)-lo)/(hi-lo))  # widened: covers round & floor
M=60
def check(u,gen,s,hits):
    for k,(a,b) in iv.items():
        m0=(u>=a[0])&(u<=b[0])
        for p in np.nonzero(m0[:21])[0]:
            for st in range(1,8):
                idx=p+st*np.arange(1,4)
                if idx[-1]<M and np.all((u[idx]>=a[1:])&(u[idx]<=b[1:])): hits.append((gen,s,k,int(p),st))
hits=[]
for s in range(N):
    check(np.random.RandomState(s).random_sample(M),'numpy.RandomState',s,hits)
    check(np.random.default_rng(s).random(M),'numpy.default_rng(PCG64)',s,hits)
    R=random.Random(s); check(np.array([R.random() for _ in range(M)]),'python.random',s,hits)
print('seeds tested per generator:',N,'hits:',hits)
