# Plan de frontera e I+D para llevar SAR-VISION al máximo rendimiento

Este documento reúne una investigación exhaustiva de mejoras algorítmicas, arquitectónicas, matemáticas, de aceleración en GPU y de operación real de rescate para exprimir `SAR-VISION` hasta su techo físico y científico, manteniéndonos siempre dentro del marco aprobado en tu *Research Proposal* (y registrando cualquier ampliación menor en `Appendix C`).

Las propuestas cruzan cuatro fuentes verificadas hoy mismo:
1. **Forense empírico sobre tus propias predicciones reales en `HERIDAL test`** (`exp2b_ft_yolo11s_sahi640`, `337` víctimas reales).
2. **Literatura científica 2024 a 2026** sobre detección de objetos pequeños desde UAV (`YOLOv11-P2`, `SPD-Conv`, pérdida gaussiana `NWD`, `WBF`, teselado adaptativo `AMSHiNet` y teselado dinámico por altitud).
3. **Herramientas reales de búsqueda y rescate abierto e industrial** (`Accenture/AIR` de Aalto University, `ADIAT` de *Texas Search and Rescue TEXSAR*, `Loc8` y `DroneFinder`).
4. **Minería de las `2.420` tesis y artículos de tu base de datos local** (`tfg_corpus.db`, destacando *Shuvo et al., 2026* sobre destilación y colaboración humano-máquina en SAR, y la tesis *Ehnot, 2025* sobre evaluación operativa por distancia y resolución en vehículos no tripulados).

---

## 1. Diagnóstico forense de nuestro modelo actual: dónde está el margen oculto

Antes de proponer técnicas a ciegas, hemos auditado qué hizo exactamente tu primer modelo (`YOLOv11s` entrenado 25 épocas, `SAHI 640`, `20%` solape) sobre las **`337` personas reales de `HERIDAL test`**:

* **Detectadas hoy (`conf >= 0.35`, `IoU >= 0.50`):** **`247 / 337` (`73,3%`)** con solo `0,74` falsos positivos por imagen (`75` falsas alarmas totales en `101` fotos `4000x3000`).
* **Techo latente con confianza baja (`conf >= 0.05`, `IoU >= 0.50`):** **`271 / 337` (`80,4%`)**. Tu red **ya ha visto a otras `24` víctimas reales** (`+7,1 puntos` de *Recall*), pero les dio una confianza tímida entre `0.05` y `0.34`. Si bajáramos el umbral a lo bruto entrarían rocas, pero con un verificador inteligente (cromático + anomalía espectral + consenso entre teselas) podemos rescatar gran parte de esas `24` personas sin disparar las falsas alarmas.
* **Techo latente con caja desplazada o ajustada (`conf >= 0.05`, `IoU >= 0.25`):** **`304 / 337` (`90,2%` del dataset)**. Hay **`33` víctimas adicionales (`+9,8 puntos` de *Recall*)** donde el modelo **sí acertó encima de la persona**, pero la caja tuvo un `IoU` entre `0.25` y `0.49` y el criterio rígido `IoU >= 0.50` las dio por falladas.
* **¿Por qué esas `33` cajas quedaron con `IoU` entre `0.25` y `0.49`?** Por dos causas físicas medidas en tus datos:
  1. **`15` fallos caen justo sobre las costuras entre teselas `640x640`**. Con un `20%` de solape el margen de seguridad es de `128 px`, mientras que en `HERIDAL` el percentil 95 de persona más sombra proyectada mide `86,6 px` (con máximos de `119,8 px`). Muchos cuerpos quedan partidos casi por la mitad en la frontera del parche.
  2. **Las etiquetas XML originales de `HERIDAL` a menudo engloban a la persona junto con su sombra alargada en el suelo**, mientras que una red entrenada sobre recortes predice solo el cuerpo (`IoU ~ 0.38`). En un rescate real en montaña, poner una alerta justo encima del torso de la víctima significa encontrarla al `100%`.
* **Víctimas realmente invisibles hoy (`< 0.05`):** solo **`33 / 337` (`9,8%`)**.

Esta radiografía demuestra que superar el **`82% a 86%` de Recall estricto** (y rozar el **`90%` en localización operativa de rescate**) es totalmente alcanzable atacando causas concretas.

---

## 2. Catálogo de 25 mejoras de frontera analizadas en 6 ejes

