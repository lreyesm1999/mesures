import hashlib, random, time
from datetime import datetime, timedelta
from mesures.mcil345 import MCIL345
from mesures.mcil345qh import MCIL345QH

r = random.Random(1)
for cls, step in ((MCIL345, 60), (MCIL345QH, 15)):
    rows = [dict(cil='ES%016dQR1F001' % (i % 200), timestamp=(datetime(2025, 1, 1) + timedelta(minutes=step * (i // 200))).strftime('%Y-%m-%d %H:%M:%S'),
                 season=0, ai=r.randint(0, 9999), ae=r.randint(0, 9999), r1=0, r2=0, r3=0, r4=0, read_type='R') for i in range(32000)]
    t = time.perf_counter(); f = cls(rows, distributor='1234'); t = time.perf_counter() - t
    sha = hashlib.sha256(f.file.to_csv().encode()).hexdigest()
    print('%s constructor: %.3f s   dtypes: %s   sha256: %s' % (cls.__name__, t, ','.join(str(d) for d in f.file.dtypes), sha))
