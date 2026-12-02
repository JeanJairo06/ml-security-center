# Integración experimental de T1-EXP-01

F03 v1.2 sigue atendiendo a Laravel mediante el Compose operativo. T1-EXP-01 usa el mismo Dockerfile y las mismas rutas FastAPI en un proyecto Compose, una imagen y una red bridge propios. El único puerto que el experimento publica en WSL es `127.0.0.1:8001`. La configuración predeterminada de la aplicación selecciona F03.

El bundle experimental 1.4 declara `oe4.http.v1`, M02, R0-D y 25 327 características. El cargador incorpora la configuración de inferencia 1.4 de E07 y conserva la validación del manifiesto, los bytes, la representación y el entorno antes de aceptar el modelo. El manifiesto verificado fija la huella de `model.joblib`. El arranque experimental también comprueba la huella de `evidence.json`. Ambos bundles requieren Python 3.13.15, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1 y joblib 1.6.0.

## Preparación en WSL

Desde `~/projects/ml-security-center`, instala una copia de los artefactos autorizados. El bloque comprueba las tres huellas y deja los archivos en modo de solo lectura. El directorio de modelos está excluido de Git y del contexto de construcción de Docker.

```bash
cd ~/projects/ml-security-center
(
  set -euo pipefail
  source_dir=/mnt/c/WorkspaceTesis/ML_SQLi_XSS/models/T1-EXP-01
  dest=inference/models/T1-EXP-01
  mkdir -p inference/models
  test ! -e "$dest"
  stage="$(mktemp -d inference/models/.t1-exp-01.XXXXXX)"
  trap 'rm -rf -- "$stage"' EXIT
  install -m 0444 "$source_dir"/{model.joblib,manifest.json,evidence.json} "$stage"
  (cd "$stage" && sha256sum --check --strict <<'SUMS'
94186667bdfdcd50f713d14581839a6a9e3f16c9dbb59dace9a31f3f41883823  model.joblib
c4e303e8a959b30417e271d8be97c7873528390ce8e943cb7e17a4cee4f3637c  manifest.json
eec3bc0ab503b88ea7d052295ec7daca254c29065acc3751833dbdd2d6597bc1  evidence.json
SUMS
  )
  chmod 0755 "$stage"
  mv -T --no-clobber -- "$stage" "$dest"
  test ! -e "$stage"
)
```

## Arranque y diagnóstico

Con F03 operativo, ejecuta desde la raíz del repositorio:

```bash
docker compose -f compose.experimental.yaml config -q
docker compose -f compose.experimental.yaml up -d --build --wait --wait-timeout 60
docker compose -f compose.experimental.yaml exec -T inference python -m pip check
curl --noproxy '*' -fsS http://127.0.0.1:8001/ready
curl --noproxy '*' -fsS http://127.0.0.1:8001/api/v1/model

python3 diag_compare.py
python3 diag_compare.py --url 'https://biblioteca.example/catalogo/ciencia%20ficcion?q=novelas+breves#coleccion'
```

`diag_compare.py` usa `docker exec` para hacer la inferencia nativa y consultar FastAPI desde el loopback de cada contenedor. Así F03 puede conservar su puerto privado. El diagnóstico toma la ruta y la consulta crudas de cada URL y las incorpora como datos en una observación GET. El host y el fragmento quedan fuera del contrato. Una consulta ausente y una consulta explícitamente vacía conservan estados distintos. Las conexiones HTTP tienen como único destino el loopback de cada contenedor. `--url` se puede repetir. `--baseline-only` comprueba solo F03 y `--f03-container` y `--experimental-container` permiten indicar otros nombres de contenedor.

El informe JSON incluye identidad del modelo, estado HTTP, respuesta, predicción, tiempo de cada llamada nativa y HTTP, y tiempos de procesamiento e inferencia informados por el servicio. Un código de salida 1 indica que alguna identidad o equivalencia nativo/API falló. Una diferencia de etiqueta entre candidatos se reporta en `models_agree` y es independiente de la equivalencia nativo/API. Los tiempos corresponden a observaciones individuales.

Para detener el experimento:

```bash
docker compose -f compose.experimental.yaml down
```

## Comprobaciones del 2 de diciembre de 2026

| Comprobación | Resultado |
| --- | --- |
| Integridad | Las tres huellas originales y de la copia local coincidieron. El cargador rechazó un cambio de un byte en cada archivo de una copia temporal. Las huellas de F03 se mantuvieron. |
| Entorno | `pip check` pasó en la imagen experimental. FastAPI cargó el bundle 1.4 y confirmó 25 327 características. |
| Paridad ordinaria | En cuatro casos incluidos y una URL de entrada, ambos servicios devolvieron HTTP 200 y `benign`. La etiqueta nativa coincidió con FastAPI en 5 de 5 casos por modelo. |
| Regresión de F03 | Pasaron las 10 pruebas existentes de servicio sobre la imagen nueva, en un contenedor temporal con el bundle F03 montado en solo lectura. Los contenedores operativos conservaron sus IDs y estado saludable. |
| Aislamiento | `/ready`, `/api/v1/model` y las cinco clasificaciones respondieron por `127.0.0.1:8001`. La comprobación del mismo puerto por interfaces IPv4 no loopback de WSL falló como se esperaba. |

En esta instalación Docker, una red Compose con `internal: true` permitió el chequeo de salud dentro del contenedor pero impidió la publicación del puerto. La configuración final usa una red bridge separada con el puerto enlazado explícitamente a loopback.

## Diagnóstico de las tres clases

`diag_t1_exp_01.py` toma una muestra reproducible por etiqueta de un JSONL local en formato OE3. Comprueba la huella, el número de filas y el contrato de las observaciones. Ejecuta la inferencia nativa de T1-EXP-01 en un contenedor temporal sin red ni puertos, con el bundle y el conjunto montados en solo lectura. El informe contiene conteos por clase, una matriz de confusión y el tiempo del lote. Las observaciones originales quedan en el conjunto local. Para la comprobación de transporte HTTP usa `diag_compare.py` con las observaciones benignas.

```bash
docker compose -f compose.experimental.yaml build
python3 diag_t1_exp_01.py \
  /mnt/c/WorkspaceTesis/FI06_BenchmarkInputs/entrenamiento_original.jsonl \
  --sha256 e12a7c2a4f0a1a049a831c42e8696267695226958f88f95710ab48dac7e977f3 \
  --rows 126969 --per-class 10
```

El comando usa DS03, el conjunto de entrenamiento de T1-EXP-01. Los conteos permiten comprobar la detección en esa muestra. Para estimar rendimiento fuera de entrenamiento se requiere un conjunto independiente autorizado. El código de salida es 0 cuando hay al menos un acierto en cada clase y 1 cuando falta algún acierto por clase o falla la ejecución. El argumento `--per-class` controla el tamaño de muestra.

Con la semilla 20261202 y diez observaciones por clase, T1-EXP-01 acertó 10/10 en `benign`, 10/10 en `sqli` y 10/10 en `xss`.
