import hashlib, random, time
from datetime import datetime, timedelta
from mesures.medidas import MEDIDAS

r = random.Random(1)
rows = [dict(cil='ES%016dQR1F001' % (i % 800), timestamp=(datetime(2025, 1, 1) + timedelta(hours=i // 800)).strftime('%Y-%m-%d %H:%M:%S'),
             season=0, ai=r.randint(0, 9999), ae=r.randint(0, 9999), r2=0, r3=0, read_type='R') for i in range(80000)]
for file_type in ('medidas_cnmc', 'medidas_ree'):
    t = time.perf_counter(); f = MEDIDAS(rows, distributor='1234', file_type=file_type); t = time.perf_counter() - t
    sha = hashlib.sha256(f.file.to_csv().encode()).hexdigest()
    print('%s constructor: %.3f s   dtypes: %s   sha256: %s' % (file_type, t, ','.join(str(d) for d in f.file.dtypes), sha))
