import hashlib, os, time, zipfile
from datetime import datetime, timedelta
from mesures.p1 import P1

before = set(os.listdir('/tmp'))
for j in range(5000):
    open('/tmp/mesures-prueba-%04d.note' % j, 'w').close()
try:
    rows = [dict(cups='ES%020dF' % (i % 4), timestamp=(datetime(2025, 1, 1, 1) + timedelta(hours=i // 4)).strftime('%Y-%m-%d %H:%M:%S'),
                 season='W', ae=i % 97, ai=0, r1=0, r2=0, r3=0, r4=0, quality_ai=0, quality_ae=0, quality_r1=0, quality_r2=0,
                 quality_r3=0, quality_r4=0, quality_res=0, quality_res2=0, method=1) for i in range(4 * 24 * 60)]
    f = P1(rows, distributor='1234', compression=False)
    t = time.perf_counter(); path = f.writer(); t = time.perf_counter() - t
    h = hashlib.sha256()
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            h.update(info.filename.encode() + z.read(info))
    print('writer(): %.3f s   ficheros: %d   zip: %s   sha256: %s' % (t, len(z.infolist()), os.path.basename(path), h.hexdigest()))
finally:
    for name in set(os.listdir('/tmp')) - before:
        os.remove(os.path.join('/tmp', name))
