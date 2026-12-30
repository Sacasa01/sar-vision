# Plan general de ingeniería y ejecución del proyecto SAR-VISION

Documento técnico maestro para construir, validar y empaquetar el software de `SAR-VISION` desde cero hasta la entrega final del TFG. Cubre la arquitectura en tierra, el entorno real detectado en tu portátil, el diseño de cada módulo, el protocolo de datos sin fugas sobre `HERIDAL`, la batería de tests automatizados, los siete experimentos científicos y el calendario semana a semana entre el 23 de diciembre de 2026 y el 5 de mayo de 2027.

## 1. Visión técnica real, flujo operativo y posicionamiento

### Cómo opera el sistema en una misión real

`SAR-VISION` se ejecuta íntegramente en un portátil con GPU situado en el puesto de mando en tierra, por ejemplo en el maletero de un vehículo de Protección Civil o en una mesa plegable del GREIM. El dron comercial vuela libre de carga computacional extra: solo graba vídeo en 4K o fotografías de alta resolución junto con su telemetría GPS. Esta arquitectura permite usar cualquier dron de consumo (DJI Mini, Air o Mavic) sin modificar su hardware ni acortar la autonomía de vuelo.

El sistema admite dos modos de entrada en campo, ambos desconectados de internet. En el modo principal de triaje post-vuelo, el dron aterriza tras un barrido de 20 a 30 minutos, el operador inserta la tarjeta microSD en el portátil y el pipeline procesa las imágenes 4K nativas o extrae fotogramas del vídeo `.MP4` junto con su archivo lateral `.SRT` o sus metadatos `EXIF/XMP`. En el modo secundario de ingesta en directo, la emisora entrega vídeo 1080p o 4K al portátil mediante capturadora USB-HDMI o un flujo RTSP local en red cerrada sin salida a internet.

En ambos escenarios rige el principio de humano en el bucle (*human-in-the-loop*). El software funciona como un filtro de cribado rápido que reduce miles de fotogramas de monte a una docena de candidatos geolocalizados. Un rescatista revisa siempre el recorte ampliado en pantalla antes de movilizar una patrulla a pie.

```mermaid
flowchart TD
    A["Entrada local offline\nImágenes 4K + EXIF o Vídeo MP4 + DJI SRT"] --> B["Ingesta y muestreo\nsrc/sar_vision/data"]
    B --> C["Inferencia troceada SAHI + YOLOv11\nsrc/sar_vision/detection"]
    B --> D["Parser de telemetría GPS, altitud y gimbal\nsrc/sar_vision/telemetry"]
    C --> E["Ponderación cromática HSV / CIE Lab\nBonus de confianza ajustable, cero descarte duro\nsrc/sar_vision/chromatic"]
    E --> F["Runtime optimizado FP16 / ONNX / TensorRT\nsrc/sar_vision/optimization"]
    D --> G["Proyección píxel a coordenada WGS84"]
    F --> G
    G --> H["Dashboard local Streamlit + Leaflet con tiles offline\nCola de confirmación humana y export GPX / GeoJSON\nsrc/sar_vision/dashboard"]
```

### Posicionamiento técnico frente a alternativas comerciales y código abierto

El hueco de ingeniería que ocupa `SAR-VISION` queda definido al comparar sus decisiones técnicas con las herramientas actuales:

| Sistema o repositorio | Limitación técnica u operativa identificada | Respuesta de ingeniería en `SAR-VISION` |
| :--- | :--- | :--- |
| `Loc8` (USRI, comercial) | Escanea coincidencias de color a nivel de píxel sin comprender forma humana. Genera falsas alarmas ante basura, lonas u hojas secas, pierde eficacia si se desconoce la ropa de la víctima y exige licencia de pago con formación previa. | Exige detección semántica de persona (`YOLOv11 + SAHI`) antes de aplicar color. El módulo cromático suma prioridad sin borrar candidatos vestidos de oscuro o neutro. |
| `DroneFinder` (Indra, Aeromedia, ITG) | Solución institucional cerrada para administraciones públicas. Depende de cámaras duales RGB + térmica y receptores de señal RF de móvil, inaccesibles para agrupaciones locales de voluntarios. | Licencia libre `AGPL-3.0` (alineada con Ultralytics `YOLOv11`), coste cero de software y compatibilidad con cámaras RGB estándar de drones ligeros ya disponibles en ayuntamientos y Protección Civil. |
| `Accenture/AIR` y `Nidhiyadav1/YOLOv11-HERIDAL` | Evalúan detectores sobre `HERIDAL` en scripts aislados. Carecen de ponderación cromática, optimización `FP16/ONNX` para portátiles de campo y panel cartográfico offline con salida `GPX/GeoJSON`. | Integra el ciclo completo desde el particionado reproducible en `HERIDAL` hasta la optimización en GPU portátil y la exportación de coordenadas listas para GPS de mano. |
| `Spottie97/drone-tracking-human-detection` y `emir-mutlu/skytrack-uav-vision` | Incorporan `YOLO + SAHI` en interfaz de vídeo, pero no evalúan el compromiso entre sensibilidad y falsas alarmas de un filtro cromático ni proyectan detecciones sobre cartografía local desconectada. | Mide cuantitativamente la curva dual *Victim Recall vs False Positive Rate* y sirve teselas cartográficas locales en `127.0.0.1` sin peticiones externas. |

### Marco normativo y condiciones académicas que gobiernan el desarrollo

Toda la ingeniería del proyecto responde a la normativa de Canterbury Christ Church University (CCCU) y a las cinco condiciones fijadas por Victor Deutsch el `16/10/2026`:

1. Todas las entregas en Blackboard/Turnitin cierran a las `14:00 hora UK` (`15:00 España`). La subida digital del póster A1 en formato `.pptx` vence el `07/01/2027`; la defensa presencial en Madrid con el póster impreso en papel A1 colgado en pared (sin llevar portátil) es el `13/01/2027` de `19:00 a 19:15`; la entrega de la memoria final `U10838` y del repositorio vence el `05/05/2027`. Entregar con hasta 2 días laborables de retraso aplica una penalización fija del `-10%`, y superar esos 2 días supone un `0`.
2. Tanto el póster como la memoria están clasificados en **AIAS Level 2**. Ambos deben abrir con la declaración oficial de uso de IA generativa, citar las herramientas empleadas siguiendo *Cite Them Right (13th Edn)* y formatear toda la bibliografía en estilo **Harvard**.
3. Queda prohibido grabar voluntarios antes de enviar a Victor y recibir aprobado el formulario `ETHICS-REVIEW-FORM-Taught-Programmes-0924.docx`, acompañado de `Participant-Information-0924.docx` (`PIS`) y `Consent-form-0924.docx` (Condición 1 y Riesgo `R1`).
4. Cualquier vuelo exterior debe cumplir la Categoría Abierta A1/A3 de AESA y EASA. Si el permiso ético, el viento o una restricción aérea en ENAIRE Drones bloquean la salida al campo, el proyecto pivota sin pérdida de rigor a secuencias públicas de `HERIDAL` y `SeaDronesSee` (Condición 2 y Riesgo `R2`).
5. El diseño experimental debe aislar la aportación tripartita (`SAHI` + verificación cromática + mando offline, Condición 3), impedir cualquier fuga de datos entre `train/val/test` midiendo el efecto del filtro cromático tanto en *False Positive Rate* como en *Victim Recall Sensitivity* (Condición 4), y mantener actualizados el control de riesgos `R1-R6` y las 400 horas (`WP1-WP6`) en `Appendix D`, los cambios al plan en `Appendix C` y las actas con el supervisor en `Appendix E` (Condición 5).

## 2. Auditoría de tu hardware real, stack tecnológico y entorno Python

### Diagnóstico de tu máquina local

Al consultar tu equipo actual en PowerShell aparecen tres datos concretos que definen la configuración del entorno:

Tu portátil monta una **`NVIDIA GeForce RTX 4050 Laptop GPU` con `6141 MiB` (6 GB de VRAM)** sobre arquitectura Ada Lovelace y driver `616.92`, lo que nos da Tensor Cores de cuarta generación con soporte nativo para `FP16` y `TensorRT`. Además, ya tienes instalado **`uv 0.12.3`** junto a dos intérpretes de Python: el ejecutable por defecto del sistema apunta a `Python 3.14.2`, mientras que Astral mantiene instalado `CPython 3.12.13 (64-bit)`.

> [!IMPORTANT]
> **Regla crítica sobre la versión de Python:** Evita crear el entorno virtual con `Python 3.14.2`. Las ruedas precompiladas con CUDA en Windows para `torch`, `onnxruntime-gpu` y `tensorrt` se publican para Python 3.11 y 3.12; usar 3.14 rompe la instalación o descarga versiones solo para CPU. Fijaremos siempre `Python 3.12.13` con `uv`.

### Reparto de cómputo entre tu RTX 4050 (6 GB) y Colab/Kaggle GPU

Seis gigabytes de VRAM bastan para casi todo el ciclo de vida del proyecto si ajustamos bien el tamaño de lote:

| Tarea | Dónde se ejecuta | Configuración exacta para 6 GB de VRAM |
| :--- | :--- | :--- |
| Preprocesado, auditoría de `HERIDAL` y tests `pytest` | Local (CPU y SSD) | Ejecución multiproceso en Python 3.12. |
| Inferencia `YOLOv11n` y `YOLOv11s` en full-frame y `SAHI` | Local (`RTX 4050`) | Lotes de teselas `640x640` con `batch=8` o `16` ocupan entre `1.4 GB` y `2.8 GB` de VRAM. |
| Fine-tuning de `YOLOv11n` y `YOLOv11s` sobre parches `640x640` | Local (`RTX 4050`) | `imgsz=640`, `batch=8`, `amp=True` (precisión mixta), `workers=4`. Consumo medio: `~4.3 GB` VRAM. |
| Fine-tuning pesado (`YOLOv11m` o resolución `1280x1280`) | Colab Pro o Kaggle GPU (T4 16 GB / L4 24 GB) | Mitigación del riesgo `R4`. Se entrena usando el mismo `heridal-splits-manifest.json`, se descargan los pesos `.pt` y toda la evaluación se ejecuta en tu `RTX 4050` para medir FPS y latencia reales en un único hardware. |
| Exportación y benchmark `FP16 / ONNX / TensorRT` | Local (`RTX 4050`) | Los motores `.engine` de TensorRT deben compilarse en la misma GPU donde van a correr (`sm_89`). |
| Dashboard offline `Streamlit + Leaflet` | Local (`RTX 4050`) | Validación real con el Wi-Fi apagado para demostrar ejecución zero-cloud. |

### Stack tecnológico y gestión reproducible de paquetes

Gestionaremos todas las dependencias con **`uv`, `pyproject.toml` y `uv.lock`**, sin ejecutar nunca `pip install` en el Python global del sistema:

| Capa | Paquetes Python | Versión objetivo | Función técnica en `SAR-VISION` |
| :--- | :--- | :--- | :--- |
| Core Deep Learning | `torch`, `torchvision` (índice `cu124`) | `>=2.5,<2.7` | Tensores en GPU, inferencia `FP32`/`FP16` y medición sincronizada de VRAM y latencia CUDA. |
| Detección y Slicing | `ultralytics`, `sahi` | `ultralytics>=8.3`, `sahi>=0.11.18` | Entrenamiento e inferencia `YOLOv11` (`yolo11n.pt`, `yolo11s.pt`) y particionado solapado con fusión `NMS` y `GREEDYNMM`. |
| Visión y Color | `opencv-python`, `numpy`, `scipy`, `pillow` | `opencv>=4.10`, `numpy>=1.26,<2.2` | Lectura de vídeo 4K, conversión `BGR -> HSV` y `BGR -> CIE Lab`, distancia cromática en el plano `(a*, b*)`. |
| Runtime Edge | `onnx`, `onnxsim`, `onnxruntime-gpu`, `tensorrt` | `onnxruntime-gpu>=1.19` | Exportación del grafo y ejecución acelerada en la `RTX 4050` fuera de PyTorch. |
| Telemetría y GIS | `exifread`, `piexif`, `gpxpy`, `geojson`, `pyproj` | Últimas estables | Lectura de cabeceras DJI `EXIF/XMP` y subtítulos `.SRT`, proyección a `WGS84` y escritura `GPX 1.1` / `GeoJSON`. |
| Dashboard Offline | `streamlit`, `folium`, `streamlit-folium` | `streamlit>=1.40`, `folium>=0.18` | Interfaz local de puesto de mando servida en `127.0.0.1` junto al servidor local de teselas. |
| Contratos y Análisis | `pydantic`, `pyyaml`, `pandas`, `matplotlib`, `seaborn` | `pydantic>=2.9` | Esquemas tipados, agregación estadística con *bootstrapping* y gráficas a `300 DPI`. |
| Calidad y Tests | `pytest`, `pytest-cov`, `ruff`, `mypy` | `pytest>=8.3`, `ruff>=0.8` | Pruebas unitarias y de integración, bloqueo de sockets de red, formateo y tipado estático. |
| Extra Multimodal (`Exp 7`) | `open-clip-torch` *(grupo opcional `multimodal`)* | `>=2.29` | Experimento comparativo de *re-ranking* de recortes por descripción textual de ropa (`CLIP` / `SigLIP`). |

