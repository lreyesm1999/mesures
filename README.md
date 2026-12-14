# mesures: cinco optimizaciones internas con paridad exacta

Este fork de [gisce/mesures](https://github.com/gisce/mesures) reúne cinco optimizaciones internas.
Ninguna cambia la API pública ni la salida de los ficheros generados, y cada una vive en su propia
rama creada desde el mismo commit de `master`. La librería original y su README están en el
repositorio de GISCE; esta rama (`contribucion`) solo añade esta documentación y el laboratorio
con el que se midieron los cambios.

> **Límites de la evidencia.** Todos los datos son **sintéticos** y todas las medidas son
> **locales**, tomadas en una sola máquina. No describen el rendimiento en producción ni con
> datos reales de clientes. No hubo acceso a un ERP ni a ficheros reales.

## Commit base

`52fa50e99e9d1fc81d4b9ec9970b214d6e53e167`: «Bump to v3.14.1», la punta de `master` el 14/12/2026.
Ya incluye #110 (optimización de memoria en `to_csv_compat`) y #111. Ninguna rama se solapa con
cambios posteriores ni con PR abiertos en ese momento.

## Las cinco mejoras

| Rama | Qué cambia | Paridad exacta | Suite 2.7 / 3.12 / 3.13 | Medida local (mediana base → rama) |
|---|---|---|---|---|
| [A · `perf/a-medidas-balance`](https://github.com/lreyesm1999/mesures/tree/perf/a-medidas-balance) | `MEDIDAS.reader`: balance `ae − ai` vectorizado cuando `ai`/`ae` son `int64` y la resta cabe en 64 bits. En cualquier otro caso usa el bucle original. | Sí (6/6 escenarios) | 139/139 en las tres | Constructor + `writer()`, 80.000 filas/800 CIL: 5,904 s → 4,104 s (×1,44; 5 pares) |
| [**B** · `perf/b-medidas-export-cil-upr`](https://github.com/lreyesm1999/mesures/tree/perf/b-medidas-export-cil-upr) | `MEDIDAS.writer()` por CIL o UPR: un índice de grupos (`groupby(sort=False).indices`) en lugar de filtrar el DataFrame completo en cada grupo. Si hay etiquetas nulas o que no son `str`, usa el filtrado original. Incluye una prueba de regresión. | Sí (bytes del ZIP idénticos) | 140/140 con la prueba nueva | `writer()`, 80.000 filas/800 CIL, CNMC: 2,427 s → 0,658 s (×3,69; 7 pares) |
| [C · `perf/c-mcil345-balance`](https://github.com/lreyesm1999/mesures/tree/perf/c-mcil345-balance) | `MCIL345`/`MCIL345QH`: balance en dos direcciones vectorizado para `int64` dentro de rango. Solo se activa con pandas 2.3; el resto conserva la ruta escalar. No toca las variantes GN. | Sí (8/8; los 2 casos de desbordamiento fallan con el mismo error que la base) | 139/139 en las tres | Constructor, 32.000 filas: MCIL345 1,633 s → 0,634 s (×2,58); MCIL345QH 1,609 s → 0,625 s (×2,57); 5 pares cada uno |
| [D · `perf/d-daily-windows`](https://github.com/lreyesm1999/mesures/tree/perf/d-daily-windows) | Escritores diarios (F1, F1QH, F3, F5, MCIL345*, P1, P2, PMEST*): ventanas por día seleccionadas con un índice ordenado. Se mantienen los intervalos semiabiertos y el orden original de las filas. Por debajo de 10.000 filas no se construye el índice. | Sí (15/15) | 139/139 en las tres | `writer()`, 75.000 filas/120 días: P1 0,746 s → 0,316 s (×2,36; 5 pares); MCIL345QH 0,660 s → 0,235 s (×2,81; 3 pares) |
| [E · `perf/e-version-prefix`](https://github.com/lreyesm1999/mesures/tree/perf/e-version-prefix) | Versionado: el prefijo `filename.split('.')[0]` se calcula una vez, fuera del bucle que recorre `/tmp`. No hay caché y los filtros no cambian. | Sí (3/3) | 139/139 en las tres | `writer()` P1 de 60 días con 1.200 ficheros ajenos en `/tmp`: 0,297 s → 0,153 s (×1,95; 5 pares) |
| [Conjunto · `validate/combined`](https://github.com/lreyesm1999/mesures/tree/validate/combined) | A + B + C + D + E, solo para validar que conviven. Es idéntico byte a byte a la unión de las cinco ramas. | Sí (7/7) | 140/140 en las tres | Constructor + `writer()`, 80.000 filas/800 CIL: 5,942 s → 2,329 s (×2,55; 5 pares) |

Los escenarios son distintos y **las mejoras no se suman**. En los casos pequeños (menos de
10.000 filas, o pocos grupos) las ratios quedan alrededor de 1,0: no se observó ninguna regresión
de tiempo que se distinga del ruido.

### Detalle del benchmark de B (exportación por CIL/UPR)

Se usó `writer()` solo, alternando base y rama en cada par (el orden se invierte en cada ronda).
Cada ejecución es un proceso nuevo, y el SHA-256 de la evidencia tiene que coincidir en cada par.

| Escenario | Pares | Base | B | Mediana | Ratios por par |
|---|---|---|---|---|---|
| 80.000 filas, 800 CIL, `medidas_cnmc` | 7 | 2,427 s | 0,658 s | ×3,69 | 3,45–3,74 |
| 80.000 filas, 800 UPR, `medidas_cnmc` | 5 | 2,502 s | 0,676 s | ×3,70 | 3,64–3,74 |
| 80.000 filas, 800 CIL, `medidas_ree` | 7 | 6,584 s | 2,472 s | ×2,66 | 1,93–3,94 (ruidoso, ver abajo) |
| 80.000 filas, 800 CIL, constructor + `writer()` | 5 | 5,864 s | 4,079 s | ×1,44 | 1,41–1,44 |
| 1.000 filas, 10 CIL (pequeño) | 7 | 0,011 s | 0,010 s | ×1,12 | 0,96–1,22 |
| 10.000 filas, 2 CIL (pequeño) | 5 | 0,015 s | 0,015 s | ×1,01 | 0,94–1,06 |
| 2.000 filas, 20 UPR, `medidas_ree` (pequeño) | 5 | 0,026 s | 0,024 s | ×1,09 | 1,00–1,11 |
| 3.500 filas, CIL con una etiqueta nula, `medidas_cnmc` (ruta original) | 9 | 0,050 s | 0,051 s | ×0,99 | 0,94–1,08 |

`medidas_ree` comprime cada fichero con bz2 y reescribe en `/tmp` ficheros con el mismo nombre.
Esa ruta tiene mucho ruido de E/S. Un control A/A (la base contra una copia idéntica de sí misma)
dio ratios de 0,71–1,25 en 80.000 filas y de 0,13–5,65 en el caso pequeño con una etiqueta nula.
La mejora de `medidas_ree` en 80.000 filas queda por encima de ese ruido, pero su magnitud es
menos precisa que la de CNMC. En el caso pequeño con etiqueta nula, B ejecuta exactamente el
código original y la medida no permite afirmar ni mejora ni regresión.

## Qué se verificó

- **Suite de GISCE** (`mamba --enable-coverage`, igual que el CI) en contenedores nuevos con
  Python 2.7.18 (pandas 0.24.2, NumPy 1.16.6), 3.12.16 y 3.13.18 (pandas 2.3.3, NumPy 2.5.5).
  Base, cada rama y el conjunto ejecutan los mismos 139 ejemplos sin fallos (140 con la prueba nueva
  de B). Los ficheros de `/tmp` no se contaminan de una ejecución a otra, porque cada una usa un
  contenedor nuevo.
- **Paridad exacta** (`audit.py`): para cada escenario se compara el SHA-256 de los nombres, el
  orden y los bytes de cada fichero dentro del ZIP, más el CSV y los `dtypes` del DataFrame y los
  atributos que el escritor modifica. Si la base lanza una excepción, la rama debe lanzar el mismo
  tipo y mensaje. Los resultados esperados no se cambiaron.
- **B en Python 2.7** (`parity_b_py2.py`): el ZIP es idéntico a la base con etiquetas `str` y
  `unicode` (en 2.7, `unicode` toma la ruta original).
- **Prueba de regresión de B** (`spec/generation_files_spec.py`): filas y orden de cada fichero al
  exportar por CIL y por UPR, en CNMC y REE. La prueba pasa en la base y en la rama.
- **El conjunto** es idéntico byte a byte a la unión de A–E. Al fusionar C y D solo aparecen
  conflictos de adyacencia (una línea de `import` y el final de `utils.py`).

Comportamientos previos que **no** se cambiaron, por quedar fuera del alcance de una optimización
de paridad:
- En `medidas_ree` por CIL, el nombre del fichero no incluye el CIL. El ZIP contiene varias entradas
  con el mismo nombre (`UserWarning: Duplicate name`).
- Construir `MEDIDAS` a partir de una ruta de fichero ya falla en la base (`self.columns` no está
  inicializado cuando se llama a `reader`).

## Entorno

- Anfitrión: Windows 11, Intel Core i9-14900KF, 64 GB de RAM. Docker Desktop 29.9.3 con backend
  WSL2 (máquina virtual con 32 CPU lógicas y 32 GB).
- Imágenes: `python:3.13-slim` y `python:3.12-slim` con `requirements*.txt` del commit base.
  Para 2.7, `ubuntu:22.04` con el mismo procedimiento que `.github/workflows/python2.7-app.yml`.
- Durante las mediciones había otros contenedores sin relación con estas pruebas (bases de datos y
  colas en reposo). Por eso se alterna el orden en cada par y se publican las ratios de cada par.
- Los tiempos son de la operación medida dentro del proceso (`time.perf_counter`). No incluyen
  la generación de datos ni el cálculo de hashes.

## Cómo reproducir

Hace falta Docker y un shell POSIX (`audit.py` usa el módulo `resource`, que solo existe en Unix).

```sh
git clone -b contribucion https://github.com/lreyesm1999/mesures.git mesures-contribucion
cd mesures-contribucion/lab
sh setup_lab.sh                       # clona, crea un árbol por variante y construye las imágenes

# Suite de GISCE en cada variante y versión de Python (como el CI)
sh run_suites.sh py313 py312 py27

# Paridad exacta + tiempos con pares alternados (Python 3.13)
for m in writer balances daily naming combined; do sh run_lab.sh py313 python run_audit.py $m; done
sh run_lab.sh py313 python run_combined.py
sh run_lab.sh py313 python verify_a.py

# Benchmark de B, repetición de los escenarios ruidosos y control A/A
sh run_lab.sh py313 python bench_b.py writer
sh run_lab.sh py313 python bench_b_recheck.py
sh run_lab.sh py313 "cp -r baseline baseline2 && python bench_aa.py"

# Paridad de B en Python 2.7 (comparar las líneas de datos entre árboles)
for t in baseline writer combined; do sh run_lab.sh py27 python parity_b_py2.py $t; done
```

Cada línea JSON de `run_audit.py` incluye `exact: true` solo si el SHA-256 coincidió en todos los
pares. Si no coincide, el script se detiene. Las salidas de esta revisión están en
[`lab/results/`](lab/results/).

## Estado

Las ramas están preparadas para revisión. Solo B se propone como PR a GISCE. Las demás quedan
disponibles por si el equipo las considera útiles.

Licencia: el código de `mesures` es de GISCE-TI (BSD 3-Clause, ver [LICENSE](LICENSE)).
