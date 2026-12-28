"""Run two 60-bit outward tests. Requires Xu's supplement, and for large runs the final columns."""
from fractions import Fraction as F
from pathlib import Path
import hashlib,tempfile,sys,struct,subprocess,json,os
from math import prod
root=Path(__file__).resolve().parent
def power(x,t,p,q):
    from functools import lru_cache
    D=10**55
    @lru_cache(None)
    def rec(a,b):
        if a+b==1:return (D*(t if a else x*x))//1
        c,d=(1,0) if a==b==1 else (a//2,b//2)
        return rec(c,d)*rec(a-c,b-d)//D
    need(rec(p,q)>D)
def endpoint(x,t,extras):
    def interval(r):
        need(1<r<2)
        v=(r-1)/(r+1)
        a=sum(2*v**(2*i+1)/(2*i+1) for i in range(56))
        return a,a+2*v**113/(113*(1-v*v))
    a,b=interval(x)
    H=len(extras)
    low=high=0
    for v in extras:
        if v==1:continue
        l,h=interval(v)
        low+=l*10**40//1
        high+=-(-h*10**40//1)
    a+=F(low,H*10**40)
    b+=F(high,H*10**40)
    c,d=interval(1/t)
    q=10**18
    p=2*a*q//d
    need(p*d<2*a*q and 2*b*q<(p+1)*c)
    power(x**H*prod(extras),t,p*H,q)
    return p,q

def need(x):
    if not x:raise ValueError('input or result')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def costs(cfg,x,extras=None):
    w=cfg['w'];t=F(cfg['t'],cfg['scale'])
    factors=[F(z,cfg['scale']) for z in cfg['z']]
    masks=[m for m in range(3,2<<w,2) if m.bit_count()%2==0][:len(factors)]
    if extras is None:extras=[F(1)]*(1<<(w-1))
    need(len(extras)==1<<(w-1) and min(extras)>=1)
    need(x*t*max(extras)*prod(max(z,1/z) for z in factors)<1)
    values=[]
    for key in range(2<<w):
        p=prod(z if (m&key).bit_count()%2==0 else 1/z for m,z in zip(masks,factors,strict=True))
        for d in (-1,0,1):
            a=key>>1
            v=x*p*extras[min(a,a^((1<<w)-1))]*t**d*2**59
            values.extend([v//1,-(-v//1)])
    return values
def other_prices(cfg,x,extras):
    # Enumerate masks by completing their parity, then build numerator and denominator separately.
    w=cfg['w']
    masks=[(i<<1)+1 for i in range(1,1<<w) if bin(i).count('1')%2]
    T,B=cfg['t'],cfg['scale']
    data=[]
    for hist in range(1<<w):
        h=hist if hist<(1<<(w-1)) else (1<<w)-1-hist
        f=x*extras[h]
        for letter in (0,1):
            k=2*hist+letter
            n=f.numerator<<59
            d=f.denominator
            for m,z in zip(masks,cfg['z']):
                if bin(m&k).count('1')%2:n*=B;d*=z
                else:n*=z;d*=B
            need(n*T<(1<<59)*d*B)
            for a,b in [(B,T),(1,1),(T,B)]:
                u,r=divmod(a*n,b*d)
                data.extend((u,u+int(r!=0)))
    return data
def allocate(data,H):
    a=[data[h*H:(h+1)*H] for h in range(H)]
    def valid(u):
        for h in range(H):
            for k in range(H):
                v,w=a[h][k],a[k][h]
                need(0<=u[h]<=v and 0<=u[k]<=w and u[h]*w+u[k]*v<=v*w)
    base=[min(row)//2 for row in a]
    valid(base)
    best=base[:]
    def mass(u):return prod(10**16+x for x in u)
    for sign in (1,-1):
        for start in range(H):
            u=base[:]
            for j in range(H):
                h=(start+sign*j)%H
                val=a[h][h]//2
                for k in range(H):
                    if h!=k:
                        v,w=a[h][k],a[k][h]
                        val=min(val,(v*(w-u[k]))//w if w else v)
                need(val>=u[h])
                u[h]=val
            if mass(u)>mass(best):best=u
    valid(best)
    print('equal allocation',*base,flush=True)
    return best
def execute(src,mode,table=None,cache=None):
    need(mode in ('small','hot'))
    small=mode=='small'
    w=3 if small else 7
    need(sha(src/'direct5.cpp')=='fa6853c380aa43ecdb57f88122b51b98b7e11db89998b6771a82e7d9809c1ebf')
    need(sha(src/'rect.cpp')=='7a3b763b8aa160b5f263d68987988c6f33a4039726436e46b005e92862111b3d')
    cfgfile=src/'cert'/('eq3.json' if small else 'rad7m.json')
    need(sha(cfgfile)==('4df01d494513761747a9e4e864e027c7a76481bbf3e8927853dbe05e5b29e00b' if small else 'fe9f35d2d9926911b66d946c560c2aedcacaa43bfb9b4cc02c321b60d0913e02'))
    cfg=json.loads(cfgfile.read_bytes())
    if small:table=src/'cert/eq3.cols'
    need(sha(table)==('d52c91133ca41b435bd75013696fc4e481da368668d435642233e095675aac39' if small else '6e5d6ba2b99378d0a861e69c7719a45eb698515a06c02f557e7e0acad10ad15f'))
    x=F(cfg['x'],cfg['scale']) if small else F(1057204333903123,10**15)
    t=F(cfg['t'],cfg['scale'])
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        d=Path(tmp)
        directfile=d/'direct5.cpp'
        s=(src/'direct5.cpp').read_text()
        for old,new in [('bits<=56','bits<=60'),('array<int32_t,5>','array<int64_t,5>'),('20*K(table.size())','40*K(table.size())'),('auto index=', 'for(auto &r:table)for(S p:r)need(p>-(S(1)<<56)&&p<(S(1)<<56),"range"); auto index=')]:
            need(s.count(old)==1)
            s=s.replace(old,new)
        directfile.write_text(s)
        for file in (root/'edges.cpp',src/'rect.cpp',directfile):
            subprocess.run(['g++','-std=c++20','-O3','-march=native','-fopenmp','-I',src,file,'-o',d/file.stem],check=True)
        keys=cache or d/'keys'
        if cache is None:subprocess.run([d/'rect',str(w),keys],check=True)
        need(sha(keys)==('8440ed3fd2d1c03963b76e4b8c865f20e06f731ef0e8728102f02b77675f7903' if small else 'd79332636cee7b027bd5180f3b6ae7e7fa64f767b199b4740ec618b8736b6ac6'))
        new=d/'update.i64'
        steps=int(os.environ.get('SWEEPS','8'))
        need(1<=steps<=64)
        def edge(path,price,save=False,profile=False,extras=None):
            return subprocess.run([d/'edges',str(w),keys,path]+([new,str(steps)] if save else (['profile'] if profile else [])),input=' '.join(map(str,costs(cfg,price,extras))),text=True,capture_output=True)
        check=edge(table,x,True)
        print('sweep',check.stdout.strip(),check.stderr,flush=True)
        need(check.returncode==0)
        a=list(map(int,check.stdout.split()))
        need(a[:2]==([7242,3669] if small else [448333724,224178553]) and min(a[2:4])>0 and 0<=a[4]<=10**10)
        print('updated SHA256',sha(new),flush=True)
        x*=1+F(a[4],10**16)
        prof=edge(new,x,profile=True)
        need(prof.returncode==0)
        aa=list(map(int,prof.stdout.split()))
        H=1<<(w-1)
        need(aa[:3]==a[:3] and aa[3]>0 and len(aa)==4+H*H and all(0<=v<=2*10**12 for v in aa[4:]))
        print('ordered caps',json.dumps(aa[4:],separators=(',',':')),flush=True)
        u=allocate(aa[4:],H)
        extras=[1+F(i,10**16) for i in u]
        print('steps',steps,'increases/10^16',*u,flush=True)
        p,q=endpoint(x,t,extras)
        print('proposed x',x,'threshold',F(p,q),flush=True)
        need(F(p,q)>(F('0.276400196690368699') if small else F('0.28237565093018')))
        v=costs(cfg,x,extras)
        need(v==other_prices(cfg,x,extras))
        b=edge(new,x,extras=extras)
        need(b.returncode==0)
        row=list(map(int,b.stdout.split()))
        need(row[:3]==a[:3] and row[3]>0)
        print('edge output',*row,flush=True)
        def direct(path):
            return subprocess.run([d/'direct5',str(w),path],input=bytes([60])+struct.pack('<'+'Q'*len(v),*v),capture_output=True)
        c=direct(new)
        need(c.returncode==0)
        z=json.loads(c.stdout)
        need(z['denominator']==2**60 and [z[k] for k in ('rows','pairs','min_H','gap')]==row)
        print('direct output',z,flush=True)
        if small:
            bad=d/'bad'
            bad.write_bytes(bytes(new.stat().st_size))
            need(edge(bad,x,extras=extras).returncode==2 and direct(bad).returncode==2)
            data=new.read_bytes()
            bad.write_bytes((-(1<<55)).to_bytes(8,'little',signed=True)+data[8:])
            need(edge(bad,x,extras=extras).returncode==2 and direct(bad).returncode==2)
            print('both rejected zero and corrupted column')
        print('PASS',mode,'x',x,'strict lower','0.'+str(p))
if __name__=='__main__':
    execute(Path(sys.argv[1]).resolve(),sys.argv[2],*(Path(a).resolve() for a in sys.argv[3:]))