Comandos de arranque del entorno en PowerShell:

```powershell
cd C:\Users\barri\OneDrive\Desktop\TFG
uv venv --python 3.12 .venv
uv init --bare --python 3.12
# Tras declarar dependencias e índice pytorch-cu124 en pyproject.toml:
uv sync
```

## 3. Arquitectura de software, convenciones y contratos de datos

### Convención de nombres y árbol del repositorio

Para cumplir tus reglas de código sin chocar con el sistema de módulos de Python, todas las carpetas de proyecto, scripts ejecutables, archivos YAML y documentos Markdown usan `kebab-case` (`configs/sahi-slicing.yaml`, `scripts/run-benchmark.py`). El paquete importable dentro de `src/` se llama `sar_vision` porque Python prohíbe guiones medios en sentencias `import`. Dentro del código todo se escribe en inglés: clases y esquemas en `PascalCase`, funciones y variables propias en `camelCase`, constantes globales en `UPPER_SNAKE_CASE` y comentarios breves en español solo cuando una transformación geométrica o cromática requiera contexto extra.

```text
C:\Users\barri\OneDrive\Desktop\TFG\
├── TFG_MASTER_GUIDE.md
├── README.md
├── pyproject.toml
├── uv.lock
├── .gitignore
├── plans/
│   ├── general-project-plan.md      # Este documento
│   ├── thesis-memory-plan.md        # Plan de la memoria U10838 (85%)
│   └── poster-delivery-plan.md      # Plan del póster A1 y defensa (15%)
├── configs/
│   ├── dataset-heridal.yaml         # Rutas y clases para Ultralytics
│   ├── heridal-splits-manifest.json # Hashes SHA-256 congelados train/val/test
│   ├── baseline-yolo11.yaml         # Hiperparámetros entrenamiento/inferencia full-frame
│   ├── sahi-slicing.yaml            # Tamaños de tile, overlap y método de fusión
│   ├── chromatic-profiles.yaml      # Perfiles HSV/Lab (rojo rescate, naranja, amarillo, azul)
│   └── benchmark-suite.yaml         # Matriz reproducible de los experimentos Exp 1 a Exp 7
├── data/                            # Ignorado en Git salvo README y fixtures sintéticas
│   ├── raw/heridal/
│   ├── processed/heridal-yolo-full/
│   ├── processed/heridal-yolo-tiles-640/
│   ├── map-tiles/                   # Teselas offline .png de zonas de prueba
│   └── field-footage/               # Vídeos propios o suite pública de respaldo
├── src/
│   └── sar_vision/
│       ├── __init__.py
│       ├── common/                  # Esquemas Pydantic, carga YAML, control de seeds y logs
│       ├── data/                    # Conversor VOC->YOLO, validador de splits, generador de tiles
│       ├── detection/               # Protocolo PersonDetector, FullFrame, SahiTiled, EdgeRuntime
│       ├── chromatic/               # Recorte interior de torso, HSV, CIE Lab y opcional CLIP
│       ├── optimization/            # Exportador FP16/ONNX/TensorRT e inferencia por lotes
│       ├── telemetry/               # Parsers EXIF/XMP y DJI SRT + proyector pinhole a WGS84
│       ├── evaluation/              # Cálculo mAP, Recall, FPR, intervalos bootstrap y figuras 300 DPI
│       └── dashboard/               # App Streamlit, servidor HTTP de mapas y export GPX/GeoJSON
├── scripts/
│   ├── prepare-heridal.py
│   ├── audit-dataset.py
│   ├── train-detector.py
│   ├── export-edge-models.py
│   ├── run-benchmark.py
│   ├── generate-report-figures.py
│   └── download-offline-tiles.py
├── tests/
│   ├── fixtures/                    # Mini imágenes sintéticas, XML VOC, EXIF y SRT de prueba
│   ├── unit/
│   └── integration/
├── results/
│   ├── runs/                        # JSON inmutables con métricas, hardware, commit hash y seed
│   ├── tables/                      # CSV y Markdown listos para memoria y póster
│   └── figures/                     # PNG (300 DPI) y PDF vectoriales para póster A1 y tesis
├── poster/
├── thesis/
└── ethics/
```

### Separación de responsabilidades módulo a módulo

Cada subpaquete de `src/sar_vision/` resuelve un único problema y expone contratos tipados con `Pydantic`:

1. `sar_vision.common` concentra las estructuras de intercambio (`BoundingBox`, `DetectionCandidate`, `FrameTelemetry`, `GeoDetection`, `BenchmarkRecord`) y la función `setGlobalSeed(seed: int = 42)` que sincroniza `random`, `numpy`, `torch` y `cudnn`.
2. `sar_vision.detection` define el protocolo `PersonDetector` con el método `detectFrame(imageBgr: np.ndarray) -> list[DetectionCandidate]`. Lo implementan `FullFrameYoloDetector` (reescalado directo), `SahiTiledDetector` (teselado solapado con inferencia por lotes y fusión en bordes) y `EdgeRuntimeDetector` (ejecución sobre `.onnx` o `.engine` TensorRT). Al compartir contrato, puedes cambiar el motor de inferencia desde un archivo YAML sin tocar una línea del evaluador ni del dashboard.
3. `sar_vision.chromatic` implementa el protocolo `CandidateReranker`. Recibe el fotograma y la lista de candidatos, mide la compatibilidad cromática en `HSV` o `CIE Lab` dentro del torso y devuelve los candidatos enriquecidos con `chromaticScore` y `adjustedConfidence`. El módulo opcional `ClipEmbeddingReranker` para `Exp 7` respeta esta misma firma.
4. `sar_vision.telemetry` separa lectura y geometría: `ExifTelemetryReader` y `DjiSrtTelemetryReader` extraen `FrameTelemetry` desde archivos reales, mientras que `PinholeGroundProjector` transforma cualquier caja en píxeles a coordenadas terrestres `WGS84` con radio de incertidumbre estimado.
5. `sar_vision.evaluation` empareja predicciones contra anotaciones reales por IoU (`0.50` y `0.50:0.95`), construye las curvas *Victim Recall vs False Positive Rate*, calcula intervalos de confianza al 95% mediante *bootstrapping* y exporta gráficas limpias a `300 DPI`.
6. `sar_vision.dashboard` levanta el servidor local de teselas en `127.0.0.1:8765`, renderiza el mapa offline en `Streamlit`, gestiona la cola de validación humana (`PENDING`, `CONFIRMED`, `REJECTED`) y escribe archivos estándar `GPX 1.1` y `GeoJSON` (RFC 7946).

