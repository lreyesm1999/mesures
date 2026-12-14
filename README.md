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
| [A · `perf/a-medidas-balance`](https://github.com/lreyesm1999/mesures/tree/perf/a-medidas-balance) | `MEDIDAS.reader`: balance `ae − ai` vectorizado cuando `ai`/`ae` son `int64` y la resta cabe en 64 bits. En cualquier otro caso usa el bucle original. | Sí (6/6 escenarios) | 140/140 con la prueba nueva | Constructor + `writer()`, 80.000 filas/800 CIL: 5,996 s → 4,223 s (×1,42; 7 pares) |
| [**B** · `perf/b-medidas-export-cil-upr`](https://github.com/lreyesm1999/mesures/tree/perf/b-medidas-export-cil-upr) | `MEDIDAS.writer()` por CIL o UPR: un índice de grupos (`groupby(sort=False).indices`) en lugar de filtrar el DataFrame completo en cada grupo. Si hay etiquetas nulas o que no son `str`, usa el filtrado original. Incluye una prueba de regresión. | Sí (bytes del ZIP idénticos) | 140/140 con la prueba nueva | `writer()`, 80.000 filas/800 CIL, CNMC: 2,427 s → 0,658 s (×3,69; 7 pares) |
| [C · `perf/c-mcil345-balance`](https://github.com/lreyesm1999/mesures/tree/perf/c-mcil345-balance) | `MCIL345`/`MCIL345QH`: balance en dos direcciones vectorizado para `int64` dentro de rango. Solo se activa con pandas 2.3; el resto conserva la ruta escalar. No toca las variantes GN. | Sí (8/8; los 2 casos de desbordamiento fallan con el mismo error que la base) | 141/141 con la prueba nueva | Constructor, 32.000 filas: MCIL345 1,588 s → 0,619 s (×2,57); MCIL345QH 1,555 s → 0,609 s (×2,55); 7 pares cada uno |
| [D · `perf/d-daily-windows`](https://github.com/lreyesm1999/mesures/tree/perf/d-daily-windows) | Escritores diarios (F1, F1QH, F3, F5, MCIL345*, P1, P2, PMEST*): ventanas por día seleccionadas con un índice ordenado. Se mantienen los intervalos semiabiertos y el orden original de las filas. Por debajo de 10.000 filas no se construye el índice. | Sí (15/15) | 140/140 con la prueba nueva | `writer()`, 75.000 filas/120 días: P1 0,719 s → 0,307 s (×2,34); MCIL345QH 0,642 s → 0,222 s (×2,90); 7 pares cada uno |
| [E · `perf/e-version-prefix`](https://github.com/lreyesm1999/mesures/tree/perf/e-version-prefix) | Versionado: el prefijo `filename.split('.')[0]` se calcula una vez, fuera del bucle que recorre `/tmp`. No hay caché y los filtros no cambian. | Sí (3/3) | 139/139 en las tres | `writer()` de 60 días con 1.200 ficheros ajenos en `/tmp`: P1 0,286 s → 0,148 s (×1,93); MCIL345QH 0,274 s → 0,133 s (×2,07); 7 pares cada uno |
| [Conjunto · `validate/combined`](https://github.com/lreyesm1999/mesures/tree/validate/combined) | A + B + C + D + E, solo para validar que conviven. Es idéntico byte a byte a la unión de las cinco ramas. | Sí (7/7) | 144/144 con las cuatro pruebas nuevas | Constructor + `writer()`, 80.000 filas/800 CIL: 5,942 s → 2,329 s (×2,55; 5 pares) |

Los escenarios son distintos y **las mejoras no se suman**. En los casos pequeños (menos de
10.000 filas, o pocos grupos) las ratios quedan alrededor de 1,0: no se observó ninguna regresión
de tiempo que se distinga del ruido.

### Detalle de A, C, D y E

Mismo método que en B: pares alternados, un proceso nuevo por ejecución y el SHA-256 de la
evidencia idéntico en cada par. Los casos pequeños están para comprobar que no hay regresión.

| Rama | Escenario | Pares | Base | Rama | Mediana | Ratios por par |
|---|---|---|---|---|---|---|
| A | Constructor + `writer()`, 80.000 filas, 800 CIL, `medidas_cnmc` | 7 | 5,996 s | 4,223 s | ×1,42 | 1,34–1,46 |
| A | Ídem, `medidas_ree` | 7 | 10,030 s | 7,420 s | ×1,35 | 0,33–1,35 (ruido de bz2/E/S) |
| A | Ídem, 1.000 filas, 10 CIL (pequeño) | 7 | 0,056 s | 0,034 s | ×1,65 | 1,58–1,79 |
| C | Constructor `MCIL345`, 32.000 filas | 7 | 1,588 s | 0,619 s | ×2,57 | 2,35–2,72 |
| C | Constructor `MCIL345QH`, 32.000 filas | 7 | 1,555 s | 0,609 s | ×2,55 | 2,41–2,74 |
| C | Constructor `MCIL345`, 1.200 filas (pequeño) | 7 | 0,064 s | 0,028 s | ×2,27 | 2,19–2,33 |
| D | `writer()` P1, 75.000 filas, 120 días | 7 | 0,719 s | 0,307 s | ×2,34 | 2,32–2,40 |
| D | `writer()` MCIL345QH, 75.000 filas, 120 días | 7 | 0,642 s | 0,222 s | ×2,90 | 2,85–2,94 |
| D | `writer()` P1, 12.000 filas, 5 días (ruta original) | 7 | 0,038 s | 0,037 s | ×1,01 | 0,97–2,20 |
| D | `writer()` P1, 3.000 filas, 2 días (ruta original) | 7 | 0,011 s | 0,011 s | ×1,02 | 0,99–1,07 |
| E | `writer()` P1, 60 días, 1.200 ficheros ajenos en `/tmp` | 7 | 0,286 s | 0,148 s | ×1,93 | 1,78–2,05 |
| E | `writer()` MCIL345QH, ídem | 7 | 0,274 s | 0,133 s | ×2,07 | 2,05–3,37 |
| E | `writer()` P1, 2.400 filas, `/tmp` casi vacío (pequeño) | 7 | 0,016 s | 0,015 s | ×1,05 | 0,99–2,66 |

En D, los escritores con `timestamp` de fecha nativa (F3, PMEST, PMESTQH) producen la misma salida
con el índice activo, pero sin mejora apreciable (×1,01–1,06 en un solo par).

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
  Base, cada rama y el conjunto ejecutan los mismos 139 ejemplos sin fallos. Con las pruebas nuevas
  también pasan todos: 140 en A, B y D, 141 en C y 144 en el conjunto. Los ficheros de `/tmp` no se contaminan de una ejecución a otra, porque cada una usa un
  contenedor nuevo.
- **Paridad exacta** (`audit.py`): para cada escenario se compara el SHA-256 de los nombres, el
  orden y los bytes de cada fichero dentro del ZIP, más el CSV y los `dtypes` del DataFrame y los
  atributos que el escritor modifica. Si la base lanza una excepción, la rama debe lanzar el mismo
  tipo y mensaje. Los resultados esperados no se cambiaron.
- **B en Python 2.7** (`parity_b_py2.py`): el ZIP es idéntico a la base con etiquetas `str` y
  `unicode` (en 2.7, `unicode` toma la ruta original).
- **Pruebas de regresión** (`spec/generation_files_spec.py`), cada una en su rama y todas en el
  conjunto. Cada prueba pasa también en la base, así que no cambia ningún resultado esperado:
  - A: balance `ae − ai` por fila y recorte a 0 solo en REE.
  - B: filas y orden de cada fichero al exportar por CIL y por UPR, en CNMC y REE.
  - C: balance en las dos direcciones por periodo, en MCIL345 y MCIL345QH.
  - D: ficheros diarios de P1 con más de 10.000 filas desordenadas en dos meses (índice activo).
  - E no lleva prueba nueva: no cambia el comportamiento y lo cubren las pruebas de versionado.
- **D con el índice activo** (`parity_d_large.py`): 30.000 filas desordenadas en 60 días, con salida
  idéntica en los 12 escritores diarios.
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

# A, C, D y E: pares alternados (7 por escenario) y paridad de D con el índice activo
for k in A C D E; do sh run_lab.sh py313 python bench_rest.py $k; done
sh run_lab.sh py313 python parity_d_large.py

# Pruebas nuevas sobre la base: copiar el spec de una rama al árbol base y ejecutar la suite
# (p. ej. git -C baseline checkout origin/perf/d-daily-windows -- spec && sh run_suites.sh py313)

# Scripts mínimos de cada PR (comparar el SHA-256 entre la base y cada rama)
sh run_lab.sh py313 "for t in baseline medidas; do PYTHONPATH=\$t python pr_snippets/a.py; done"

# Paridad de B en Python 2.7 (comparar las líneas de datos entre árboles)
for t in baseline writer combined; do sh run_lab.sh py27 python parity_b_py2.py $t; done
```

Cada línea JSON de `run_audit.py` incluye `exact: true` solo si el SHA-256 coincidió en todos los
pares. Si no coincide, el script se detiene. Las salidas de esta revisión están en
[`lab/results/`](lab/results/).

## Estado

Cada rama se propone a GISCE como un PR independiente, con su propia prueba de regresión, script
de reproducción y cifras: A [#113](https://github.com/gisce/mesures/pull/113), B [#112](https://github.com/gisce/mesures/pull/112), C [#114](https://github.com/gisce/mesures/pull/114),
D [#115](https://github.com/gisce/mesures/pull/115) y E [#116](https://github.com/gisce/mesures/pull/116). Se pueden revisar y fusionar en cualquier orden;
solo C y D tienen un conflicto de adyacencia entre sí (una línea de `import` y el final de `utils.py`).
`validate/combined` no se propone: solo demuestra que las cinco conviven.

Licencia: el código de `mesures` es de GISCE-TI (BSD 3-Clause, ver [LICENSE](LICENSE)).
