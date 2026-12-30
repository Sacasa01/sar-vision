# Plan exhaustivo de pruebas reales, evolución incremental y sprint hacia el póster A1

Este documento define el plan de ejecución técnica y verificación científica de `SAR-VISION` partiendo de una regla estricta: **todos los experimentos, tests y figuras del póster y de la memoria trabajan sobre datos reales, íntegros y trazables, sin recortar imágenes incómodas, sin usar copias manipuladas del dataset y sin maquillar métricas cuando un método falle o vaya lento**.

El plan cubre dos horizontes conectados:
1. **El sprint inmediato hasta el póster (`29/12/2026` al `07/01/2027 14:00 UK` y defensa del `13/01/2027`)**, construyendo ya la base definitiva del software (nada de scripts de usar y tirar) para reemplazar las cifras ilustrativas del prototipo A1 por resultados empíricos reales sobre `HERIDAL`.
2. **La evolución incremental del proyecto (`Incrementos I1 a I5`, de diciembre de 2026 a mayo de 2027)**, donde cada fase añade una pieza funcional verificada por su propia batería de tests automatizados y validaciones estadísticas.

## 1. Garantía de autenticidad de datos y prevención de trampas técnicas

### 1.1. Por qué descartamos copias preprocesadas de Roboflow y usamos el archivo académico de Zenodo

Al buscar `HERIDAL` en internet aparecen decenas de copias subidas por estudiantes a portales como Roboflow Universe. Usar cualquiera de esas copias arruinaría la validez científica del TFG por dos motivos comprobables:
* Muchas copias han sido **pre-redimensionadas a `640x640` o `1024x1024`** al exportarlas. Si partes de una imagen ya reducida, `SAHI` no puede recuperar los `15 a 40 píxeles` originales de la persona y toda la comparativa queda invalidada.
* Otras copias **cortaron primero las fotos en teselas y después repartieron las teselas al azar** entre `train`, `valid` y `test`. Eso mete teselas vecinas de la misma foto de montaña en entrenamiento y en test (*data leakage* masivo), inflando artificialmente el `mAP` por encima del `95%` con resultados falsos.

Para trabajar con el dataset intacto utilizaremos exclusivamente las entregas académicas depositadas en **Zenodo** por el equipo de *Aalto University* (`Accenture/AIR`, Pyrrö et al., 2021) a partir del `HERIDAL` original de *University of Split* (Božić-Štulić et al., 2019):

| Recurso oficial verificable | DOI / Registro Zenodo | Tamaño real y hash oficial | Licencia y uso en `SAR-VISION` |
| :--- | :--- | :--- | :--- |
| **Dataset `HERIDAL` completo en formato PASCAL VOC nativo** | `10.5281/zenodo.5662351` (`heridal_keras_retinanet_voc.zip`) | **`7.926,7 MB`** (`~7,74 GB`)<br>`md5:c2b625ae986898a870b9d8a907aefe45` | `CC BY 3.0`. Imágenes aéreas originales a resolución nativa (`4000x3000` px), etiquetas XML intactas y separación original `trainImages` / `testImages`. |
| **Vídeos reales de rescate con drones (`VAPEPA`, Finlandia)** | `10.5281/zenodo.5662512` | Verificado por checksum MD5 en descarga | `CC BY 4.0`. Vídeos reales grabados con dron por el Servicio Voluntario de Rescate Finlandés (`VAPEPA`), ideales para probar el pipeline de vídeo continuo y cubrir la contingencia `R1/R2`. |
| **Carpeta de imágenes aéreas de demostración SAR** | `10.5281/zenodo.5662638` (`test.zip`) | **`24,2 MB`**<br>`md5:eb188e27d413bc2445247ef294d9a5fa` | `CC BY 4.0`. Lote ligero de imágenes reales de alta resolución para validar el pipeline y los tests de integración en segundos mientras baja el ZIP completo de `7,74 GB`. |

### 1.2. Aislamiento físico fuera de OneDrive para evitar bloqueos de disco y red

Tu carpeta de trabajo actual (`C:\Users\barri\OneDrive\Desktop\TFG`) vive dentro de **Microsoft OneDrive**. Si descomprimimos ahí `7,74 GB` del ZIP bruto, generamos otros `10 a 12 GB` de teselas de entrenamiento e instalamos un entorno `.venv` de `4 GB` con PyTorch CUDA, OneDrive intentará subir más de `22 GB` y decenas de miles de archivos pequeños a la nube mientras entrenas. Eso bloquea descriptores de archivo en Windows, ralentiza la lectura del SSD durante el entrenamiento y agota tu cuota de OneDrive.