### Contrato JSON de salida por fotograma

```json
{
  "runId": "2027-01-02T18-30-00_yolo11s-sahi640-lab",
  "gitCommit": "a1b2c3d",
  "seed": 42,
  "frameId": "heridal_test_0042.jpg",
  "imageWidth": 4000,
  "imageHeight": 3000,
  "inferenceTimeMs": 142.6,
  "detections": [
    {
      "candidateId": "det-001",
      "bboxXyxy": [1842.0, 1105.0, 1868.0, 1139.0],
      "pixelArea": 884.0,
      "rawConfidence": 0.41,
      "chromaticSpace": "CIE_LAB",
      "chromaticScore": 0.86,
      "alphaBonus": 0.25,
      "adjustedConfidence": 0.537,
      "estimatedGps": {
        "latitude": 43.512384,
        "longitude": 16.441920,
        "uncertaintyRadiusMeters": 6.5
      },
      "operatorStatus": "PENDING"
    }
  ]
}
```

## 4. Pipeline de datos sobre HERIDAL y protocolo contra fuga de datos

### Auditoría exploratoria antes de entrenar

El dataset público **`HERIDAL`** reúne más de 1.500 imágenes aéreas reales de alta resolución (`4000x3000` píxeles en su mayoría) capturadas sobre montaña, bosque mediterráneo y pedregales, con cajas Pascal VOC (`.xml`) e imágenes vacías sin personas. Como respaldo público para flujos de vídeo continuo o validación cruzada (`R1` y `R2`), mantendremos secuencias de **`VisDrone-DET`** y **`SeaDronesSee`**.

Antes de entrenar ningún modelo, `scripts/audit-dataset.py` inspeccionará el dataset bruto en cuatro pasos:

1. Comprobación de integridad física y de esquema: localizar imágenes truncadas, archivos `.xml` sin imagen asociada, cajas fuera de rango `[0, W] x [0, H]` o cajas degeneradas de anchura o altura $\le 1$ píxel.
2. Recuento de fotogramas negativos (cero personas): en lugar de eliminarlos, se conservan deliberadamente en `val` y `test` porque permiten medir la tasa real de falsas alarmas sobre terreno vacío.
3. Distribución de escalas: clasificación de todas las personas anotadas según $\sqrt{w \cdot h}$ en cuatro tramos (`< 15 px`, `15-25 px`, `25-40 px` y `> 40 px`) para cuantificar el peso real del problema de objeto pequeño.
4. Catalogación de terreno e iluminación (caliza clara, bosque denso, sombras duras, claros) para desglosar en el Capítulo 6 en qué entornos rinde mejor o falla el sistema.

### Particionado agrupado por vuelo y manifiesto SHA-256 inmutable

Barajar imágenes aéreas al azar introduce fuga de datos (*group leakage*): dos fotos consecutivas de la misma ladera acaban repartidas entre `train` y `test`, y el modelo memoriza el paisaje en lugar de generalizar. Para evitarlo en `scripts/prepare-heridal.py`:

1. Se respeta íntegro el bloque oficial `test` de `HERIDAL` (capturado en localizaciones separadas) y se divide el conjunto de entrenamiento en `train` (`70%` del total) y `val` (`15%` del total, quedando `~15%` en `test`) agrupando por sesión y secuencia geográfica para que ninguna ladera aparezca en dos particiones.
2. Se escribe `configs/heridal-splits-manifest.json` con la ruta relativa, el hash `SHA-256`, la partición asignada y el número de objetos de cada archivo. Ese manifiesto se guarda en Git antes del primer entrenamiento y no vuelve a alterarse.
3. Se respeta el orden estricto de ajuste: toda transformación, selección de tamaño de parche, umbral NMS o peso cromático $\alpha$ se decide mirando únicamente `train` y `val`. El conjunto `test` solo se ejecuta para generar las tablas definitivas.

### Generación separada de vistas para entrenamiento full-frame y por teselas

Si entrenamos `YOLOv11` únicamente con imágenes `4000x3000` comprimidas a `640x640`, la red nunca observa los detalles reales de una persona de `25 px`. Por eso `prepare-heridal.py` genera dos vistas procesadas **después** de haber separado los splits:

La primera vista (`heridal-yolo-full`) conserva los fotogramas íntegros con etiquetas YOLO normalizadas para entrenar y medir el Baseline `Full-Frame` (`imgsz=640` y `imgsz=1280`). La segunda vista (`heridal-yolo-tiles-640`) trocea solo `train` y `val` en parches de `640x640` con un `20%` de solapamiento; descarta cajas cortadas en los bordes que conserven menos del `35%` de su área original y equilibra el fondo guardando todas las teselas con persona junto a una muestra controlada de teselas vacías difíciles en proporción `1:2` (positivo a negativo). El conjunto `test` jamás se pre-recorta en disco: `SAHI` trocea cada foto `4000x3000` en memoria durante la inferencia, igual que ocurrirá en una misión real.

## 5. Diseño detallado de los componentes nucleares

### 5.1. Baseline YOLOv11 Full-Frame frente a YOLOv11 + SAHI

