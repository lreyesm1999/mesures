"""Paridad de D con el índice activo (>= 10.000 filas, varios meses) en los 12 escritores diarios."""
from run_audit import paired
formats = {'f1': 'DATETIME_MASK', 'f1qh': 'DATETIME_HOUR_MASK', 'f3': 'native', 'f5': 'DATETIME_HOUR_MASK', 'mcil345': 'DATE_MASK',
           'mcil345gn': 'DATE_MASK', 'mcil345gnqh': 'DATETIME_HOUR_MASK', 'mcil345qh': 'DATETIME_HOUR_MASK', 'p1': 'DATETIME_MASK',
           'p2': 'DATETIME_MASK', 'pmest': 'native', 'pmestqh': 'native'}
for m, mask in formats.items():
    paired('daily', 'daily', 30000, m + ':' + mask + ':60:shuffled', 1, offset=1100)
