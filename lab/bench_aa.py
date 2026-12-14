"""Control A/A: la base contra una copia idéntica de sí misma, para medir el ruido del escenario."""
from run_audit import paired
paired('baseline2', 'writer', 3500, 'cil:medidas_ree:50-missing', 9, offset=1100)
paired('baseline2', 'writer', 80000, 'cil:medidas_ree:800', 7, offset=1140)