La pérdida geométrica del enfoque clásico se calcula rápido. En un fotograma de `4000 x 3000` píxeles, un senderista de `24 x 32` píxeles pasa, tras redimensionar la imagen a `640 x 480`, a ocupar **`3.8 x 5.1` píxeles**. Como la cabeza de detección más fina de YOLO trabaja con `stride = 8`, ese objetivo queda por debajo de una sola celda de la red y desaparece entre la textura del suelo.

Con **`SAHI`** usando teselas de `640 x 640` y solapamiento del `25%` (`stride = 480 px`), cada fotograma `4000 x 3000` se divide en $9 \times 7 = 63$ teselas a escala nativa `1:1`. El senderista mantiene sus `24 x 32` píxeles reales dentro de su tesela. Para unificar las detecciones cuando una persona cae partida entre dos teselas contiguas, compararemos **NMS clásico** frente a **GreedyNMM (Non-Maximum Merging)** con métrica `IOS` (*Intersection over Smaller area*), que evita cajas dobles cuando un parche captura medio cuerpo y el parche vecino el cuerpo entero.

### 5.2. Ponderación cromática no destructiva en HSV y CIE Lab (más experimento CLIP)

La luz en montaña cambia en segundos por nubes o sombras de ladera. Para estudiar cómo afecta eso al color de la ropa implementaremos dos espacios cromáticos en `sar_vision.chromatic`:

En primer lugar, **`HSV`** ofrece umbrales rápidos de matiz (`Hue`) y saturación mínima (`S >= 90`) para equipamiento típico de montaña (rojo rescate, naranja flúor, amarillo lima, azul cobalto), aunque pierde estabilidad cuando `Value` cae dentro de sombras densas. En segundo lugar, **`CIE Lab`** desacopla la luminosidad `L*` de los ejes cromáticos `a*` (verde a rojo) y `b*` (azul a amarillo), permitiendo calcular la distancia euclídea en el plano `(a*, b*)` frente al color buscado con mucha mayor tolerancia a cambios de sombra.

Para eliminar el riesgo `R5` (perder víctimas que vistan colores oscuros o neutros), el módulo aplica una ponderación aditiva amortiguada en tres pasos:

1. Toma cada caja detectada $[x_1, y_1, x_2, y_2]$ y recorta su región central encogiendo un `15%` cada borde, centrando la medición en el torso y dejando fuera hierba o roca periférica.
2. Calcula la fracción de píxeles compatibles con el perfil de color objetivo dentro de ese recorte interior, $r_{\text{chroma}} \in [0.0, 1.0]$. Si el equipo de rescate desconoce la vestimenta, $r_{\text{chroma}}$ puede medir opcionalmente saliencia cromática artificial respecto al histograma dominante del terreno circundante.
3. Ajusta la confianza final sin penalizar nunca hacia abajo:

$$s_{\text{final}} = \min\left(1.0,\; s_{\text{yolo}} + \alpha \cdot r_{\text{chroma}} \cdot (1.0 - s_{\text{yolo}})\right)$$

Con $\alpha \in [0.0, 0.5]$ controlado por el operador en pantalla:
- Con $\alpha = 0.0$, el sistema devuelve exactamente la confianza original de `YOLOv11 + SAHI`.
- Si una persona viste de negro, marrón o gris ($r_{\text{chroma}} = 0.0$), conserva intacta su puntuación $s_{\text{yolo}}$. Ningún candidato se borra por su color de ropa.
- Al fijar un umbral de triaje moderado (por ejemplo `0.35`), los arbustos o piedras dudosas (`0.27`, $r_{\text{chroma}} = 0.0$) quedan fuera de las alertas prioritarias, mientras que un excursionista lejano con chaqueta roja (`0.27`, $r_{\text{chroma}} = 0.80$, $\alpha = 0.30 \Rightarrow s_{\text{final}} = 0.445$) asciende a los primeros puestos de revisión humana.

**Experimento comparativo opcional (`Exp 7`) con embeddings multimodales (`CLIP` / `SigLIP`):**

Para poner a prueba tu propuesta de cruzar los recortes del dron con una descripción abierta de la víctima, implementaremos `ClipEmbeddingReranker` en un módulo independiente. Para cada candidato detectado por `YOLOv11 + SAHI`, extraerá un recorte contextual de `96 x 96 px`, obtendrá su vector visual con `ViT-B/32` o `SigLIP-Base` en `FP16` (`~350 MB` de VRAM) y calculará la similitud coseno normalizada por *softmax* entre la descripción positiva (`"aerial top-down photo of a person wearing a red jacket"`) y anclas negativas del entorno (`"aerial top-down photo of bare rock and bushes"`). Compararemos su precisión, su coste en milisegundos y a partir de qué resolución mínima en píxeles (`< 25 px` frente a `>= 25 px`) `CLIP` supera o cae por debajo de `CIE Lab`. Si aporta hallazgos claros, se registra en `Appendix C` y refuerza directamente el criterio de originalidad e iniciativa (`5%`).

### 5.3. Optimización Edge en la RTX 4050 (lotes de teselas, FP16, ONNX y TensorRT)

Lanzar 63 inferencias secuenciales de tamaño `1` en Python desperdicia la GPU por latencia de despacho entre CPU y CUDA. El paquete `sar_vision.optimization` atacará ese cuello de botella con dos medidas medibles:

Primero, **inferencia agrupada de teselas (*batched tile inference*)**: las 63 teselas de un fotograma 4K se empaquetan en tensores contiguos de `batch = 16` sobre la `RTX 4050`, saturando sus núcleos CUDA sin alterar las predicciones. Segundo, **exportación y cuantización a `FP16`** sobre `ONNX Runtime (CUDAExecutionProvider)` y **`TensorRT (.engine)`**: en arquitectura Ada Lovelace, TensorRT fusiona operaciones consecutivas (`Conv + BatchNorm + SiLU`) y aprovecha los Tensor Cores en media precisión, reduciendo la VRAM casi a la mitad y acelerando el paso por red con variaciones habitualmente inferiores a `0.3` puntos de `mAP@50`.

### 5.4. Telemetría EXIF / DJI SRT, proyección a suelo y Dashboard 100% Offline

El módulo `sar_vision.telemetry` leerá tanto fotografías `.JPG` (etiquetas `EXIF GPSInfo` más campos `XMP` de DJI como `RelativeAltitude`, `GimbalPitchDegree` y `GimbalYawDegree`) como vídeos `.MP4` acompañados de subtítulos `.SRT` de DJI fotograma a fotograma.