Cada propuesta lleva una etiqueta clara de viabilidad:
* **`[SPRINT PÓSTER 07/01]`**: integrable en horas antes de subir el póster si quieres elevar aún más tus cifras actuales.
* **`[NÚCLEO TESIS ENE-MAR]`**: impacto alto y directo sobre los capítulos técnicos y experimentales de la memoria `U10838`.
* **`[BONUS I+D]`**: experimento diferencial para brillar en originalidad (`Part A.3 Initiative & Imagination`).
* **`[DESCARTADA]`**: técnica vistosa en teoría pero contraproducente o fuera de alcance en la práctica.

### Eje A. Geometría de teselado, fusión de cajas y métricas de rescate

#### A1. Escalado óptimo de tesela (`960x960` / `1024x1024` con solape `25-30%`) y teselado dinámico por altitud `[SPRINT PÓSTER 07/01]` `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** `640x640` se eligió pensando en personas de `15 px`, pero nuestra auditoría demostró que en `HERIDAL` la mediana real es `55,7 a 60,9 px` (hasta `120 px` con sombra). Pasar a teselas de `960` o `1024` con `25%` de solape (`256 px` de colchón en costuras) aporta `2,5 veces` más contexto visual alrededor de la persona para no confundir tocones con humanos, evita cortar sombras/cuerpos en los bordes y **reduce el número de teselas por foto `4000x3000` de `56` a solo `15 o 20`**.
* **Versión adaptativa por telemetría (papers UAV 2025):** si el dron vuela bajo (`< 45 m`, leído de `EXIF/SRT`), el sistema usa automáticamente teselas de `1024` o `1280` (muy rápido); si sube a `80-110 m`, cambia solo a teselas de `640` para proteger los objetivos de `15-25 px`.
* **Impacto esperado:** **`+3 a +6 pp` en `mAP@50`** (al corregir cajas partidas en costuras) y **`2x a 2,5x` más FPS** de golpe sin tocar siquiera TensorRT.

#### A2. Fusión ponderada `WBF` (*Weighted Boxes Fusion*) y `MOB` frente a `NMS / GreedyNMM` `[SPRINT PÓSTER 07/01]` `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** `NMS` borra cajas solapadas y `GreedyNMM` toma la envolvente máxima `min/max` (lo que a veces hincha demasiado la caja y la baja de `IoU 0.50`). **`WBF`** promedia las coordenadas ponderando por la confianza de cada tesela vecina y **sube la puntuación final cuando dos teselas solapadas coinciden en ver a la misma persona** (consenso multi-vista).
* **Impacto esperado:** **`+1,5 a +3,5 pp` en `mAP@50` y `mAP@50:95`**, coste computacional `< 1 ms` en CPU.

#### A3. Doble estándar de evaluación: `VOC/COCO IoU >= 0.50` + métrica operativa `SAR-APD` `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** Siguiendo a Pyrrö et al. (2021) (`Accenture/AIR`) y la estrategia de evaluación operativa de Ehnot (2025) en `tfg_corpus.db`, en búsqueda y rescate importa tanto la exactitud académica del recuadro (`IoU >= 0.50`) como la probabilidad real de que el recorte mostrado al rescatista contenga a la víctima (*Point-in-Box / Enclose SAR-APD*).
* **Impacto esperado:** Mantienes intacto el rigor comparativo (`IoU >= 0.50`) y demuestras empíricamente en una segunda columna que tu sistema ya localiza hasta al **`85-90%` de las víctimas reales** para un operador humano.

#### A4. Filtro físico de escala y proporción guiado por altitud (`GSD Spatial Prior`) `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** Conociendo la altura relativa $h$ y el `FOV` del dron, sabemos cuántos centímetros mide un píxel (`GSD`). Una persona vista desde arriba (de pie, agachada o tumbada con su sombra) ocupa una superficie física acotada (`~0,20 m²` a `~3,2 m²`). Cualquier candidato en píxeles que a `50 m` de altura equivalga a un objeto de `6 centímetros` o de `7 metros` recibe una penalización suave de plausibilidad física.
* **Impacto esperado:** Elimina entre un **`15%` y un `30%` de falsas alarmas** groseras (rocas gigantes, reflejos diminutos) cuando existe telemetría.

---

### Eje B. Arquitectura profunda, función de pérdida y entrenamiento aéreo