Aplicaremos desde el minuto uno una separación limpia:
* **Dentro de `C:\Users\barri\OneDrive\Desktop\TFG` (versionado en Git):** código fuente (`src/`), tests (`tests/`), scripts (`scripts/`), archivos YAML (`configs/`), manifiestos ligeros de hashes (`heridal-splits-manifest.json`), tablas CSV/JSON de resultados (`results/`), gráficas a 300 DPI, póster (`poster/`), memoria (`thesis/`) y documentación ética (`ethics/`).
* **Fuera de OneDrive, en disco local NVMe (`C:\Users\barri\sar-vision-local\`, donde tienes `1.160 GB` libres verificados en `C:`):**
  * Entorno virtual Python 3.12 gestionado por `uv` mediante variable de entorno `UV_PROJECT_ENVIRONMENT=C:\Users\barri\sar-vision-local\.venv`.
  * Almacén de datos pesados en `C:\Users\barri\sar-vision-local\data\` (`raw/heridal/`, `processed/`, `vapepa-videos/`, `weights/`, `map-tiles/`), referenciado desde `configs/local-paths.yaml` (o variable `SAR_VISION_DATA_DIR`).

### 1.3. Reglas de honestidad experimental contra el autoengaño

Cinco reglas gobiernan todos los experimentos del proyecto desde hoy hasta mayo:
1. **El conjunto `test` oficial de `HERIDAL` es sagrado:** no se elimina ninguna imagen borrosa, a contraluz, con bosque cerrado ni vacía (sin personas). Tampoco se corrige a mano ninguna caja XML de `test`. Se evalúa exactamente sobre las mismas imágenes de test que usaron Božić-Štulić et al. (2019), Marušić et al. (2018) y Pyrrö et al. (2021) (`Accenture/AIR`), para que la comparación en el póster y en el Capítulo 6 sea justa al cien por cien.
2. **Prohibido ajustar umbrales mirando `test`:** el umbral de confianza (`conf`), el umbral IoU/IOS de fusión de teselas y el peso cromático $\alpha$ se calibran exclusivamente sobre `val` (extraído por agrupación geográfica/vuelo desde `trainImages`). Una vez elegidos en `val`, se aplican una sola vez sobre `test`.
3. **Reportar sin miedo cuándo falla un modelo preentrenado en COCO:** un `YOLOv11` estándar (`yolo11n.pt` o `yolo11s.pt` con pesos COCO) fue entrenado con fotos hechas a la altura de los ojos, no con personas de `20 píxeles` vistas en picado a `80 metros`. Al pasarlo en *full-frame* `640x640` sobre `HERIDAL`, su *recall* real suele ser muy bajo (a menudo inferior al `15% o 25%`). Mostrar ese dato real junto al salto al aplicar `SAHI` y al hacer *fine-tuning* sobre parches aéreos de `HERIDAL train` cuenta una historia científica auténtica y muy potente ante el tribunal.
4. **Reportar el coste real en FPS y latencia:** dividir una imagen `4000x3000` en 63 teselas `640x640` multiplica por más de cincuenta la carga respecto a una sola pasada *full-frame*. Si `YOLOv11s` pasa de `45 FPS` en *full-frame* a `2 a 6 FPS` con `SAHI` sin optimizar en tu `RTX 4050`, publicaremos ese número exacto en el póster. Lejos de perjudicarte, ese cuello de botella real justifica por qué en enero y febrero hace falta tu módulo de inferencia por lotes y cuantización `FP16 / ONNX / TensorRT`.
5. **Comparación en igualdad de falsas alarmas:** además de `mAP@50`, siempre mediremos las curvas completas *Precision-Recall* y *Victim Recall vs False Positive Rate (FP/imagen)*, para que ningún modelo gane *recall* a base de inundar al rescatista con cincuenta falsas alarmas por foto.

## 2. Evolución incremental del proyecto (Incrementos I1 a I5)

En lugar de programar todo de golpe y rezar al final, el sistema crece en **cinco incrementos cerrados**. Cada incremento termina con software ejecutable, tests en verde y artefactos reutilizables para el siguiente bloque.

```mermaid
flowchart LR
    I1["Incremento I1 (29-30 Dic)\nEntorno local + HERIDAL real\nAuditoría + Split SHA-256\nTests Capa 1"] --> I2["Incremento I2 (31 Dic - 06 Ene)\nBaseline Full-Frame vs SAHI\nFine-tuning en RTX 4050\nPóster A1 con datos reales (07/01)"]
    I2 --> I3["Incremento I3 (14 Ene - 05 Feb)\nAblation completo SAHI\nBonus cromático HSV y CIE Lab\nCurva dual Recall vs FPR"]
    I3 --> I4["Incremento I4 (06 Feb - 25 Feb)\nLotes de teselas en GPU\nExport FP16, ONNX y TensorRT\nTests de paridad numérica"]
    I4 --> I5["Incremento I5 (26 Feb - Abr)\nTelemetría EXIF / DJI SRT\nDashboard Streamlit Offline Air-Gap\nValidación vídeo VAPEPA / Campo"]
```

### Resumen de qué construye y qué demuestra cada incremento

* **Incremento I1 (Cimientos y Datos Auténticos, antes del póster):** inicializa `pyproject.toml` con `uv` (`Python 3.12.13` + PyTorch `cu124`), verifica `CUDA` en tu `RTX 4050 (6 GB)`, descarga el `HERIDAL` oficial de Zenodo verificando su MD5, ejecuta el script de auditoría física (`audit-dataset.py`), separa `train` y `val` por secuencias de vuelo manteniendo intacto el `test` oficial, congela `configs/heridal-splits-manifest.json` y genera las teselas de entrenamiento solo para `train` y `val`.
* **Incremento I2 (Motor de Detección Base y Entrega del Póster A1, antes del `07/01`):** implementa `FullFrameYoloDetector`, `SahiTiledDetector` y el evaluador científico con intervalos *bootstrap* al 95% (`sar_vision.evaluation`). Ejecuta primero la comparativa *Zero-Shot COCO* y a continuación entrena `YOLOv11n` y `YOLOv11s` sobre los parches reales de `HERIDAL train` en tu `RTX 4050` (`batch=8`, `amp=True`). Evalúa sobre el `test` oficial de `4000x3000` píxeles, extrae recortes reales de aciertos y fallos, actualiza `poster_copy.json` y las figuras `Figure 1` y `Figure 2` con datos 100% reales y deja subido el `.pptx` definitivo a Blackboard antes del `07/01/2027 14:00 UK` (enviando en paralelo el `ETHICS-REVIEW-FORM` a Victor).
* **Incremento I3 (Ablation Profundo y Verificación Cromática Dual, tras la defensa del `13/01`):** amplía `SAHI` probando tamaños de tesela (`512`, `640`, `1024`), solapamientos (`15%`, `25%`, `35%`) y fusión `NMS` frente a `GreedyNMM (IOS)`. Añade el paquete `sar_vision.chromatic` (`HSV` y `CIE Lab` con recorte interior de torso al `15%`), mide la curva dual exigida por Victor (*Victim Recall vs False Positive Rate*) separando víctimas con ropa llamativa frente a ropa oscura/neutra, e incorpora como prueba exploratoria opcional (`Exp 7`) el comparador multimodal con `CLIP / SigLIP`.
* **Incremento I4 (Aceleración Edge en GPU Portátil, febrero):** sustituye la inferencia secuencial tesela a tesela de `SAHI` por un motor propio de inferencia por lotes (`batch=16` teselas simultáneas en GPU) y exporta los pesos entrenados a `FP16`, `ONNX Runtime GPU` y `TensorRT (.engine)` en tu `RTX 4050`, midiendo la ganancia real en `FPS` y ahorro de `VRAM` sin caída apreciable de `mAP@50`.
* **Incremento I5 (Geolocalización, Mando Offline y Pruebas de Vídeo/Campo, finales de febrero a abril):** añade los lectores reales de `EXIF/XMP` y subtítulos `.SRT` de DJI, la proyección geométrica `Pinhole` a `WGS84`, el servidor local `127.0.0.1` de teselas topográficas cacheadas, la interfaz `Streamlit + Folium` con cola de confirmación humana (`PENDING / CONFIRMED / REJECTED`), la exportación `GPX 1.1` y `GeoJSON`, y la validación de extremo a extremo sin red sobre vídeos reales de rescate (`VAPEPA` y vuelos propios si AESA y el comité de ética están aprobados antes del `17/03/2027`).

## 3. Catálogo exhaustivo de pruebas y tests reales (4 capas, 28 suites verificables)

Ningún test del repositorio utilizará aserciones vacías ni mocks que falsifiquen la lógica bajo prueba. Los tests rápidos unitarios usan tensores e imágenes controladas con geometría exacta conocida de antemano (donde sabemos al subpíxel cuál debe ser la respuesta matemática), mientras que los tests de datos, integración y validación científica se ejecutan directamente sobre las imágenes `4000x3000`, etiquetas XML, vídeos `.mp4` y GPU física de tu portátil.

En `pytest` separaremos marcadores claros (`@pytest.mark.unit`, `@pytest.mark.data_real`, `@pytest.mark.gpu_real`, `@pytest.mark.airgap`) para poder correr los unitarios en 3 segundos tras cada cambio y la suite completa con GPU y datos reales antes de cada commit importante.

### Capa 1: Tests de integridad y autenticidad del dataset (`tests/data_integrity/`)

Estos tests garantizan ante cualquier revisor que `HERIDAL` es auténtico, conserva su resolución nativa y carece de fugas entre particiones:

| ID | Test (`pytest`) | Qué comprueba sobre los archivos reales en disco | Criterio estricto de paso (Pass / Fail) | Incremento |
| :-: | :--- | :--- | :--- | :-: |
| **T-DAT-01** | `test_zenodo_archive_checksum` | Calcula el hash `MD5` del archivo descargado `heridal_keras_retinanet_voc.zip` antes de extraerlo. | Coincidencia exacta bit a bit con `c2b625ae986898a870b9d8a907aefe45` publicado en Zenodo `5662351`. | **I1** |
| **T-DAT-02** | `test_native_high_resolution_images` | Abre el 100% de las imágenes `.jpg` extraídas de `HERIDAL` verificando cabecera, canales RGB y dimensiones $(W, H)$. | `0` archivos corruptos o truncados; verifica que las imágenes mantienen resolución aérea nativa de alta definición (ej. `4000x3000` px) y ninguna ha sido pre-escalada a `640x640`. | **I1** |
| **T-DAT-03** | `test_voc_xml_boxes_physical_validity` | Parsea todos los archivos `.xml` Pascal VOC de `trainImages` y `testImages` y audita cada `<bndbox>`. | Todas las cajas cumplen $0 \le x_{\min} < x_{\max} \le W$ y $0 \le y_{\min} < y_{\max} \le H$, sin valores `NaN`, negativos ni áreas cero. Registra el conteo exacto de cajas descartadas si existiera alguna errata de origen en el XML. | **I1** |
| **T-DAT-04** | `test_negative_empty_frames_preserved` | Cuenta cuántas imágenes reales de `val` y `test` tienen `0` personas anotadas. | Confirma que las imágenes vacías reales están presentes en el manifiesto y en el bucle de evaluación (nunca filtradas), garantizando una medición honesta de falsos positivos en monte vacío. | **I1** |
| **T-DAT-05** | `test_zero_leakage_across_splits` | Cruza `train`, `val` y `test` en `configs/heridal-splits-manifest.json` por ruta, nombre base, hash `SHA-256` del contenido binario y prefijo de secuencia/localización de vuelo. | Intersección estrictamente vacía ($\emptyset$) entre los tres conjuntos en las cuatro claves. Ni una foto repetida ni dos fotos consecutivas de la misma ráfaga repartidas entre `train` y `val`. | **I1** |
| **T-DAT-06** | `test_official_test_set_untouched` | Audita la partición `test` del manifiesto frente a la carpeta original `testImages` de `HERIDAL` y revisa `data/processed/`. | El `100%` de archivos de `testImages` coincide en recuento y `SHA-256` con la partición `test`, y **no existe ninguna carpeta de teselas pre-recortadas para `test`** en disco. | **I1** |
| **T-DAT-07** | `test_voc_to_yolo_roundtrip_precision` | Convierte todas las cajas reales XML de `train` a formato YOLO normalizado `(cx, cy, w, h)` con 6 decimales y las proyecta de vuelta a píxeles $(x_1, y_1, x_2, y_2)$. | Error máximo absoluto tras ida y vuelta $< 0.5\text{ px}$ en el `100%` de las cajas reales del dataset, y todas las coordenadas normalizadas dentro de $[0.0, 1.0]$. | **I1** |

### Capa 2: Tests unitarios de geometría, métricas y color (`tests/unit/`)

Verifican que nuestras ecuaciones y algoritmos no contienen bugs silenciosos que regalen o quiten puntos:

| ID | Test (`pytest`) | Qué comprueba exactamente | Criterio estricto de paso (Pass / Fail) | Incremento |
| :-: | :--- | :--- | :--- | :-: |
| **T-UNI-01** | `test_tile_grid_full_canvas_coverage` | Genera la rejilla de teselas (`512`, `640`, `1024` con overlaps `0.15`, `0.20`, `0.25`, `0.35`) sobre lienzos `4000x3000` y `3840x2160` (4K vídeo) y acumula una máscara booleana de píxeles cubiertos. | El `100.0%` de los píxeles del fotograma es cubierto por al menos 1 tesela (incluidas las esquinas derecha e inferior mediante ajuste del último *stride*), y todas las teselas miden exactamente `tileSize x tileSize`. | **I2** |
| **T-UNI-02** | `test_seam_boundary_box_merging` | Sitúa una persona de `24x32 px` justo sobre la frontera entre dos teselas solapadas (`x = 630..654`), simulando dos detecciones parciales/solapadas al proyectar de coordenadas de tesela a coordenadas globales `4000x3000`. | La traslación local a global clava el píxel exacto y `GreedyNMM (IOS)` fusiona ambas predicciones en `1` única caja que envuelve al objetivo sin dejar duplicados (cero falsos positivos fantasma en las costuras). | **I2** |
| **T-UNI-03** | `test_strict_one_to_one_iou_matching` | Prueba el motor de métricas (`sar_vision.evaluation`) contra casos trampa conocidos: (a) 2 predicciones sobre 1 sola persona real; (b) 1 predicción grande cubriendo 2 personas juntas; (c) predicciones en fotograma vacío. | En (a) cuenta exactamente `1 TP` y `1 FP` (jamás `2 TP`); en (b) asigna como máximo `1 TP` y `1 FN`; en (c) cuenta todos los disparos como `FP` y `Recall` permanece bien definido sin división por cero. | **I2** |
| **T-UNI-04** | `test_tile_dataset_truncation_filter` | Corta una imagen con cajas que quedan partidas en el borde de una tesela conservando el `10%`, `34%`, `36%` y `100%` de su área original. | El generador de teselas de entrenamiento descarta las cajas con visibilidad `< 35%` (evitando enseñar a YOLO piernas sueltas de 3 píxeles como persona completa) y conserva las `>= 35%` recortadas limpiamente al borde de la tesela. | **I2** |
| **T-UNI-05** | `test_chromatic_non_destructive_invariants` | Evalúa la fórmula $s_{\text{final}} = \min(1, s_{\text{yolo}} + \alpha \cdot r_{\text{chroma}} \cdot (1 - s_{\text{yolo}}))$ en 500 combinaciones de puntajes, perfiles de color y parches negros, grises, marrones, verdes y naranjas. | Cumple siempre: (1) $s_{\text{final}} \ge s_{\text{yolo}}$ (nunca destruye confianza); (2) con $\alpha = 0$ o ropa negra/gris ($r_{\text{chroma}} = 0$), $|s_{\text{final}} - s_{\text{yolo}}| < 10^{-7}$; (3) $s_{\text{final}} \le 1.0$. | **I3** |
| **T-UNI-06** | `test_torso_inset_floor_on_tiny_targets` | Aplica el recorte interior del `15%` por borde sobre cajas diminutas de `10x12 px`, `15x25 px` y `30x40 px`. | Ningún recorte colapsa a dimensión `0` o `1`; se respeta siempre una ventana central mínima de `4x4 px` dentro de la imagen sin salirse de bordes. | **I3** |
| **T-UNI-07** | `test_cielab_shadow_stability_vs_hsv` | Toma un recorte real de chaqueta roja/naranja de rescate y le aplica un oscurecimiento realista de sombra de ladera (multiplicador de luminancia `0.45x` en espacio lineal). | Verifica cuantitativamente que la caída relativa de `chromaticScore` en `CIE Lab` (plano `a*, b*`) es menor que en `HSV` estándar con umbral fijo de `Value`. | **I3** |
| **T-UNI-08** | `test_pinhole_gps_projection_and_west_sign` | Proyecta detecciones desde metadatos `EXIF` y bloques `DJI .SRT` reales/controlados en coordenadas de España (latitud Norte `+40.78°`, longitud Oeste `-3.98°` en Guadarrama) y Croacia (`+43.51°`, `+16.44°` en `HERIDAL`) con giros de `yaw` de `0°, 90°, 180°, 270°`. | El centro óptico en nadir cae a `< 0.01 m` del GPS del dron; la longitud Oeste conserva signo negativo; un objetivo desplazado a la derecha del frame con `yaw = 0°` (Norte) aumenta longitud Este y con `yaw = 90°` (Este) disminuye latitud Norte. | **I5** |
| **T-UNI-09** | `test_gpx_and_geojson_standards_compliance` | Exporta detecciones confirmadas y descartadas, y re-parsea los archivos resultantes con `gpxpy` y `geojson`. | Solo se exportan las alertas `CONFIRMED` (o filtradas expresamente); el XML `GPX 1.1` es válido y usa `(lat, lon)`, mientras que `GeoJSON` cumple RFC 7946 usando `[lon, lat]` con `uncertaintyRadiusMeters` en `properties`. | **I5** |

### Capa 3: Tests de integración real en tu RTX 4050, paridad Edge y Air-Gap (`tests/integration/`)

Prueban los componentes ensamblados sobre tu hardware físico y con archivos reales:

| ID | Test (`pytest`) | Qué ejecuta de verdad | Criterio estricto de paso (Pass / Fail) | Incremento |
| :-: | :--- | :--- | :--- | :-: |
| **T-INT-01** | `test_rtx4050_cuda_memory_stability` | Carga `YOLOv11s` en `cuda:0` (`RTX 4050 6 GB`) y procesa 15 imágenes reales `4000x3000` seguidas con teselado `SAHI 640`, midiendo `torch.cuda.max_memory_allocated()` en cada iteración. | Pico de VRAM `< 4.500 MB` (holgura segura dentro de los `6.141 MB` de tu gráfica) y crecimiento de memoria residual entre el frame 3 y el frame 15 `< 25 MB` (cero *memory leaks*). | **I2** |
| **T-INT-02** | `test_reproducible_benchmark_run` | Lanza dos veces seguidas `run-benchmark.py` con `seed=42` sobre un lote fijo de 10 imágenes reales de la carpeta demo de Zenodo (`5662638`). | Los dos archivos JSON de salida coinciden en `Precision`, `Recall`, `F1` y `mAP@50` con diferencia `< 10^{-5}`, y registran hash de commit Git, modelo de GPU y versión de librerías. | **I2** |
| **T-INT-03** | `test_batched_sahi_equivalence` | Ejecuta inferencia troceada sobre 10 imágenes `4000x3000` reales de `val` comparando ejecución tesela a tesela (`batch=1`) contra nuestro motor agrupado (`batch=16` teselas por llamada CUDA). | Concordancia de recuento de cajas `>= 99%`, IoU medio entre cajas homólogas `> 0.99` y reducción medible del tiempo total por fotograma en `batch=16`. | **I4** |
| **T-INT-04** | `test_fp16_onnx_tensorrt_accuracy_parity` | Exporta el modelo entrenado a `ONNX FP16` y `TensorRT FP16 (.engine)` en tu `RTX 4050` y evalúa los tres motores sobre 40 imágenes reales de `val`. | La diferencia absoluta $|\text{mAP@50}_{\text{FP32}} - \text{mAP@50}_{\text{FP16}}|$ es `<= 0.5` puntos porcentuales y la velocidad en `FPS` mejora respecto a PyTorch `FP32`. | **I4** |
| **T-INT-05** | `test_vapepa_real_video_ingestion` | Procesa un fragmento real de 150 fotogramas del vídeo aéreo de rescate `VAPEPA` (`Zenodo 5662512`), extrayendo muestras a cadencia configurable (ej. `1` o `2` frames/segundo de vídeo) y generando recortes de candidatos. | Decodificación `OpenCV` sin caída de frames, tiempos por frame registrados y generación limpia del paquete de evidencias visuales para el dashboard. | **I5** |
| **T-INT-06** | `test_strict_offline_airgap_execution` | Bloquea mediante `monkeypatch` de `socket.socket.connect` y `socket.create_connection` cualquier destino distinto de `127.0.0.1` / `::1`, y ejecuta carga de pesos locales, inferencia `SAHI`, ponderación cromática, renderizado de mapa con teselas locales y exportación `GPX/GeoJSON`. | `0` excepciones de red bloqueada. Si `Ultralytics` intenta enviar telemetría, comprobar actualizaciones en GitHub o bajar una fuente/tesela externa, el test falla y nos obliga a desactivar esa llamada antes de dar el módulo por válido. | **I2 / I5** |

### Capa 4: Validaciones científicas y estadísticas anti-sesgo (`tests/scientific_validation/`)

Son las comprobaciones que convierten tu código en investigación de **First Class (>70%)** conforme a `ml-best-practices`:

| ID | Validación científica | Cómo evita conclusiones engañosas | Salida directa para Póster / Memoria | Incremento |
| :-: | :--- | :--- | :--- | :-: |
| **T-SCI-01** | **Contraste cruzado de nuestro evaluador contra librería oficial** | Compara las cifras de `Precision`, `Recall` y `mAP@50` calculadas por `sar_vision.evaluation` frente al evaluador oficial de `pycocotools` / `ultralytics` sobre el mismo archivo de predicciones reales. | Certifica con tolerancia `< 0.2%` que no hay errores de interpolación en el área bajo la curva Precision-Recall. | **I2** |
| **T-SCI-02** | **Intervalos de confianza al 95% por *Bootstrapping* (`N = 1.000`)** | Remuestrea con reemplazo 1.000 veces las imágenes reales del conjunto `test` completo (incluyendo vacías) y reporta cada métrica como `Media [IC 95% inf, IC 95% sup]` más test de permutación/bootstrap pareado entre `Full-Frame` y `SAHI`. | Barras de error reales en `Figure 1` y `p-value` empírico que demuestra significación estadística real. | **I2** |
| **T-SCI-03** | **Calibración de umbral en `val` y métrica `Recall @ Fixed FPR`** | Halla en `val` el umbral de confianza que maximiza `F1` (o fija una tasa tolerable de falsas alarmas, ej. `0.25` y `0.50 FP/imagen`) para **cada método por separado** antes de tocar `test`. | Impide favorecer a `SAHI` por usar un umbral más permisivo que `Full-Frame`. Compara manzanas con manzanas. | **I2 / I3** |
| **T-SCI-04** | **Desglose honesto por tamaño real en píxeles (*Slice Error Analysis*)** | Agrupa todos los objetivos reales de `HERIDAL test` por tamaño $\sqrt{w \cdot h}$ en `< 15 px`, `15-25 px`, `25-40 px` y `> 40 px`, y calcula el `Recall` real de cada modelo en cada franja. | Demuestra con números exactos en qué tamaño en píxeles se hunde `Full-Frame` y hasta qué límite físico aguanta `SAHI`. | **I2 / I3** |
| **T-SCI-05** | **Auditoría obligatoria de casos de fallo reales (*Failure Modes Grid*)** | Selecciona automáticamente del conjunto `test` los `6` falsos negativos de mayor visibilidad perdida y los `6` falsos positivos de mayor confianza errónea. | Cuadrícula honesta de errores reales (sombras cerradas de pinar, caliza brillante, personas tumbadas ocultas) lista para responder al tribunal en el Q&A y brillar en el Capítulo 6. | **I2 / I3** |
| **T-SCI-06** | **Desglose temporal sincrónico CPU + GPU (*Warm-up* + `cuda.synchronize`)** | Descarta las primeras `20` iteraciones de calentamiento de CUDA, sincroniza relojes de GPU y mide por separado: `t_io_decode`, `t_slicing`, `t_gpu_forward` y `t_nms_merge`, junto a `VRAM peak MB`. | Tabla transparente de tiempos reales que explica dónde se va cada milisegundo al procesar una foto `4000x3000`. | **I2 / I4** |

## 4. Plan táctico día por día para entregar el Póster A1 con datos 100% reales (`29/12` al `13/01`)

Estamos a **martes `29/12/2026`** y la subida digital en Blackboard/Turnitin cierra el **jueves `07/01/2027` a las `14:00 hora UK` (`15:00 España`)**. No necesitamos tener programados ni el dashboard `Streamlit` ni `TensorRT` antes del 7 de enero (ambos pertenecen legítimamente a la sección *"5. Where Next?"* del póster, tal como contempla tu *Baseline Project Plan*).

Lo que **sí** vamos a cerrar al 100% con rigor real antes del 7 de enero son los **Incrementos `I1` e `I2`**:

### Día 1 y Día 2 (`29/12` y `30/12/2026`): Entorno local, descarga verificada de `HERIDAL` y Capa 1 de tests
1. Crear `C:\Users\barri\sar-vision-local\` fuera de OneDrive, inicializar `pyproject.toml` en `C:\Users\barri\OneDrive\Desktop\TFG` fijando `Python 3.12.13` e índice `pytorch-cu124`, y verificar que `torch.cuda.get_device_name(0)` detecta tu `NVIDIA GeForce RTX 4050 Laptop GPU`.
2. Descargar de forma desatendida `heridal_keras_retinanet_voc.zip` (`Zenodo 5662351`, `7,74 GB`) y el lote ligero `Zenodo 5662638` en `C:\Users\barri\sar-vision-local\data\raw\`, comprobando automáticamente su checksum `MD5` (`T-DAT-01`).
3. Ejecutar `scripts/audit-dataset.py` y `scripts/prepare-heridal.py` para auditar todas las imágenes y XML reales, construir la separación limpia `train / val` por secuencias de vuelo respetando intacto `testImages`, guardar `configs/heridal-splits-manifest.json` y generar las teselas `640x640` solo para `train` y `val`.
4. Correr y dejar en verde toda la **Capa 1 (`T-DAT-01` a `T-DAT-07`)** más los unitarios geométricos **`T-UNI-01` a `T-UNI-04`**.

### Día 3 y Día 4 (`31/12/2026` y `01/01/2027`): Entrenamiento real en tu RTX 4050 y Benchmark `Full-Frame` vs `SAHI`
1. Implementar `FullFrameYoloDetector`, `SahiTiledDetector` y el evaluador científico auditado contra `pycocotools/ultralytics` (`T-SCI-01`).
2. **Experimento Real A (Off-the-Shelf COCO):** evaluar `yolo11s.pt` sin reentrenar en modo `Full-Frame (640)` vs `SAHI (teselas 640, overlap 0.20)` sobre `val` y `test` para cuantificar la limitación real de un modelo terrestre estándar visto desde el aire.
3. **Experimento Real B (Domain-Adapted `HERIDAL`):** entrenar `yolo11n` y `yolo11s` sobre los parches nativos `640x640` de `HERIDAL train` en tu `RTX 4050` (`epochs=35..50`, `batch=8`, `amp=True`, parada temprana sobre `val`; tiempo estimado en tu gráfica: `~1,5 a 3 horas` desatendidas). *(Puerta de seguridad: si quisiéramos probar `imgsz=1280` o más épocas sin ocupar el portátil, lanzamos el mismo script con el mismo manifiesto en Colab/Kaggle y bajamos los pesos `.pt` para medir los FPS reales en tu `RTX 4050`).*
4. Evaluar una única vez sobre el **`HERIDAL test` oficial intacto (`4000x3000` px)** las configuraciones finales:
   * `YOLOv11s Full-Frame (640)`
   * `YOLOv11s Full-Frame (1280)`
   * `YOLOv11s + SAHI (640x640, overlap 20%, GreedyNMM)`
   * *(Opcional si el entrenamiento termina holgado el día 1)* Primera pasada del prototipo real `CIE Lab` calibrado en `val` para llevar también un dato preliminar real del filtro cromático; si preferimos dejar el filtro cromático entero para enero tal como marca la tarea `3.3` de tu Gantt (`08/01 - 19/01/2027`), en el póster reportamos únicamente los resultados 100% reales `Full-Frame 640 vs Full-Frame 1280 vs SAHI 640` frente a los baselines publicados en literatura (`Faster R-CNN` / `Accenture AIR`) y dejamos el filtro cromático en `Where Next?`. **Cero datos inventados en ambos casos.**

### Día 5 y Día 6 (`02/01` y `03/01/2027`): Validaciones científicas (`T-SCI-01..06`) y figuras reales a 300 DPI
1. Calcular los intervalos de confianza *bootstrap* al 95% (`T-SCI-02`), el desglose de `Recall` por tamaño en píxeles (`<15`, `15-25`, `25-40`, `>40 px`, `T-SCI-04`) y la tabla real de `FPS / ms por frame / MB de VRAM` (`T-SCI-06`).
2. Extraer automáticamente del conjunto `test` real la comparativa visual lado a lado para **`Figure 2` del póster**: una fotografía real `4000x3000` de `HERIDAL` (citando `"Image from HERIDAL test set, Božić-Štulić et al. (2019), CC BY 3.0"`) donde `Full-Frame` no detecta al senderista diminuto y `SAHI` lo localiza con su lupa real ampliada `4x`.
3. Subir el código limpio, los tests en verde y el `README.md` inicial a tu repositorio real de **GitHub** (`gh repo create`) para que el código QR del póster apunte a un repositorio vivo y verificable por el tribunal.

### Día 7 y Día 8 (`04/01` y `05/01/2027`): Cierre del Póster A1 definitivo y formulario de Ética
1. Sustituir en `poster/poster_copy.json` y `poster/generate_assets.py` todos los valores ilustrativos y etiquetas `PROTOTYPE` por las cifras empíricas reales de `results/`, actualizar el QR a la URL real del repositorio y regenerar `SAR_VISION_Poster_A1_Prototype.pptx` (renombrado a versión final de entrega) y su `.pdf` de imprenta a 300 DPI.
2. Pasar una auditoría final automática y visual idéntica a la del prototipo (1 página A1 `84,1 x 59,4 cm`, tipografías `>= 20 pt`, referencias Harvard intactas, declaración `AIAS Level 2` y cero textos cortados).
3. Dejar rellenado el borrador de `ETHICS-REVIEW-FORM-Taught-Programmes-0924.docx` listo para enviar por correo a Victor Deutsch.

### Día 9 (`06/01` Reyes y `07/01/2027` Entrega Oficial) + Preparación de Defensa (`08/01` al `13/01`)
* **Martes `06/01/2027` (festivo en Madrid, copisterías cerradas):** revisión tranquila en casa y **subida anticipada a Blackboard / Turnitin** la tarde del `06/01` o la mañana del **`07/01` antes de las `11:00 España`** (tres horas largas antes del cierre oficial de las `14:00 UK / 15:00 España`).
* **Viernes `08/01` o lunes `11/01/2027`:** llevar el `.pdf` A1 a imprimir en papel satinado/mate de `170-200 g/m²` en copistería en Madrid y recogerlo en tubo rígido.
* **Martes `12/01` y miércoles `13/01/2027` (`19:00 - 19:15`):** ensayo cronometrado de tus **5 minutos** apoyándote en tus datos reales (incluyendo por qué falla en sombras densas o cuánto tarda en milisegundos cada frame 4K: a los tribunales les encanta esa transparencia técnica).

## 5. Criterios de calidad para dar por cerrado cada paso ("Definition of Done")

Ningún bloque de este plan se marca como terminado hasta cumplir las cuatro condiciones siguientes:
1. **`uv run pytest` pasa al 100%** sin saltar tests críticos ni depender de rutas cableadas a mano.
2. **Cada tabla o figura tiene trazabilidad directa a un JSON de ejecución real** en `results/runs/` que guarda fecha, semilla (`seed=42`), hash de commit Git, partición evaluada, hardware exacto y comando que lo produjo.
3. **Cero manipulación silenciosa:** cualquier anomalía encontrada en los datos brutos (por ejemplo, una etiqueta XML con coordenadas en el borde en `HERIDAL`) queda registrada automáticamente en `results/tables/dataset_audit_report.md` en vez de ocultarse.
4. **Código limpio y ligero:** tipado estático claro en Python 3.12, nombres descriptivos en inglés siguiendo tus reglas globales y todo archivo pesado fuera de OneDrive y fuera de Git.
