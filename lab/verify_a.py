"""Paridad del parche A (balance MEDIDAS): el modo 'combined' de audit.py incluye el constructor, donde se calcula el balance."""
from run_audit import paired
for g in ('cil', 'upr'):
    for f in ('medidas_cnmc', 'medidas_ree'):
        paired('medidas', 'combined', 14400, g + ':' + f + ':144', 3, offset=700)
paired('medidas', 'combined', 3500, 'cil:medidas_ree:50-missing', 1, offset=720)
paired('medidas', 'combined', 80000, 'cil:medidas_cnmc:800', 5, offset=740)
