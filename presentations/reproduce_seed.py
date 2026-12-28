#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Author: Neo. Original verification code, 27 December 2026.
"""Reproduce SF54 from the user-supplied seed; no observed values enter generation.
Usage: python reproduce_seed.py source.xlsx > seed_results.json
Dependencies: numpy, openpyxl. Original workbook is not redistributed.
"""
import hashlib
import json
import sys
from pathlib import Path
from decimal import Decimal, ROUND_HALF_EVEN

import numpy as np
import openpyxl

path = Path(sys.argv[1])
digest = hashlib.sha256(path.read_bytes()).hexdigest()
assert digest == '44a4b15bad63770d7b163a09fd39ed569f7099dfde042897157063eda8c7c92b'
w = openpyxl.load_workbook(path, read_only=True)
rows = list(w['Supplementary Figure 54'].values)[1:]
mask = np.array([r[0] is not None for r in rows])
a = np.array([r for r in rows if r[0] is not None], dtype=float)
assert len(rows) == 2399 and len(a) == 2257
assert np.array_equal(a[:,0], (1 + .5*np.arange(len(rows)))[mask])
spec = [('gas_flow',1,64,192,.016,3), ('T_top',3,553,583,.1,1),
        ('T_mid',4,548,563,.1,1), ('T_bottom',5,538,553,.1,1),
        ('X_C2H2',6,98.87,99.32,.001,3)]

def generate(seed, n):
    # Equivalent to np.random.seed(seed) then five sequential uniform arrays.
    rng = np.random.RandomState(seed)
    return [np.round(rng.uniform(lo,hi,n)/q)*q for _,_,lo,hi,q,_ in spec]

def at_precision(v, digits):
    quantum = Decimal(1).scaleb(-digits)
    return Decimal(str(float(v))).quantize(quantum, rounding=ROUND_HALF_EVEN)

def compare(pred, apply_mask):
    out = {}
    for (name,j,lo,hi,q,digits), p in zip(spec,pred):
        if apply_mask:
            p = p[mask]
        x = a[:,j]
        matches = [at_precision(v,digits)==at_precision(z,digits) for v,z in zip(x,p)]
        out[name] = dict(n=len(x),decimal_precision=digits,
            matches_at_precision=sum(matches),mismatches_at_precision=len(x)-sum(matches),
            exact_float_matches=int(np.sum(x==p)),
            max_absolute_float_difference=float(np.max(np.abs(x-p))))
    return out

result = dict(source_sha256=digest,seed=20251015,generator='NumPy RandomState MT19937',
    numpy_version=np.__version__,openpyxl_version=openpyxl.__version__,
    nominal_slots=len(rows),retained_slots=len(a),missing_slots=int((~mask).sum()),
    order=[s[0] for s in spec],
    manifest='SF54 B,D:G, rows 2:2400, retain rows with nonblank A',
    equality='Decimal values rounded to 3,1,1,1,3 places respectively; also report raw float differences')
result['claimed_seed_full_grid'] = compare(generate(20251015,len(rows)),True)
result['negative_control_next_seed'] = compare(generate(20251016,len(rows)),True)
result['alignment_control_nonblank_draws_only'] = compare(generate(20251015,len(a)),False)
result['total_matches'] = sum(v['matches_at_precision'] for v in result['claimed_seed_full_grid'].values())
assert result['total_matches'] == 11285
assert all(v['max_absolute_float_difference'] < 2e-13 for v in result['claimed_seed_full_grid'].values())
json.dump(result,sys.stdout,indent=2)
print()