#### B1. Equivariancia rotacional cenital (`flipud=0.5`, rotaciones `90°/180°`, `copy-paste` aéreo y `60` épocas) `[SPRINT PÓSTER 07/01]`
* **Fundamento:** En fotos de calle (`COCO`), poner una imagen boca abajo carece de sentido. En fotografía cenital de dron (`-90°`), no existe "arriba" ni "abajo": rotar un parche `90°`, `180°` o `270°` o invertirlo verticalmente genera una escena aérea 100% realista. En nuestro primer entrenamiento `flipud` y `degrees` estaban en `0.0` (valores por defecto de Ultralytics). Activando `flipud=0.5`, `degrees=180` (o rotaciones exactas de `90°` sin interpolación borrosa), `copy_paste` de objetivos pequeños y subiendo de `25` a `55-60` épocas multiplicamos por cuatro la diversidad geométrica real sin inventar un solo dato falso.
* **Impacto esperado:** **`+4 a +7 pp` en `Recall` y `mAP@50`** (la mejora individual de mayor retorno por hora invertida).

#### B2. Cabeza de alta resolución `YOLOv11s-P2` (`stride = 4`) + bloques `SPD-Conv` `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** `YOLOv11` estándar detecta a partir del nivel `P3` (`stride = 8`, mapa `80x80`). Para personas a `90-120 m` (`12-22 px`), dividir entre 8 deja apenas `2x2` celdas activas. Definir un archivo `configs/yolo11s-p2.yaml` añadiendo una cuarta salida en `P2` (`stride = 4`, mapa `160x160`) y convolución sin pérdida espacial `SPD-Conv` conserva el detalle fino de objetivos diminutos (tendencia dominante en papers UAV 2024-2026 como *YOLO-SPN*).
* **Coste y encaje:** Aumenta el cómputo ~`35%`, pero cabe perfectamente en tus `6 GB` de VRAM. Comparar `YOLOv11s` frente a `YOLOv11s-P2` en el Capítulo 6 es una aportación arquitectónica de altísimo nivel académico.

#### B3. Pérdida híbrida `NWD` (*Normalized Wasserstein Distance*) + `CIoU / WIoU v3` `[BONUS I+D]`
* **Fundamento:** En cajas de `20x20 px`, desviar la predicción `3 píxeles` hunde el `IoU` de `1.0` a `0.58`, provocando gradientes bruscos durante el entrenamiento. `NWD` modela cada caja como una distribución gaussiana 2D y mide la distancia de Wasserstein entre distribuciones, ofreciendo gradientes suaves incluso cuando dos cajas pequeñas apenas se tocan.
* **Impacto esperado:** **`+2 a +4 pp` específicos en el tramo crítico `< 25 px` y `25-40 px`**. Se implementa limpio sobrescribiendo el cálculo de `bbox_loss` en una subclase ligera del `DetectionTrainer` de Ultralytics.

#### B4. Currículo aéreo en dos etapas (`VisDrone-Person / SARD` -> `HERIDAL`) `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** Saltar de `COCO` (fotos frontales de calle, `5,3%` de recall aéreo) directamente a `HERIDAL` (`2.370` cajas de entrenamiento) obliga a la red a aprender desde cero la perspectiva aérea con pocas muestras. Pre-entrenar primero el detector sobre las clases humanas de **`VisDrone-DET`** y **`SARD`** (decenas de miles de personas grabadas desde drones a distintas alturas y ángulos) y afinar después sobre `HERIDAL` limpio transfiere representaciones aéreas ricas sin contaminar jamás `HERIDAL test`.
* **Impacto esperado:** **`+3 a +6 pp` en generalización y `Recall`**, especialmente en posturas difíciles (personas tumbadas o agachadas).

#### B5. Escalado a `YOLOv11m` y Destilación de Conocimiento (*Teacher -> Student*) `[BONUS I+D]`
* **Fundamento:** Inspirado en *Shuvo et al. (2026)* de tu `tfg_corpus.db`: entrenar un maestro pesado (`YOLOv11m` o `RT-DETR-l` en GPU de Colab/Kaggle) para fijar el techo máximo de precisión, y destilar o comparar sus predicciones frente al estudiante rápido (`YOLOv11s` / `YOLOv11n`) desplegado en tu `RTX 4050`.
* **Impacto esperado:** Te da una gráfica de compromiso capacidad-velocidad impecable para defender por qué `YOLOv11s` es el punto dulce para portátiles de rescate.

---

### Eje C. Motor cromático dual, anomalía espectral `RX` y re-ranking de segunda etapa