Con la altura relativa sobre el suelo $h$ (en metros), cámara en nadir ($\theta_{\text{pitch}} \approx -90^\circ$) y apertura horizontal $FOV_H$, la anchura terrestre cubierta por una imagen de $W \times H$ píxeles y su resolución por píxel (`GSD`) vienen dadas por:

$$G_W = 2 \cdot h \cdot \tan\left(\frac{FOV_H}{2}\right), \qquad \text{GSD} = \frac{G_W}{W}\;\text{(metros/píxel)}$$

El desplazamiento del centro de una detección $(u, v)$ respecto al centro óptico $(W/2, H/2)$ se convierte a metros locales, se rota según el rumbo $\psi_{\text{yaw}}$ del dron para obtener $(\Delta N, \Delta E)$ y se proyecta con `pyproj` sobre `WGS84` para obtener `(latitude, longitude)`. Si el gimbal lleva inclinación oblicua, se intersecta el rayo óptico con el plano horizontal local $z = -h$ y se adjunta un radio de incertidumbre en metros creciente con el ángulo (documentando en la tesis la ausencia de modelo digital de elevaciones `DEM` en laderas de fuerte pendiente).

Para que el **Dashboard (`Streamlit + Folium/Leaflet`) funcione sin internet real**, evitaremos cualquier petición a servidores externos de OpenStreetMap. El script `scripts/download-offline-tiles.py` permitirá descargar previamente en casa el bloque topográfico de la zona de búsqueda (`zoom 12-18`, menos de 60 MB para 15x15 km) en `data/map-tiles/{z}/{x}/{y}.png`. Al arrancar el dashboard, un hilo ligero sirve esas teselas en `http://127.0.0.1:8765/{z}/{x}/{y}.png`, muestra en pantalla el mapa con la ruta del dron y los recortes ampliados `4x` ordenados por `adjustedConfidence`, permite al rescatista marcar cada alerta como confirmada o descartada y exporta con un clic `confirmed-targets.gpx` y `confirmed-targets.geojson` para dispositivos Garmin u `OsmAnd`.

## 6. Plan completo de pruebas de software y batería experimental científica

### 6.1. Suite de tests automatizados con `pytest`

Toda la lógica geométrica, cromática y de aislamiento de datos estará protegida mediante `uv run pytest --cov=sar_vision`, exigiendo cobertura $\ge 85\%$ en los paquetes nucleares:

| Archivo de test | Nivel | Qué comprueba exactamente (criterio de éxito) |
| :--- | :---: | :--- |
| `tests/unit/test_splits_no_leakage.py` | Unitario | Comprueba que la intersección de rutas, hashes `SHA-256` y secuencias de vuelo entre `train`, `val` y `test` en `heridal-splits-manifest.json` es vacía ($\emptyset$). |
| `tests/unit/test_sahi_geometry.py` | Unitario | Coloca un objeto sintético justo en la costura entre dos teselas `640x640` solapadas dentro de un lienzo `4000x3000`; valida el mapeo exacto de coordenadas locales a globales y su fusión en una única caja mediante `GreedyNMM`. |
| `tests/unit/test_chromatic_filter.py` | Unitario | Verifica tres invariantes: (1) si $\alpha = 0$, `adjustedConfidence == rawConfidence`; (2) si el recorte es gris o negro ($r_{\text{chroma}} = 0$), `adjustedConfidence == rawConfidence` (cero pérdida de recall); (3) un parche rojo bajo sombra mantiene puntuación más estable en `CIE Lab` que en `HSV`. |
| `tests/unit/test_telemetry_projection.py` | Unitario | Parsea metadatos `EXIF XMP` y bloques `.SRT` de prueba; comprueba que el píxel central $(W/2, H/2)$ en nadir coincide con el GPS del dron (error $< 0.01\text{ m}$) y que giros de `yaw` (`0`, `90`, `180`, `270` grados) desplazan la coordenada al punto cardinal correcto. |
| `tests/unit/test_exporters.py` | Unitario | Exporta tres detecciones confirmadas a `GPX 1.1` y `GeoJSON`, las vuelve a leer con `gpxpy` y `geojson` y valida el orden estándar `[lon, lat]` en GeoJSON frente a `[lat, lon]` en GPX. |
| `tests/integration/test_pipeline_e2e.py` | Integración | Corre el flujo completo sobre dos imágenes 4K de prueba con GPS incrustado y comprueba la generación sin errores del JSON de resultados, los recortes visuales y el archivo `.gpx`. |
| `tests/integration/test_offline_airgap.py` | Integración | Intercepta `socket.socket.connect` con `monkeypatch` prohibiendo cualquier IP distinta de `127.0.0.1` y ejecuta inferencia, mapa y exportación. Falla al instante si alguna dependencia intenta acceder a internet. |

### 6.2. Matriz completa de experimentos y ablations (`Exp 1` a `Exp 7`)

Los siete experimentos se lanzan con `scripts/run-benchmark.py --config configs/benchmark-suite.yaml`, semilla fija `seed=42`, `20` iteraciones previas de calentamiento en GPU descartadas del cronómetro, sincronización `torch.cuda.synchronize()` e intervalos de confianza al 95% calculados mediante *bootstrapping* (`1.000` remuestreos sobre `test`):

