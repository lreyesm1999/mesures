"""Repetición con más pares de los escenarios de B con dispersión alta en la primera pasada."""
from run_audit import paired
paired('writer', 'writer', 3500, 'cil:medidas_ree:50-missing', 9, offset=1100)
paired('writer', 'writer', 3500, 'cil:medidas_cnmc:50-missing', 9, offset=1120)
paired('writer', 'writer', 80000, 'cil:medidas_ree:800', 7, offset=1140)