#### C1. Modo dual de color: `CIE Lab` Angular (ropa conocida) + Detector de Anomalía Local `RX` en Anillo (ropa desconocida) `[NÚCLEO TESIS ENE-MAR]`
* **El problema oculto:** ¿Qué ocurre cuando desaparece un senderista y **nadie sabe de qué color iba vestido**? `Loc8` pierde casi toda su utilidad si no le indicas un color concreto.
* **La solución inspirada en `ADIAT` (TEXSAR) pero mejorada con IA:** `ADIAT` usa el algoritmo hiperespectral **Reed-Xiaoli (`RX`)** para buscar píxeles cuyo color se salga de la distribución estadística del paisaje, pero al aplicarlo a toda la foto marca miles de piedras brillantes. En `SAR-VISION` aplicaremos `RX` **únicamente sobre los candidatos humanos propuestos por `YOLOv11 + SAHI`**, comparando el color `CIE Lab` del torso interior (`recorte central 15%`) frente a la media $\boldsymbol{\mu}_{\text{anillo}}$ y matriz de covarianza $\boldsymbol{\Sigma}_{\text{anillo}}$ de un **anillo exterior de terreno (`3x` el tamaño de la caja)** alrededor de ese candidato:
  $$d_{\text{RX}}(\mathbf{x}) = (\mathbf{x} - \boldsymbol{\mu}_{\text{anillo}})^T \boldsymbol{\Sigma}_{\text{anillo}}^{-1} (\mathbf{x} - \boldsymbol{\mu}_{\text{anillo}})$$
* **Por qué es brillante:** Una roca gris rodeada de rocas grises o un matorral seco rodeado de matorrales secos tienen $d_{\text{RX}} \approx 0$ (no reciben bonus). En cambio, **cualquier tejido textil artificial, mochila, piel o prenda que contraste estadísticamente con su metro cuadrado inmediato de monte** dispara $d_{\text{RX}}$ aunque el operador no sepa qué ropa lleva la víctima, manteniendo siempre la regla no destructiva ($s_{\text{final}} \ge s_{\text{yolo}}$).

#### C2. Clasificador ligero de segunda etapa contra falsos positivos duros (*Hard-Negative Crop Verifier*) o `SigLIP` `[BONUS I+D]`
* **Fundamento:** Recordando nuestro forense, entre `conf = 0.10` y `0.34` viven **`+24` víctimas reales** mezcladas con rocas y tocones difíciles. Entrenar un clasificador binario diminuto (`MobileNetV4-Small` o `ConvNeXt-Tiny` sobre recortes `128x128` con contexto extraídos solo de `HERIDAL train`: personas reales frente a los falsos positivos que comete YOLO en `train`), o compararlo con embeddings texto-imagen de **`SigLIP-Base FP16`**, ejecutándolo **solo sobre los ~15 candidatos por imagen**, añade menos de `6 ms` por foto.
* **Impacto esperado:** Permite bajar el umbral primario de `SAHI` a `0.12` para capturar esas `+24` víctimas tímidas y dejar que el verificador limpie las rocas, subiendo simultáneamente **`Recall` y `Precision`**.

#### C3. Pista física de sombra proyectada coherente (*Cast-Shadow Gradient Cue*) `[BONUS I+D]`
* **Fundamento:** A diferencia de una bolsa de basura plana pegada al suelo o una flor/hoja, un cuerpo humano erguido o sentado en ladera soleada proyecta una sombra oscura alargada en una dirección solar constante en toda la foto. Medir si los candidatos de un mismo vuelo comparten un vector direccional de caída de luminancia adyacente aporta una característica física explicable y muy original.

---

### Eje D. Ultravelocidad en tu `RTX 4050`: de `2,50 FPS` a tiempo real (`10 a 30 FPS`)

#### D1. Compilación nativa a `TensorRT FP16 (.engine)` + `Batch = 16 / 32` en arquitectura Ada Lovelace `[SPRINT PÓSTER 07/01 - versión FP16 PyTorch/ONNX]` `[NÚCLEO TESIS ENE-MAR - TensorRT]`
* **Fundamento:** Hoy procesamos en `FP32` ocupando apenas **`507 MB` de tus `6.141 MB` de VRAM**. Tu `RTX 4050` (`sm_89`) tiene Tensor Cores de 4ª generación diseñados específicamente para `FP16`. Combinar **`FP16` + `batch=16 o 32` + fusión de capas en `TensorRT`** satura la GPU sin desbordar memoria (`< 1,2 GB` VRAM).
* **Impacto esperado:**
  * Solo activando `FP16` + `batch=16` en teselas de `960/1024`: subida inmediata de **`2,50 FPS` a `~7-11 FPS`** en fotos `4000x3000`.
  * Con motor compilado **`TensorRT FP16`**: **`~10-16 FPS` en 4K nativo (`60-100 ms` por foto completa)** con pérdida `< 0,2 pp` de `mAP@50`. Un vuelo completo de `600` fotos 4K en tarjeta SD pasa a analizarse en **menos de `45 segundos`**.

