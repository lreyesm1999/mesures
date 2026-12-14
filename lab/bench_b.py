"""Benchmark del parche B (exportación MEDIDAS por CIL/UPR): base y parche alternados en el mismo contenedor.
Reutiliza audit.py/run_audit.py del paquete: cada ronda ejecuta un proceso por árbol, compara el SHA-256
de la evidencia (nombres, orden y bytes de los miembros del ZIP, CSV + dtypes del DataFrame, cil final)
y aborta si difieren. 'writer' mide solo MEDIDAS.writer(); 'combined' mide constructor + writer()."""
import sys
from run_audit import paired
cand = sys.argv[1] if len(sys.argv) > 1 else 'writer'
# Caso principal: 80.000 filas / 800 CIL, 7 pares alternados.
paired(cand, 'writer', 80000, 'cil:medidas_cnmc:800', 7, offset=900)
paired(cand, 'writer', 80000, 'cil:medidas_ree:800', 5, offset=920)
paired(cand, 'writer', 80000, 'upr:medidas_cnmc:800', 5, offset=940)
paired(cand, 'combined', 80000, 'cil:medidas_cnmc:800', 5, offset=960)
# Casos pequeños para detectar regresiones.
paired(cand, 'writer', 1000, 'cil:medidas_cnmc:10', 7, offset=980)
paired(cand, 'writer', 10000, 'cil:medidas_cnmc:2', 5, offset=1000)
paired(cand, 'writer', 2000, 'upr:medidas_ree:20', 5, offset=1020)
# Etiquetas con un valor nulo: debe usar la ruta original (paridad, no velocidad).
paired(cand, 'writer', 3500, 'cil:medidas_ree:50-missing', 3, offset=1040)
paired(cand, 'writer', 3500, 'upr:medidas_cnmc:50-missing', 3, offset=1060)
