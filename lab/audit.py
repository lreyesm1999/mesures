import hashlib, importlib, json, os, random, sys, tempfile, time, warnings, zipfile
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
import resource
from mesures.medidas import MEDIDAS
from mesures.parsers.dummy_data import DummyCurve
warnings.filterwarnings('ignore',category=FutureWarning)
warnings.filterwarnings('ignore',category=DeprecationWarning)
warnings.filterwarnings('ignore',category=UserWarning)
mode,n,seed,variant=sys.argv[1:5]; n=int(n); seed=int(seed)
real_join, real_listdir = os.path.join, os.listdir
def digest(v):
    return hashlib.sha256(v if isinstance(v,bytes) else repr(v).encode()).hexdigest()
def archive(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            return [(k,digest(z.read(k))) for k in z.namelist()]
    return [(Path(path).name,digest(Path(path).read_bytes()))]
def framed(frame):
    return (digest(frame.to_csv(index=True)),tuple(str(t) for t in frame.dtypes))
def generated(n,seed,groups,variant):
    r=random.Random(seed)
    stamps=[(datetime(2025,1,1)+timedelta(hours=h)).isoformat(' ') for h in range(n//groups+1)]
    labels=['ID%05d'%g for g in range(groups)]
    data=[]
    for i in range(n):
        g=i%groups; a=r.randint(-9999,9999); b=r.randint(-9999,9999)
        if variant=='float': a/=3.; b/=7.
        if variant=='overflow': a,b=(2**62+51,-2**62-51) if i%2 else (-2**62-11,2**62+11)
        if variant=='missing' and i%7==0: a=None
        row=dict(cil=labels[g],uprs=labels[(g+7)%groups], timestamp=stamps[i//groups], season=i%2, au=0, ai=a, ae=b,r1=0,r2=0,r3=0,r4=0,read_type='R')
        if variant=='aliases' and i%3==0:
            row['CIL']=row.pop('cil'); row['kind_fact']='not a number'; row['ESTACIO']='W'
        data.append(row)
    r.shuffle(data)
    return data
def inside(tmp):
    os.path.join=lambda path,*p: real_join(tmp if path=='/tmp' else path,*p)
    os.listdir=lambda path=None: real_listdir(tmp if path=='/tmp' else path)
    if mode in ('writer','combined'):
        group,f,shape=variant.split(':'); shape,_,edge=shape.partition('-')
        rows=generated(n,seed,int(shape), 'signed')
        t0=time.perf_counter()
        item=MEDIDAS(rows,distributor='1234',file_type=f,by_cil=group=='cil',by_upr=group=='upr')
        item.generation_date=datetime(2025,3,1)
        if edge=='missing':
            key='cil' if group=='cil' else 'uprs'
            item.file[key]=item.file[key].astype("string")
            item.file.loc[item.file.index[0],key]=None
        if mode=='writer': t0=time.perf_counter()
        filename=item.writer()
        sec=time.perf_counter()-t0
        return sec,(archive(filename),framed(item.file),str(item.cil))
    if mode=='balances':
        module,kind=variant.split(':')
        cls=getattr(importlib.import_module('mesures.'+module),module.upper())
        rows=generated(n,seed,200,kind)
        t0=time.perf_counter()
        item=cls(rows,distributor='1234',compression=False)
        sec=time.perf_counter()-t0
        item.generation_date=datetime(2025,3,1)
        return sec,(framed(item.file),archive(item.writer()),digest(rows))
    if mode=='daily':
        module,mask,days,order=variant.split(':'); days=int(days)
        cls=getattr(importlib.import_module('mesures.'+module),module.upper())
        date_masks=importlib.import_module('mesures.dates')
        as_datetime=mask=='native'; mask=getattr(date_masks,'DATETIME_MASK' if as_datetime else mask)
        item=cls.__new__(cls); item.prefix=module.upper(); item.version=0; item.distributor='1234'; item.default_compression=False; item.comer='1234'; item.zip_version=0; item.generation_date=datetime(2025,6,1)
        # Use the upstream column contract; this isolates the existing writer.
        h=importlib.import_module('mesures.'+module)
        # Modules use different aliases for their format headers.
        import inspect
        names=[k for k in vars(h) if k in ('COLUMNS','columns')]
        if names: item.columns=getattr(h,names[0])
        else:
            members=[v for k,v in vars(h).items() if k.endswith('_HEADER') and isinstance(v,list) and 'timestamp' in v]
            from mesures import headers
            item.columns=members[0] if members else getattr(headers,{'f1qh':'F1','pmestqh':'PMEST'}.get(module,module.upper())+'_HEADER')
        ds=[(datetime(2024,9,1,3,15)+timedelta(days=i,minutes=15*j)).strftime(mask) for i in range(days) for j in range(4)]
        r=random.Random(seed); stamps=[ds[(i//11+(i%11)*123)%len(ds)] for i in range(n)]
        # Ensure first/last day inclusive; deliberately leave gaps in sparse cases.
        if order=='sparse': stamps=[ds[(i*8)%len(ds)] for i in range(n)]
        stamps[0]=ds[0]; stamps[-1]=ds[-1]
        if order=='busy':
            for j in range(1200): Path(real_join(tmp,'misc-%04d.note'%j)).touch()
        if order=='ordered': stamps.sort()
        else: r.shuffle(stamps)
        item.file=pd.DataFrame({k:(pd.to_datetime(stamps) if as_datetime else stamps) if k=='timestamp' else [('ES%020d'%i if k in ('cups','cil') else i%137) for i in range(n)] for k in item.columns})
        t0=time.perf_counter(); filename=item.writer(); sec=time.perf_counter()-t0
        return sec,(archive(filename),str(item.measures_date),item.version)
    rows=generated(n,seed,144,variant)
    t0=time.perf_counter(); result=DummyCurve(rows).curve_data; sec=time.perf_counter()-t0
    assert result is rows
    return sec,digest(rows)
with tempfile.TemporaryDirectory() as tmp:
    try: sec,evidence=inside(tmp)
    finally: os.path.join,os.listdir=real_join,real_listdir
output = {'sha': digest(evidence)}
if '--oracle' not in sys.argv[5:]:
    output.update(sec=sec, max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
print(json.dumps(output,sort_keys=True))