#### D2. Slicing en GPU sin copias (`Zero-Copy VRAM Unfold`) `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** El wrapper clásico recorta 56 arrays NumPy en CPU, los redimensiona/normaliza uno por uno en Python y los envía por el bus PCIe a la gráfica. Subiendo la imagen `4000x3000x3` `uint8` **una sola vez** a `cuda:0`, convirtiendo a `FP16` dentro de la GPU y extrayendo todas las teselas directamente en VRAM con `torch.nn.functional.unfold` (vistas de memoria sin copiar píxeles), eliminas de raíz el cuello de botella CPU-GPU.
* **Impacto esperado:** Ahorra **`30 a 70 ms` por fotograma 4K**.

#### D3. Cola de prioridad guiada por saliencia (`Priority-Queue SAHI`) frente a descarte peligroso de teselas `[NÚCLEO TESIS ENE-MAR]`
* **Análisis crítico honesto:** Muchos papers recientes (*AMSHiNet*) presumen de saltar el `80%` de las teselas usando una pasada previa a baja resolución. **Cuidado en rescate:** ya demostramos que a baja resolución (`FF-640`) YOLO pierde el `94,7%` de las personas en `COCO` y en `FF-1280` pierde el `91,7%` de las de `25-40 px`. Si saltas teselas donde el modelo grueso no vio nada, **volverás a dejar víctimas abandonadas en el monte**.
* **Cómo hacerlo bien y sin riesgo:**
  1. *En análisis post-vuelo de tarjeta SD:* **jamás descartar teselas de terreno** (solo cielo puro o agua homogénea verificada por entropía casi nula). Con `TensorRT FP16` a `12 FPS` no hace falta jugarse una vida por ahorrar `30 segundos`.
  2. *En directo (`stream` de emisora):* **ordenar las teselas en una cola de prioridad** por anomalía cromática rápida (`RX` en miniatura `< 2 ms`), evaluando primero las teselas con anomalías para que la alerta salte en pantalla en **`< 60 ms`** mientras el resto del fotograma termina en segundo plano. Cero pérdida de *Recall* y respuesta visual instantánea.

#### D4. Puerta de movimiento de cámara + Tracking temporal (`ByteTrack / Kalman`) para vídeo a `30 FPS` reales `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** En un vídeo de dron a `30 FPS`, entre el fotograma `t` y el `t+1` han pasado `33 ms`: el paisaje se solapa en un **`97-99%`**. Correr `SAHI` completo 30 veces por segundo sobre los mismos pinos es derrochar cómputo.
* **Solución de ingeniería:** Estimar en `1,5 ms` el desplazamiento del plano terrestre mediante flujo óptico rápido / homografía ORB-LK en miniatura:
  * Ejecutar **`SAHI` completo** solo en *keyframes* (cada vez que el encuadre avance un `15-20%` o cada `0,5 s`).
  * En los fotogramas intermedios, propagar y seguir las cajas activas con **`ByteTrack` / filtro de Kalman**.
  * Exigir **persistencia temporal** (por ejemplo, aparición en `>= 3` de `5` evaluaciones o seguimiento estable) para ascender una alerta a prioridad alta: las falsas alarmas fugaces por brillos en piedras caen en picado y el vídeo 4K/1080p corre fluido a **`25-30 FPS` reales** en tu portátil.

#### D5. Estudio empírico `FP32 vs FP16 vs INT8` `[BONUS I+D]`
* **Fundamento:** Medir cuantización `INT8` calibrada sobre `HERIDAL val`. En objetos diminutos `INT8` suele perder entre `2` y `5` puntos de sensibilidad frente a `FP16`; demostrar con datos reales dónde se rompe la cuantización extrema suma muchísimos puntos en evaluación crítica.

---

### Eje E. Funciones operativas de rescate en montaña que nadie espera en un TFG

Estas mejoras atacan problemas reales que sufren el **GREIM, SEPRONA, Bomberos y Protección Civil** en España y encajan al 100% en tu `WP4` (*Offline Incident Command Dashboard*):

