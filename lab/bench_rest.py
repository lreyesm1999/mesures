"""Pares alternados base/rama para A, C, D y E (7 pares; casos grandes y pequeños)."""
import sys
from run_audit import paired
which = sys.argv[1]
if which == 'A':
    paired('medidas', 'combined', 80000, 'cil:medidas_cnmc:800', 7, offset=900)
    paired('medidas', 'combined', 80000, 'cil:medidas_ree:800', 7, offset=910)
    paired('medidas', 'combined', 1000, 'cil:medidas_cnmc:10', 7, offset=920)
elif which == 'C':
    paired('balances', 'balances', 32000, 'mcil345:signed', 7, offset=930)
    paired('balances', 'balances', 32000, 'mcil345qh:signed', 7, offset=940)
    paired('balances', 'balances', 1200, 'mcil345:signed', 7, offset=950)
elif which == 'D':
    paired('daily', 'daily', 75000, 'p1:DATETIME_MASK:120:shuffled', 7, offset=960)
    paired('daily', 'daily', 75000, 'mcil345qh:DATETIME_HOUR_MASK:120:shuffled', 7, offset=970)
    paired('daily', 'daily', 12000, 'p1:DATETIME_MASK:5:shuffled', 7, offset=980)
    paired('daily', 'daily', 3000, 'p1:DATETIME_MASK:2:ordered', 7, offset=990)
elif which == 'E':
    paired('naming', 'daily', 16000, 'p1:DATETIME_MASK:60:busy', 7, offset=1000)
    paired('naming', 'daily', 16000, 'mcil345qh:DATETIME_HOUR_MASK:60:busy', 7, offset=1010)
    paired('naming', 'daily', 2400, 'p1:DATETIME_MASK:9:sparse', 7, offset=1020)