| ID | Experimento | Variables independientes | Métricas exactas | Salidas automáticas (`results/`) | Uso directo |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **Exp 1** | Baseline `YOLOv11` Full-Frame | Modelo (`yolo11n`, `yolo11s`, pesos COCO vs fine-tuned `HERIDAL`) y tamaño de entrada (`640`, `1280`). | `Precision`, `Recall`, `F1`, `mAP@50`, `mAP@50:95`, `FPR` (FP/frame), `FPS`, `Latency (ms)`, `VRAM (MB)`. | `table_01_baseline.csv`, `fig_01_baseline_recall_drop.png` | **Póster (07/01)** y Tesis Cap. 6 |
| **Exp 2** | Ablation `YOLOv11 + SAHI` | Tamaño de tesela (`512`, `640`, `1024`), solapamiento (`0.15`, `0.25`, `0.35`) y fusión (`NMS` vs `GreedyNMM` con `IOS`). | Mismas métricas que Exp 1 + teselas por frame y frontera `Recall vs Latencia`. | `table_02_sahi_ablation.csv`, `fig_02_fullframe_vs_sahi_bars.png`, `fig_03_side_by_side_detection.png` | **Póster (07/01)** y Tesis Cap. 6 |
| **Exp 3** | Evaluación dual del filtro cromático (`HSV` vs `CIE Lab`) | Espacio (`Sin filtro`, `HSV`, `CIE Lab`), bonus $\alpha \in \{0.0, 0.1, 0.2, 0.3, 0.4\}$ y umbral $\tau$, separando ropa de alta visibilidad frente a grupo de control con ropa oscura o neutra. | Curva dual exigida por Victor: *Victim Recall Sensitivity* (%) frente a *False Positive Rate* (FP/frame) y volumen de alertas manuales ahorradas. | `table_03_chromatic_dual.csv`, `fig_04_recall_vs_fpr_curve.png`, `fig_05_dark_clothing_safety.png` | Tesis Cap. 6 |
| **Exp 4** | Optimización Edge en `RTX 4050` | Motor (`PyTorch FP32`, `PyTorch FP16`, `ONNX GPU FP16`, `TensorRT FP16`) y lote de teselas (`1`, `8`, `16`). | `FPS` reales sobre 4K, `ms/frame`, pico de `VRAM (MB)`, `RAM (MB)` y variación $\Delta\text{mAP@50}$ respecto a FP32. | `table_04_edge_runtimes.csv`, `fig_06_pareto_fps_vs_map.png` | Tesis Cap. 6 |
| **Exp 5** | Estrés por escala en píxeles, resolución y terreno | Tramos de escala (`<15 px`, `15-25 px`, `25-40 px`, `>40 px`), `4K` frente a `1080p`, y tipo de fondo (caliza, bosque/sombra, claro). | `Recall` con IC 95% por estrato y taxonomía visual de fallos (oclusión arbórea y falsos positivos en roca). | `table_05_scale_occlusion_slices.csv`, `fig_07_recall_by_pixel_size.png`, `fig_08_failure_cases_grid.png` | Tesis Cap. 6 |
| **Exp 6** | Validación End-to-End en campo o simulación offline | Vídeo propio con voluntarios (o suite pública SAR si se activan `R1`/`R2`), telemetría `EXIF/SRT` y flujo completo en Dashboard sin red. | Error GPS en metros frente a posición real conocida, tiempo de triaje humano por cada 10 min de metraje y test air-gap. | `table_06_e2e_field_validation.csv`, `fig_09_dashboard_offline_map.png` | Tesis Cap. 6 |
| **Exp 7** *(Opcional)* | `CIE Lab` frente a embeddings `CLIP / SigLIP` | Re-ranking `CIE Lab` contra similitud texto-imagen `CLIP ViT-B/32`, desglosado en recortes `<25 px` y `>=25 px`. | `Recall@Top-10 alertas`, `FPR`, milisegundos extra por recorte y consumo adicional de VRAM. | `table_07_lab_vs_clip.csv`, `fig_10_clip_resolution_limit.png` | Tesis Cap. 6 y `Appendix C` |

> [!TIP]
> **Alcance exacto para llegar sobrado al Póster del 7 de enero:** Basta con ejecutar **`Exp 1` y una configuración base de `Exp 2`** (`yolo11s` full-frame frente a `yolo11s + SAHI 640`). Con eso obtienes `fig_02_fullframe_vs_sahi_bars.png` y `fig_03_side_by_side_detection.png` con métricas reales sobre `HERIDAL` para defender tu sección *"Results so far"* con total solvencia.

## 7. Hoja de ruta semana a semana (23/12/2026 al 05/05/2027), ética, AESA y Git

### Calendario operativo alineado con las 400 horas (`WP1` a `WP6`)