#### E1. Intersección de rayo 3D contra Modelo Digital de Elevaciones Offline (`SRTM / IGN DEM GeoTIFF`) `[NÚCLEO TESIS ENE-MAR]`
* **Por qué marca una diferencia enorme:** Todos los proyectos estudiantiles proyectan la caja de píxeles asumiendo que el suelo es plano a la misma cota desde donde despegó el dron. En una **ladera de montaña de `30°`** (Guadarrama, Picos de Europa, Pirineos), si el dron vuela a `70 m` con cámara inclinada `-55°`, asumir suelo plano comete errores GPS de **`40 a 90 metros`**, mandando a los rescatistas al barranco equivocado.
* **Implementación 100% offline:** Guardar en local el archivo de altimetría `GeoTIFF` (`SRTM 30m` o `MDT05` gratuito del Instituto Geográfico Nacional de España, ocupa apenas **`5 a 15 MB`** para toda una sierra). Trazar el rayo óptico 3D desde el GPS y altitud del dron hasta chocar con la malla real de la montaña reduce el error de geolocalización a **`< 8-12 metros`** sin conexión a internet.

#### E2. Mapa de cobertura real y detector automático de "Puntos Ciegos no Rastrillados" (`Swath & PoD Heatmap`) `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** En coordinación de emergencias importa tanto ver dónde apareció un candidato como saber **qué trozos de ladera quedaron sin mirar** porque una ráfaga de viento desvió al dron o porque voló demasiado alto (`GSD` pobre).
* **Implementación:** Mientras `SAR-VISION` lee la telemetría `EXIF / DJI SRT`, dibuja sobre el mapa offline `Leaflet` la huella exacta barrida por la cámara en el suelo coloreada por probabilidad efectiva de detección (**Verde**: `GSD < 2,5 cm/px`, alta fiabilidad; **Ámbar**: `GSD 2,5-4,5 cm/px`; **Sin pintar**: hueco ciego entre pasadas). El jefe de operativo ve en 2 segundos dónde hay que mandar otra pasada de dron.

#### E3. Agrupación geoespacial multi-fotograma (`Geo-DBSCAN` de avistamientos) `[NÚCLEO TESIS ENE-MAR]`
* **Fundamento:** Cuando el dron sobrevuela a una víctima durante `6 segundos`, el detector dispara alerta en `12` fotogramas seguidos. En vez de inundar la pantalla con `12` chinchetas repetidas, un *clustering* espacial en metros reales (`radio <= 8 m`) agrupa todas las vistas en **un único Pin de Incidente** que conserva el recorte más nítido a `4x`, la confianza máxima, el número de fotogramas que lo confirman (`"Confirmado en 9 vistas"`) y el centroide GPS promediado (reduciendo además el error del GPS).

#### E4. Exportación táctica estándar de emergencias (`GPX 1.1` + `GeoJSON` + paquete `KML / ATAK CoT` + Ficha PDF Offline) `[BONUS I+D]`
* **Fundamento:** Además de `GPX` (Garmin/relojes GPS) y `GeoJSON`, generar con un clic una **Ficha de Rescate en HTML/PDF local** (foto ampliada, coordenadas `WGS84` y **`UTM`** que es la cuadrícula oficial que usan Guardia Civil y Bomberos en España, hora y radio de incertidumbre) más un archivo `KML / CoT` compatible con **ATAK / CivTAK** en móviles rugerizados sin red.

---

### Eje F. Técnicas estudiadas que conviene DESCARTAR (filtro anti-humo)

Ser un gran ingeniero también consiste en saber qué **no** meter y explicar por qué en el Capítulo 4:

| Técnica descartada | Por qué parece atractiva | Por qué es una trampa real para `SAR-VISION` |
| :--- | :--- | :--- |
| **Super-resolución generativa (`ESRGAN / Diffusion`) antes de YOLO** `[DESCARTADA]` | "Agrandar y enfocar con IA los recortes borrosos de 20 px antes de detectar". | Las GANs inventan texturas plausibles donde no hay información óptica real (convierten piedras y arbustos en siluetas falsas), multiplican por `20x` la latencia y arruinan la validez forense de un rescate. |
| **Modelos fundacionales gigantes por tesela (`SAM 2` / `GroundingDINO` en las 63 teselas)** `[DESCARTADA]` | Detección abierta sin entrenar. | Pasar un ViT pesado por 63 teselas hunde la `RTX 4050` a `< 0,10 FPS`, desborda los `6 GB` de VRAM y en objetos cenitales de `25 px` rinde peor que `YOLOv11` especializado. *(Solo tiene sentido `SigLIP` ligero en etapa 2 sobre ~10 recortes ya filtrados).* |
| **Correr el modelo dentro del procesador interno del dron comercial DJI** `[DESCARTADA]` | "Dron 100% autónomo sin portátil". | Los drones de consumo (DJI Mini/Air/Mavic) tienen firmware cerrado sin GPU accesible; añadir una placa `Jetson Orin` externa exige dron industrial pesado, reduce el tiempo de vuelo y choca con certificaciones AESA Categoría Abierta A1/A3. El portátil en tierra vale para cualquier dron existente a coste cero. |
| **Descarte ciego de teselas en análisis post-vuelo** `[DESCARTADA]` | Subir artificialmente a `60 FPS` saltándose el `85%` de la foto. | Cualquier tesela descartada sin inspeccionar en modo forense puede contener al desaparecido. La velocidad se gana con `TensorRT FP16`, `unfold` en GPU y teselas de `960/1024`, nunca sacrificando vidas potenciales. |

---

## 3. Matriz maestra de priorización (Impacto vs Esfuerzo vs Riesgo)

| Prioridad | Mejora concreta | Ganancia principal | Esfuerzo | Cuándo ejecutarla |
| :---: | :--- | :--- | :---: | :--- |
| **P1** | **B1.** Reentrenamiento aéreo pro (`flipud=0.5`, rotaciones `90°/180°`, `55` épocas) | **`+4 a +7 pp` Recall / mAP@50** | Bajo (`~3 h` GPU) | **Opcional antes del `07/01`** o Semana `14/01` |
| **P2** | **A1 + A2.** Teselas `960/1024` (`25-30%` overlap) + fusión **`WBF`** | **`+3 a +6 pp` mAP@50 y `2x` FPS** | Muy bajo (`2 h` código) | **Opcional antes del `07/01`** o Semana `14/01` |
| **P3** | **D1 (fase 1).** Inferencia `FP16` + `batch=16` en tu `RTX 4050` | **Subir de `2,5 FPS` a `~7-10 FPS`** | Muy bajo (`1 h`) | **Opcional antes del `07/01`** |
| **P4** | **C1.** Motor cromático dual: `CIE Lab` angular + Anomalía Local **`RX`** en anillo | **Funciona con y sin color de ropa conocido** | Medio (`1-2 días`) | **Enero 2027 (`WP3.3`)** |
| **P5** | **B2 + B4.** `YOLOv11s-P2` (`stride=4`) + pre-entrenamiento `VisDrone/SARD -> HERIDAL` | **Techo máximo en `< 25 px` (`>82-85%` R)** | Medio (`3-4 días`) | **Finales Ene 2027 (`WP3.2`)** |
| **P6** | **D1 (fase 2) + D2 + D4.** `TensorRT FP16` + `VRAM Unfold` + `ByteTrack` motion-gating | **`12-16 FPS` en fotos 4K y `30 FPS` en vídeo** | Medio (`3-4 días`) | **Febrero 2027 (`WP3.4`)** |
| **P7** | **E1 + E2 + E3.** Proyección 3D con **`DEM` offline (IGN/SRTM)** + Mapa de puntos ciegos + `Geo-DBSCAN` | **Error GPS `< 10 m` en ladera y valor real GREIM** | Medio (`4-5 días`) | **Feb - Mar 2027 (`WP4`)** |
| **P8** | **A3 + M-23 + M-24.** Métrica `SAR-APD`, curva operativa de altitud máxima segura y validación cruzada en vídeo real **`VAPEPA`** | **Evaluación científica de nivel publicación** | Bajo-Medio (`2-3 días`) | **Marzo 2027 (`WP5`)** |
| **P9** | **B3 / C2 / E4.** Pérdida `NWD`, re-ranking `SigLIP` vs `CIE Lab+RX`, ficha PDF `UTM` + `KML/CoT` | **Puntos extra de originalidad (`Part A.3`)** | Modular (`opcional`) | **Si vamos con margen en Feb-Mar** |

---

## 4. Estrategia de cómputo (RTX 4050 local vs Google AI Pro / Colab)

