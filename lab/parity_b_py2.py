# -*- coding: utf-8 -*-
"""Paridad del parche B compatible con Python 2.7 y 3: misma salida ZIP (nombres, orden, bytes) en base y parche.
Uso: python parity_b_py2.py <arbol> -> imprime un SHA-256 por escenario."""
from __future__ import print_function
import hashlib, os, random, sys, zipfile
from datetime import datetime, timedelta
sys.path.insert(0, sys.argv[1])
from mesures.medidas import MEDIDAS
def rows(n, groups, seed, text_type):
    r = random.Random(seed)
    labels = [text_type('ID%05d' % g) for g in range(groups)]
    out = []
    for i in range(n):
        g = i % groups
        out.append(dict(cil=labels[g], uprs=labels[(g + 7) % groups],
                        timestamp=(datetime(2025, 1, 1) + timedelta(hours=i // groups)).strftime('%Y-%m-%d %H:%M:%S'),
                        season=i % 2, au=0, ai=r.randint(-9999, 9999), ae=r.randint(-9999, 9999),
                        r1=0, r2=0, r3=0, r4=0, read_type='R'))
    r.shuffle(out)
    return out
try:
    text_types = [str, unicode]  # noqa: F821  (py2: bytes y unicode)
except NameError:
    text_types = [str]
for tt in text_types:
    for group in ('cil', 'upr'):
        for ft in ('medidas_cnmc', 'medidas_ree'):
            item = MEDIDAS(rows(3000, 30, 7, tt), distributor='1234', file_type=ft,
                           by_cil=group == 'cil', by_upr=group == 'upr')
            item.generation_date = datetime(2025, 3, 1)
            path = item.writer()
            h = hashlib.sha256()
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                for name in names:
                    h.update(name.encode('utf-8') + b'\0' + z.read(name) + b'\0')
            os.remove(path)
            print(tt.__name__, group, ft, len(names), h.hexdigest())