| Semana | Fechas | WP principal | Entregables técnicos y académicos verificables |
| :---: | :--- | :---: | :--- |
| **S01** | `23/12 - 29/12/2026` | `WP2` + `WP5.1` | Crear entorno `uv` (`Python 3.12.13` + CUDA en `RTX 4050`). Descargar `HERIDAL`, ejecutar auditoría exploratoria y congelar `heridal-splits-manifest.json` + `test_splits_no_leakage.py`. Completar y enviar a Victor el **`ETHICS-REVIEW-FORM`** junto a `PIS` y `Consent Form`. |
| **S02** | `30/12/2026 - 05/01/2027` | `WP3.1` + `WP3.2` + `WP6.2` | Ejecutar **Exp 1** (`YOLOv11` full-frame) y **Exp 2 inicial** (`YOLOv11 + SAHI 640`) sobre `HERIDAL`. Exportar `fig_02` y `fig_03` a 300 DPI. Montar el `.pptx` A1 con las 7 secciones obligatorias, QR al repositorio y declaración AIAS Level 2. |
| **S03** | `06/01 - 13/01/2027` | `WP6.2` | `06/01`: revisión final del póster con 24h de colchón. **`07/01 (<14:00 UK)`**: subida oficial en Blackboard/Turnitin. `08-11/01`: impresión física A1 en copistería en Madrid. **`13/01 (19:00-19:15)`**: defensa presencial en Madrid (5 min exposición + 4 min Q&A). |
| **S04** | `14/01 - 20/01/2027` | `WP3.2` | Cerrar la malla completa de **Exp 2** (`512/640/1024`, solapamientos y `GreedyNMM`) + `test_sahi_geometry.py`. Dejar redactada la síntesis y tabla comparativa del Capítulo 2 (Literature Review). |
| **S05** | `21/01 - 27/01/2027` | `WP3.3` | Programar el módulo cromático `HSV` y `CIE Lab` no destructivo + `test_chromatic_filter.py`. Ajustar perfiles de color y valores de $\alpha$ sobre `val`. |
| **S06** | `28/01 - 03/02/2027` | `WP3.4` | Implementar inferencia por lotes de teselas y exportación a `FP16`, `ONNX Runtime GPU` y `TensorRT .engine` en la `RTX 4050`. |
| **S07** | `04/02 - 10/02/2027` | `WP3.5` (**Hito M3**) | Lanzar **Exp 3**, **Exp 4** y **Exp 5** (más **Exp 7** con `CLIP` si el calendario va limpio) sobre el conjunto `test` sellado. Guardar resultados inmutables del motor de visión. |
| **S08** | `11/02 - 17/02/2027` | `WP4.1` + `WP6.3` | Construir el descargador previo de teselas cartográficas y el servidor local `127.0.0.1`. *Escritura continua (`R3`)*: redactar el Capítulo 3 (Legal, Ethical & Professional). |
| **S09** | `18/02 - 24/02/2027` | `WP4.2` + `WP6.3` | Implementar parsers `EXIF/XMP` y `DJI .SRT` junto al proyector pinhole a `WGS84` + `test_telemetry_projection.py`. *Escritura continua*: iniciar Capítulo 4 (Methodology & Architecture). |
| **S10** | `25/02 - 03/03/2027` | `WP4.3` | Desarrollar la interfaz `Streamlit + Folium` desconectada, el visor de recortes con zoom `4x` y la cola de triaje para el operador. |
| **S11** | `04/03 - 10/03/2027` | `WP4.4` (**Hito M4**) | Cerrar exportadores `GPX 1.1` y `GeoJSON` + `test_exporters.py` y `test_offline_airgap.py`. Terminar el borrador completo del Capítulo 4. |
| **S12** | `11/03 - 17/03/2027` | `WP5.1` + `WP5.2` + `WP6.3` | **Punto de decisión de vuelos (`17/03`):** revisar aprobación ética firmada, consentimientos, registro AESA A1/A3 y espacio aéreo en ENAIRE Drones. Si falta el visto bueno ético (`R1`), activar de inmediato el plan de contingencia con vídeo público (`HERIDAL + SeaDronesSee`) y anotarlo en `Appendix C`. Redactar Capítulo 5 (Implementation) para rebasar las **6.000 palabras** antes de abril. |
| **S13** | `18/03 - 24/03/2027` | `WP5.3` | Ventana principal de vuelos de prueba en campo abierto con voluntarios (prendas de alta visibilidad y prenda oscura de control entre 40 m y 90 m de altura) o montaje de la suite de vídeo de alta resolución (`R2`). |
| **S14** | `25/03 - 31/03/2027` | `WP5.3` / `WP5.4` | Ventana meteorológica de reserva, recorte de tomas de despegue/aterrizaje para anonimización en OneDrive CCCU y arranque de **Exp 6**. |
| **S15** | `01/04 - 07/04/2027` | `WP5.4` (**Hito M5**) | Completar **Exp 6**, análisis de fallos de extremo a extremo y generación final de figuras a 300 DPI con `scripts/generate-report-figures.py`. |
| **S16** | `08/04 - 14/04/2027` | `WP6.4` | Redactar el Capítulo 6 completo (*Findings*, *Evaluation* de `RQ1-RQ4` y *Discussion* cruzando literatura, método y datos sin meter citas nuevas). |
| **S17** | `15/04 - 21/04/2027` | `WP6.4` | Redactar el Capítulo 7 (*Conclusion* auditando qué objetivos del RP se cumplieron y cuáles variaron), pulir Capítulo 1 y escribir el `Abstract` ($\le 300$ palabras). Enviar borrador completo a Victor para revisión. |
| **S18** | `22/04 - 28/04/2027` | `WP6.5` | Maquetar y paginar de forma independiente **Appendices A-E** (`A1..E1`), asegurando que todo el seguimiento de proyecto esté en `Appendix D` y todas las tutorías en `Appendix E`. Cerrar `README.md` y manual de reproducción del repo. |
| **S19** | `29/04 - 05/05/2027` | `WP6.5` (**Hito M6**) | `29/04-03/05`: auditoría final de referencias Harvard, declaración AIAS Level 2, índices de figuras/tablas y prueba limpia de instalación (`uv sync && uv run pytest`). `04/05`: subida preventiva 24h antes. **`05/05/2027 (<14:00 UK)`**: cierre oficial en Blackboard/Turnitin. |

### Protocolo operativo de ética, privacidad GDPR y seguridad aérea AESA

Ninguna grabación con personas comienza sin la firma previa de Victor en `ETHICS-REVIEW-FORM`. Cada voluntario adulto lee `Participant-Information-0924.docx`, firma `Consent-form-0924.docx` y conserva derecho a retirar su participación antes de la agregación anónima de métricas. En GitHub nunca se publican vídeos brutos, caras identificables ni coordenadas de propiedades privadas; aunque entre 40 m y 100 m la cabeza humana ocupa menos de 5 píxeles, los tramos de despegue y aterrizaje a baja cota se recortan antes del procesado y los archivos originales se custodian únicamente en el OneDrive institucional de CCCU.

Antes de cada vuelo exterior en Categoría Abierta A1/A3 se comprueban cuatro puntos: número de operador UAS de AESA fijado en el dron y titulación A1/A3 en vigor; consulta del día en **ENAIRE Drones** descartando zonas CTR, espacios protegidos restringidos (ZEPA/LIC) y NOTAMs activos; operación dentro del alcance visual (`VLOS`) por debajo de `120 m` AGL con viento inferior a `25 km/h`; y perímetro libre de personas ajenas a la prueba.

### Control de versiones en Git, copias de seguridad y registro de Part A (15%)

El código vivirá en un repositorio privado de GitHub durante los meses de desarrollo (pasando a público en abril tras verificar que el historial está limpio de datos personales y pesos pesados), haciendo `git push` al terminar cada jornada para cubrir el riesgo `R6`. Todos los commits seguirán tu estándar en inglés con gitmoji:

```text
✨ feat: add sahi batched tile detector wrapper
🧪 test: verify zero file overlap across heridal splits
⚡ perf: export yolo11s weights to tensorrt fp16 engine
📊 data: freeze sha256 manifest for heridal partitions
```

El archivo `.gitignore` excluirá `data/raw/`, `data/processed/`, `data/field-footage/`, `*.pt`, `*.onnx`, `*.engine` y `.venv/`. Los pesos definitivos y las particiones procesadas se sincronizarán en **CCCU OneDrive** junto a un manifiesto de hashes para poder restaurarlos en minutos. Por último, después de cada tutoría quincenal con Victor dedicaremos cinco minutos a anotar el acta en `thesis/logs/appendix-e-meetings.md`, las horas reales frente al Gantt en `thesis/logs/appendix-d-progress.md` y cualquier ajuste acordado en `thesis/logs/appendix-c-changes.md`, dejando blindado el `15%` de *Part A: Development* desde el primer mes.
