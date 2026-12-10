"""Opt-in synthetic Lua 5.1 measurements; no live frame-rate or CI speed threshold.

Run: python tools/profile_bank_catalog.py
"""
from pathlib import Path
import statistics
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from bank_catalog_fixture import fixture

for label, holders, items, donations in [('small',3,60,50),('large',24,600,500)]:
    c=fixture(holders,items,donations)
    print(f'{label}: {holders} holders, {items} item IDs, {donations} donations')
    for fn in ('__ReferenceBankCatalog','__ns.BankCatalog'):
        call=f'for i=1,100 do {fn}() end'
        c.ex(call)
        measurements=[]
        for _ in range(7):
            start=time.perf_counter(); c.ex(call)
            measurements.append((time.perf_counter()-start)*1000/100)
        print(f'  {fn}: median {statistics.median(measurements):.3f} ms/call; range {min(measurements):.3f}-{max(measurements):.3f}')
