"""Exercise the large price dimensions without requesting any width-seven columns."""
from pathlib import Path
from fractions import Fraction as F
import runpy,sys,json
p=Path(sys.argv[1])/'cert/rad7m.json'
g=runpy.run_path(str(Path(__file__).with_name('replay.py')))
need=g['need']
need(g['sha'](p)=='fe9f35d2d9926911b66d946c560c2aedcacaa43bfb9b4cc02c321b60d0913e02')
cfg=json.loads(p.read_bytes())
x=F(1057204333903123,10**15)
t=F(cfg['t'],cfg['scale'])
v=[F(1)]*64
w=[1+F(19*i+3,10**16) for i in range(64)]
for factors in [v,w]:
    a=g['costs'](cfg,x,factors)
    need(len(a)==1536 and a==g['other_prices'](cfg,x,factors))
    for k in range(256):
        need(a[k*6:k*6+6]==a[(255-k)*6:(255-k)*6+6])
    p0,q=g['endpoint'](x,t,factors)
    need(p0>28237565053854*10**4)
need(g['costs'](cfg,x,w)!=g['other_prices'](cfg,x,v))
print('64 histories, 1536 coefficient endpoints, complement and changed multiplier checks passed. Arithmetic only.')
from contextlib import redirect_stdout
from io import StringIO
for size in [4,64]:
    caps=[(i*673+j*2537+i*j*11)%10123 for i in range(size) for j in range(size)]
    with redirect_stdout(StringIO()):allocation=g['allocate'](caps,size)
    for i in range(size):
        for j in range(size):
            a,b=caps[i*size+j],caps[j*size+i]
            if not a:need(allocation[i]==0)
            if not b:need(allocation[j]==0)
            need(F(allocation[i],a or 1)+F(allocation[j],b or 1)<=1)
print('independent rational cap checks passed on synthetic arrays, including zeros')