* **Regla de oro para métricas de velocidad (`FPS` / `VRAM`):** toda evaluación final de inferencia y tiempos se ejecuta siempre en tu **`RTX 4050 Laptop (6 GB)`** local, porque es el hardware real de portátil de campo que defiende el TFG (sin servidores en la nube).
* **Entrenamiento en nube (Google AI Pro / Colab):**
  * **`T4` (15 GB, Turing 2018):** **No compensa.** Es igual o más lenta que tu `RTX 4050` (Ada Lovelace 2023) y pierdes `30-45 min` subiendo `HERIDAL` (`8 GB`) y descomprimiendo en cada sesión.
  * **`L4` (24 GB, Ada Lovelace):** **`2,5x a 3x` más rápida** que tu portátil, consumo bajo de unidades de cómputo. Ideal si quieres acelerar `P1` hoy o entrenar `P5` en enero.
  * **`A100` (40 GB / 80 GB):** **`6x a 8x` más rápida** (`55` épocas en `~20-25 min`), aunque consume más créditos por hora. Su mayor retorno real está en **`P5` (`VisDrone/SARD` + `YOLOv11s-P2` + `YOLOv11m`)**, donde los `6 GB` locales sí limitan el tamaño de lote.

---

## 5. Estrategia de Git y GitHub (commits atómicos, progresivos y humanos)

Antes de ejecutar `P1 + P2 + P3` inicializamos el repositorio Git en `C:\Users\barri\OneDrive\Desktop\TFG` (verificando `.gitignore` para excluir datos pesados, pesos `.pt` y temporales) y lo publicamos en GitHub (`santiagocsdev/sar-vision`, previa confirmación de visibilidad pública/privada) para que el código QR del póster apunte a un repositorio real y auditable.

En lugar de un único commit gigante, construiremos un historial limpio y natural con formato **gitmoji + tipo + descripción en inglés**, reflejando el avance real por bloques lógicos:
1. `🎉 init: bootstrap sar-vision workspace, pyproject config and master plans` (estructura base, `.gitignore`, `pyproject.toml`, `TFG_MASTER_GUIDE.md` y planes).
2. `✨ feat: add heridal voc parser, leakage-free split manifest and tiling engine` (`src/sar_vision/common/`, `src/sar_vision/data/`, `scripts/prepare-heridal.py`, `scripts/audit-dataset.py`).
3. `✨ feat: implement yolo11+sahi detector, cielab chromatic weighting and telemetry projector` (`src/sar_vision/detection/`, `chromatic/`, `telemetry/`, `evaluation/`).
4. `✅ test: add data integrity, unit and offline air-gap verification suites` (`tests/` completos + resultados verificados).
5. `📊 docs: add real heridal benchmark tables, figures and a1 poster generator` (`results/`, `poster/`).
6. Y a partir de aquí, **un commit independiente y limpio por cada mejora de `P1–P9`** (ej. `✨ feat: add weighted boxes fusion (wbf) and dynamic tile sizing`, `⚡ perf: enable fp16 batched inference for sahi pipeline`, `♻️ refactor: update a1 poster figures and live github qr code`).

---

## 6. Decisión ejecutiva: Opción 1 ("Turbo Póster") seleccionada

Hoy es **`30/12/2026`** y el objetivo inmediato antes del **`07/01/2027 14:00 UK`** es ejecutar el bloque **"Turbo Póster"** en este orden exacto:
1. **Git + GitHub:** commits estructurados iniciales + creación del repositorio remoto (confirmando visibilidad) para activar el QR real.
2. **`P2` (Teselas `960x960` con `25%` solape + fusión `WBF`):** código + tests unitarios nuevos + preparación de tiles `960` de `train/val`.
3. **`P1` (Reentrenamiento aéreo pro):** `YOLOv11s` con equivariancia cenital (`flipud=0.5`, rotaciones `90°/180°`, `copy_paste`, `55` épocas) en tu `RTX 4050` (o `L4/A100` en Colab si decides usarlo).
4. **`P3` (Inferencia `FP16` + `batch=16`):** benchmark real en tu `RTX 4050` sobre `HERIDAL test` (`n=101`, umbrales fijados estrictamente en `val`).
5. **Actualización del Póster A1 Final:** si supera al `73,5% mAP@50 / 2,50 FPS` actual, regenerar `Figure 1`, KPIs, QR real sin `(placeholder)` y exportar `.pptx` y `.pdf` definitivos vía PowerPoint COM.

Todo el arsenal de enero-marzo (`P4` motor `RX`, `P5` `YOLOv11s-P2` + `VisDrone`, `P6` `TensorRT + ByteTrack`, `P7` `DEM 3D + mapa de puntos ciegos + Geo-DBSCAN`, `P8–P9`) se ejecutará de forma incremental justo después de defender el póster el `13/01/2027`.
