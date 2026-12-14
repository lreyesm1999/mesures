import json, os, statistics, subprocess, sys
def run(tree,*args):
    z=subprocess.run([sys.executable,'audit.py',*map(str,args)],env=dict(os.environ,PYTHONPATH=tree),text=True,capture_output=True)
    if z.returncode:
        if str(args[-1]).endswith(':overflow'):
            return {'error':z.stderr.strip().splitlines()[-1]}
        raise RuntimeError((tree,args,z.stderr))
    return json.loads(z.stdout)
def paired(cand, mode, n, variant, rounds=1, prev='baseline', offset=0):
    vals={x:[] for x in (prev,cand)}
    rss={x:[] for x in (prev,cand)}
    for i in range(rounds):
        order=(prev,cand) if i%2==0 else (cand,prev)
        res={x:run(x,mode,n,offset+i+31,variant) for x in order}
        if any('error' in x for x in res.values()):
            assert all('error' in x for x in res.values()) and len({x['error'] for x in res.values()})==1, res
            print(json.dumps(dict(candidate=cand,mode=mode,scenario=variant,preserved_exception=list(res.values())[0]['error'])),flush=True)
            return
        assert len({x['sha'] for x in res.values()})==1, (cand,mode,n,variant,res)
        for x in order:
            vals[x].append(res[x]['sec'])
            rss[x].append(res[x]['max_rss_kib'])
    b,c=(statistics.median(vals[x]) for x in (prev,cand))
    print(json.dumps(dict(candidate=cand,comparison=prev,mode=mode,n=n,scenario=variant,rounds=rounds,baseline=b,candidate_time=c,speedup=b/c if c else None,max_rss_kib={k:statistics.median(v) for k,v in rss.items()},paired_ratios=[x/y for x,y in zip(vals[prev],vals[cand])],exact=True)),flush=True)
if __name__=='__main__':
    target=sys.argv[1]
    if target=='writer':
        for g in ['cil','upr']:
            for f in ['medidas_cnmc','medidas_ree']:
                paired('writer','writer',14400,g+':'+f+':144',3)
        paired('writer','writer',80000,'cil:medidas_cnmc:800',5,offset=160)
        paired('writer','writer',10000,'cil:medidas_cnmc:2',3,offset=61)
    elif target=='balances':
        for m in ['mcil345','mcil345qh']:
            for k in ['float','missing','overflow','signed']:
                paired('balances','balances',1200,m+':'+k,1)
            paired('balances','balances',32000,m+':signed',5,offset=160)
    elif target=='daily':
        formats={'f1': 'DATETIME_MASK','f1qh':'DATETIME_HOUR_MASK','f3':'native','f5':'DATETIME_HOUR_MASK','mcil345':'DATE_MASK','mcil345gn':'DATE_MASK','mcil345gnqh':'DATETIME_HOUR_MASK','mcil345qh':'DATETIME_HOUR_MASK','p1':'DATETIME_MASK','p2':'DATETIME_MASK','pmest':'native','pmestqh':'native'}
        for m,mask in formats.items():
            paired('daily','daily',2400,m+':'+mask+':9:sparse')
        paired('daily','daily',75000,'p1:DATETIME_MASK:120:shuffled',5,offset=160)
        paired('daily','daily',75000,'mcil345qh:DATETIME_HOUR_MASK:120:shuffled',3,offset=160)
        paired('daily','daily',3000,'p1:DATETIME_MASK:2:ordered',3)
    elif target=='dummy':
        for kind in ('signed','aliases'): paired('dummy','dummy',45000,kind,5,offset=160)
    elif target=='naming':
        paired('naming','daily',16000,'p1:DATETIME_MASK:60:busy',5,offset=260)
        paired('naming','daily',16000,'mcil345qh:DATETIME_HOUR_MASK:60:busy',5,offset=260)
        paired('naming','daily',2400,'p1:DATETIME_MASK:9:sparse',3)
    elif target=='combined':
        paired('combined','combined',80000,'cil:medidas_cnmc:800',5,offset=160)
