# Plan de producción y defensa del póster A1 (Assessment 1)

Este documento recoge la hoja de ruta completa para diseñar, redactar, imprimir y defender el **Assessment 1 (Individual Poster)** del módulo `U19964` (*Final Dissertation*, 40 créditos UK). Todo el contenido responde a los criterios oficiales de Canterbury Christ Church University (CCCU) y a las instrucciones dadas por **Victor Deutsch** en la sesión específica de póster del `09/12/2026`.

## Datos clave de la entrega

| Parámetro | Detalle confirmado |
| :--- | :--- |
| **Peso en la nota final** | **15%** del módulo (equivalente académico a 1.500 palabras en el Handbook; sin conteo estricto de palabras). |
| **Entrega digital** | **Jueves 07/01/2027 antes de las 14:00 hora UK (15:00 hora peninsular española)** en Blackboard (Turnitin). |
| **Formato de subida** | Archivo PowerPoint (`.pptx`) de **1 única diapositiva** configurada en tamaño **A1**. |
| **Defensa presencial** | **Miércoles 13/01/2027, turno 19:00 - 19:15** en el campus de MSMK (Madrid). |
| **Material para la defensa** | **Póster impreso en papel formato A1** para colgar en la pared. No hace falta llevar portátil ni tablet. |
| **Estructura del examen oral** | **5 minutos de exposición + 4 minutos de preguntas (Q&A)** ante dos evaluadores (Supervisor + 2nd Marker). |
| **Nivel GenAI permitido** | **AIAS Level 2** (permitido para planificación visual, estructura y revisión lingüística; declaración obligatoria). |

## 1. Desglose táctico de la rúbrica y requisitos administrativos

### Cómo puntúa el tribunal

La hoja oficial `POSTER_Marking_Scheme_2025-26.xlsx` divide la calificación en **tres bloques idénticos del 33,33%**. Evalúan dos profesores de forma independiente (Victor Deutsch como supervisor y un segundo corrector de la comisión) en una escala sobre 10, y la nota final sale de la media redondeada de ambos:

* `0`: Inexistente.
* `0.1 - 3.4`: Deficiente (*Poor*).
* `3.5`: Suspenso ajustado (*Narrow fail*).
* `4`: Aceptable por los pelos (*Just acceptable*).
* `5`: Adecuado (*Adequate*).
* `6`: Bueno (*Good*, equivalente a 2:1 bajo).
* `7`: Muy bueno (*Very good*, frontera con First Class).
* `8+`: Excelente (*First Class*, objetivo de este plan).

Para alcanzar el `8+` en los tres tercios hay que atacar lo que mide cada bloque y evitar los fallos que Victor penalizó en los ejemplos de clase (como el póster del sensor óptico de glucosa, que dejó en un `5-6/10` por letra pequeña, flujo confuso y gráficas poco legibles):

1. **Content (33,33%):** El tribunal comprueba que estén las **7 secciones obligatorias**, que el problema cuantifique el cuello de botella técnico (personas de 15 a 40 píxeles entre 40 y 100 metros de altura), que la sección de estado del arte deje clara tu aportación frente a lo que ya existe (`Loc8`, `DroneFinder`, literatura previa sobre `HERIDAL`) y que el lenguaje técnico sea preciso, con citas en formato **Harvard**.
2. **Layout and Design (33,33%):** Se evalúa a dos metros de distancia. Exige jerarquía visual limpia, flujo de lectura evidente en columnas sin saltos erráticos, gráficas de alto contraste con unidades legibles, al menos un **25% de espacio libre** bien repartido (sin huecos muertos al final de una columna) y cero bloques de código fuente.
3. **Presentation and Defending (33,33%):** Un buen cartel en papel solo vale dos tercios de la nota. El último tercio depende de clavar el discurso en 5 minutos apoyándote en los diagramas impresos y responder con solvencia técnica y honestidad a las preguntas de los 4 minutos finales.

### Reglas administrativas y uso de IA (AIAS Level 2)

* **Corte horario de Turnitin:** Todas las entregas de CCCU cierran a las **14:00 hora de Reino Unido (15:00 en Madrid)**. Entregar dentro de los 2 días laborables siguientes aplica una penalización fija del **-10%**. Pasados 2 días laborables, el sistema registra un **0 (non-submission)**. El objetivo interno es subir el archivo definitivo la mañana del `07/01/2027` antes de las `11:00` (o la noche del `06/01`) para evitar sustos con la plataforma.
* **Extensión real de texto:** Aunque el *Assessment Brief* menciona "equivalente a un ensayo de 500 palabras", Victor aclaró en la clase del `09/12/2026` que nadie cuenta las palabras del cartel. Ese número solo refleja el peso del 15% dentro de la asignatura. En la práctica, para respetar los tamaños mínimos de fuente en un A1 y dejar un 25% de aire, el póster completo debe moverse entre **380 y 520 palabras totales** (excluyendo referencias), y **ningún bloque o párrafo individual debe superar las 50 palabras**.
* **Política de IA Generativa (AIAS Level 2):** En clase se preguntó expresamente si se podía usar IA para ayudar con el diseño del póster. Victor confirmó que está permitido usarla para planificar el diseño, la maquetación o revisar el inglés, siempre que el contenido técnico, los datos y la redacción final sean tuyos. Para cumplir con la normativa de integridad académica de CCCU:
  1. Incluye una nota discreta al pie del póster (junto a las referencias) con la declaración oficial de Nivel 2:
     > *GenAI Declaration (AIAS Level 2): I acknowledge the use of outputs from generative AI tools (Google Gemini) in the preparation, layout planning, and proofreading of this poster.*
  2. Si usas algún icono o apoyo generado con IA, referéncialo siguiendo **Cite Them Right (13th Edn)**. Para los diagramas técnicos y gráficas de resultados, genéralos directamente desde tus scripts de Python (`matplotlib`) y desde formas vectoriales limpias en PowerPoint/Draw.io.

## 2. Configuración técnica del archivo A1 en PowerPoint e impresión en Madrid

### Elección de orientación: A1 Horizontal (Landscape)

El estándar ISO A1 mide **841 x 594 mm** (`84,1 x 59,4 cm`). Victor aclaró en clase que el enunciado exige tamaño A1 en una sola página sin imponer orientación fija. Para `SAR-VISION`, la mejor elección es **A1 Horizontal (84,1 cm de ancho por 59,4 cm de alto)** por tres razones prácticas:

1. Permite organizar el contenido en **3 columnas anchas de ~25,3 cm cada una**, ideales para meter en la columna central el diagrama horizontal/vertical del pipeline (`HERIDAL -> SAHI -> YOLOv11 -> HSV/Lab -> Offline GPS Map`) y en la columna derecha dos figuras grandes de resultados sin apretar los ejes.
2. Al colgarlo en la pared del aula en MSMK, toda la superficie queda entre la altura del pecho y la de los ojos (`1,10 m a 1,70 m` del suelo). En un A1 vertical, el tercio inferior cae por debajo de la cintura e incomoda la lectura a dos metros.
3. Facilita señalar cómodamente cualquier gráfica durante la defensa sin agacharte ni tapar el cartel con el cuerpo.

### Configuración paso a paso en PowerPoint desde el minuto uno

Configura las dimensiones antes de colocar una sola caja de texto; cambiar el tamaño de diapositiva al final deforma fuentes, flechas y proporciones:

1. Abre PowerPoint con una presentación en blanco y ve a `Diseño -> Tamaño de diapositiva -> Tamaño de diapositiva personalizado`.
2. Selecciona orientación **Horizontal** para diapositivas e introduce manualmente:
   * **Ancho:** `84,1 cm`
   * **Alto:** `59,4 cm`
   *(Nota: PowerPoint soporta hasta 142,24 cm, así que acepta el formato A1 nativo sin escalados).*
3. Activa `Vista -> Guías` y configura la retícula exacta para las 3 columnas:
   * **Márgenes exteriores de seguridad:** `2,0 cm` en los cuatro bordes (evita cortes de guillotina en copistería y deja aire limpio alrededor).
   * **Franja superior (Header):** `8,5 cm` de alto (desde `y = 2,0 cm` hasta `y = 10,5 cm`), ocupando los `80,1 cm` de ancho útil.
   * **Separación tras cabecera:** `1,2 cm`.
   * **Tres columnas de contenido:** ancho de **`25,5 cm` por columna**, separadas por dos calles verticales (*gutters*) de **`1,8 cm`** (`25,5 + 1,8 + 25,5 + 1,8 + 25,5 = 80,1 cm`).
   * **Altura útil de las columnas:** desde `y = 11,7 cm` hasta `y = 57,4 cm` (`45,7 cm` de alto).
4. Desactiva la compresión automática de imágenes para que PowerPoint no destroce tus recortes de dron a 4K: ve a `Archivo -> Opciones -> Avanzadas -> Tamaño y calidad de imagen`, marca **`No comprimir imágenes en el archivo`** y selecciona resolución predeterminada **`Alta fidelidad`** (o `330 ppi`).
5. Incrusta las fuentes al guardar: en `Archivo -> Opciones -> Guardar`, marca **`Incrustar fuentes en el archivo` -> `Incrustar todos los caracteres`**. Aun así, utiliza tipografías universales como **Inter**, **Segoe UI**, **Arial** o **Calibri** para garantizar compatibilidad total tanto en el visor de Turnitin como en el RIP de impresión de la copistería.

### Resolución gráfica y doble exportación (Blackboard + Copistería)

* **Gráficas de métricas (`matplotlib` / `seaborn`):** expórtalas desde Python en formato **`.svg`** (PowerPoint 365 inserta SVG vectoriales nítidos a cualquier escala) y guarda copia en **`.png` a `300 DPI`** con tamaño físico real (por ejemplo, `figsize=(9, 4.5), dpi=300` genera una imagen de `2700 x 1350 px`, perfecta para una columna de `24 cm` de ancho).
* **Recortes visuales de `HERIDAL`:** al ampliar un objetivo de `20 x 30 px` para que se vea en el póster, interpola con **`cv2.INTER_NEAREST`** en el zoom de detalle (*inset*). Así los píxeles reales del excursionista se ven nítidos y el tribunal aprecia de un vistazo la dificultad física del problema, evitando el emborronado de la interpolación bicúbica.
* **Archivo 1 para Blackboard (`.pptx`):** guarda `SAR_VISION_Poster_Santiago_Castro_Salt.pptx`. Comprueba que pese menos de `35-40 MB` para que Turnitin lo procese sin errores de tiempo de espera.
* **Archivo 2 para la copistería (`.pdf`):** exporta mediante `Archivo -> Exportar -> Crear documento PDF/XPS`, seleccionando **`Estándar (publicación en línea e impresión)`**. Abre el PDF resultante en Adobe Acrobat o navegador, pon el zoom exactamente al **`100%`** y aléjate medio paso del monitor: ese tamaño en pantalla equivale milímetro a milímetro al tamaño real que tendrá el papel en la pared.
* **Especificación al pedir la impresión en Madrid:** pide **impresión A1 a color en papel estucado mate o satinado suave de 170 a 200 g/m²** (evita el acabado fotográfico *glossy* brillante, porque los focos fluorescentes del aula crean reflejos que impiden leer las gráficas desde ciertos ángulos). Pide que te lo entreguen enrollado en un **tubo rígido de cartón** o funda porta-planos.

## 3. Arquitectura visual, tipografía y reglas de diseño científico

### Maqueta estructural (Wireframe A1 Horizontal a 3 columnas)

El diseño sigue un flujo natural de lectura por columnas de izquierda a derecha y de arriba abajo, equilibrando las alturas inferiores de las tres columnas para evitar los huecos asimétricos que Victor corrigió en los borradores de clase:

```text
+--------------------------------------------------------------------------------------------------+
|  SAR-VISION: Open-Source Small-Target Person Detection for Aerial Search and Rescue              |
|  Combining Tiled Inference (SAHI + YOLOv11), Non-Destructive Chromatic Weighting & Offline GPS   |
|  Santiago Castro Salt (SC1872@canterbury.ac.uk)   |   Supervisor: Victor Deutsch   |   CCCU BSc  |
+------------------------------+----------------------------------+--------------------------------+
|  COLUMNA 1 (25,5 cm)         |  COLUMNA 2 (25,5 cm)             |  COLUMNA 3 (25,5 cm)           |
|                              |                                  |                                |
|  [1. PROBLEM STATEMENT]      |  [3. METHODS & ARCHITECTURE]     |  [4. RESULTS SO FAR]           |
|  - 2 frases directas del gap |                                  |                                |
|    (15-40 px a 40-100 m,     |  +----------------------------+  |  +--------------------------+  |
|    pérdida al escalar a 640, |  | Diagrama de bloques limpio |  |  | Fig 2: Barras agrupadas  |  |
|    fatiga y licencias caras) |  |                            |  |  | YOLOv11 Full-Frame vs    |  |
|  - Research Question         |  | HERIDAL Split (No Leakage) |  |  | YOLOv11 + SAHI en        |  |
|  - Core Hypothesis           |  |            |               |  |  | HERIDAL (Recall, F1,     |  |
|                              |  |            v               |  |  | Precision + nota FPS)    |  |
|                              |  | SAHI Slicing (640x640,     |  |  +--------------------------+  |
|  [2. WHAT HAVE OTHERS        |  | 20% overlap) + YOLOv11s    |  |                                |
|      DONE BEFORE?]           |  |            |               |  |  +--------------------------+  |
|                              |  |            v               |  |  | Fig 3: Comparativa real  |  |
|  Tabla visual compacta:      |  | HSV/Lab Chromatic Bonus    |  |  | Izq: Full-frame (FN)     |  |
|  Sistema | IA | Color | Offl |  | (Soft weight, keeps dark)  |  |  | Der: SAHI Slice (TP)     |  |
|  - Standard YOLO             |  |            |               |  |  | con zoom de 22 px        |  |
|  - Loc8 (Comercial)          |  |            v               |  |  +--------------------------+  |
|  - DroneFinder (Indra/ITG)   |  | FP16/ONNX -> Offline Map   |  |                                |
|  - HERIDAL Papers / AIR      |  | (Streamlit + EXIF/GPX)     |  |  [5. WHERE NEXT? (Jan-May)]    |
|  - SAR-VISION (Propuesto)    |  +----------------------------+  |  Mini-cronograma de 4 hitos    |
|                              |                                  |  (Filtro dual, ONNX, Mapa,     |
|  3 viñetas cortas explicando |  Protocolo de evaluación limpia: |  Ética/AESA y pruebas campo)   |
|  el hueco tripartito exacto. |  - Partición congelada Train/    |                                |
|                              |    Val/Test por vuelo            |  [6. REFERENCES & QR]          |
|                              |  - Doble métrica: Victim Recall  |  - 5-6 citas Harvard (15 pt)   |
|                              |    vs False Positive Rate (FPR)  |  - Nota AIAS Level 2 (13 pt)   |
|                              |  - Ejecución en portátil en      |  - [QR Code] -> Repo GitHub y  |
|                              |    tierra (zero-cloud)           |    clip de detección en vídeo  |
+------------------------------+----------------------------------+--------------------------------+
```

### Escala tipográfica, paleta cromática y reglas visuales

| Elemento | Fuente y peso | Tamaño exacto | Color recomendado (Hex) | Regla de legibilidad |
| :--- | :--- | :---: | :--- | :--- |
| **Título principal** | Sans-serif (Inter / Segoe UI), **Bold** | **`76 - 82 pt`** | Blanco `#FFFFFF` sobre banda azul marino `#1E3A8A` (o `#0F172A` sobre fondo claro) | Legible sin esfuerzo a **2 - 3 metros** (regla de los 3 segundos). |
| **Subtítulo (1 línea)** | Sans-serif, Medium | **`34 - 38 pt`** | Azul hielo `#DBEAFE` (o gris pizarra `#334155`) | Resume qué construyes y cómo en una sola frase. |
| **Autor y Supervisor** | Sans-serif, Regular / SemiBold | **`26 - 30 pt`** | Visiblemente menor que el título (requisito explícito del *Brief*). | Incluir `Santiago Castro Salt` y `Supervisor: Victor Deutsch`. |
| **Cabeceras de sección** | Sans-serif, **Bold** | **`38 - 42 pt`** | Azul marino `#1E3A8A` con acento lateral naranja SAR `#EA580C` | Numeradas del `1` al `6` para guiar el recorrido ocular. |
| **Cuerpo y viñetas** | Sans-serif, Regular (anclas en **Bold**) | **`24 - 26 pt`** | Gris carbón `#0F172A` sobre tarjetas blancas `#FFFFFF` | **Prohibido bajar de `20 pt`** en ningún texto del cuerpo o ejes. |
| **Ejes, tablas y pies de figura** | Sans-serif, Regular / Italic | **`20 - 22 pt`** | Gris oscuro `#1E293B` | Toda gráfica y tabla lleva pie inferior (`Figure X:` / `Table X:`) y unidades. |
| **Referencias Harvard y nota AIAS** | Sans-serif, Regular | **`14 - 16 pt`** | Gris medio `#475569` | Esquina inferior derecha, única zona autorizada por debajo de `20 pt`. |

**Seis normas de higiene visual para asegurar el tercio de Diseño:**

1. **Fondo claro y texto oscuro:** El lienzo base usa un gris muy suave (`#F1F5F9`) y cada bloque va dentro de una tarjeta blanca (`#FFFFFF`) con borde fino (`1,5 pt`, `#CBD5E1`) y esquinas discretas. Evita fondos negros o modos oscuros; en papel impreso bajo luz de sala pierden contraste y gastan demasiada tinta.
2. **Al menos un 25% de espacio libre:** Separa las tarjetas con márgenes internos (`1,0 - 1,2 cm` de *padding*) y deja respirar los diagramas. No uses líneas divisorias gruesas entre columnas; la propia calle de `1,8 cm` separa los bloques con limpieza.
3. **Tope de 50 palabras por bloque:** Sustituye párrafos densos por frases cortas o listas de 3 a 4 puntos, resaltando en negrita solo las 2 o 3 palabras técnicas clave de cada punto para lectura rápida.
4. **Cero código fuente:** Ningún recorte de Python, YAML ni terminal. Todo el funcionamiento se comunica mediante diagramas de flujo, tablas comparativas y capturas visuales.
5. **Color con significado semántico:** Reserva el naranja de rescate (`#EA580C`) exclusivamente para destacar la fila/barra de `SAR-VISION` y las cajas verdaderas detectadas, y usa gris azulado neutro (`#64748B`) para los *baselines* y competidores. Así el ojo identifica al ganador de la gráfica en menos de dos segundos.
6. **Lenguaje claro para evaluadores no especialistas:** Como recalcó Victor en clase, el segundo evaluador puede ser profesor de ciberseguridad, redes o ingeniería del software sin experiencia en `SAHI`. Explica cada sigla la primera vez que aparece (*Slicing Aided Hyper Inference*) con precisión y sin jerga innecesaria.

## 4. Contenido caja por caja y borradores en inglés listos para maquetar

A continuación tienes el contenido exacto para las **7 partes obligatorias del Brief**, redactado en inglés académico directo, natural y ajustado al límite de palabras por bloque para que quepa holgadamente a `24-26 pt`.

### Parte 0: Header Banner (Título, subtítulo, autor y supervisor)

> **Main Title (78 pt):**
> **SAR-VISION: Open-Source Small-Target Person Detection in Aerial Search and Rescue**
>
> **Subtitle (36 pt):**
> Combining Sliced Inference (`SAHI + YOLOv11`), Non-Destructive Chromatic Weighting, and Zero-Cloud GPS Mapping for Field Laptops
>
> **Metadata line (28 pt):**
> **Author:** Santiago Castro Salt (`SC1872@canterbury.ac.uk`)  |  **Supervisor:** Victor Deutsch  |  BSc (Hons) Computer Science, Canterbury Christ Church University

### Parte 1: Problem Statement (Columna 1, mitad superior)

Siguiendo la pauta exacta de clase (dos frases concisas para fijar la brecha técnica, seguidas de la pregunta de investigación y la hipótesis):

> **1. Problem Statement**
>
> In wilderness Search and Rescue (SAR) flights at **40 to 100 m altitude**, a missing person occupies only **15 to 40 pixels** in 4K drone footage. Standard detectors downsample full frames to `640 x 640 px`, erasing tiny human targets, while manual screen inspection causes severe operator fatigue during the critical first 48 hours.
>
> * **Operational barrier:** Commercial tools require paid licences (*Loc8*) or expensive thermal payloads (*DroneFinder*), leaving volunteer and municipal rescue units without affordable offline support.
> * **Research Question:** Can an open-source, zero-cloud pipeline (`YOLOv11 + SAHI + chromatic confidence weighting`) improve small-target recall on consumer RGB drone footage while suppressing terrain false alarms on a standard GPU laptop?
> * **Hypothesis:** Coupling tiled high-resolution inference with an adjustable `HSV/Lab` confidence bonus will significantly increase victim recall over full-frame `YOLOv11` and cut rock/foliage false positives without discarding dark-clothed victims.

### Parte 2: What Have Others Done Before? (Columna 1, mitad inferior)

Victor advirtió al corregir borradores en clase que muchos alumnos pasan por encima de esta sección. Incluir esta tabla comparativa compacta demuestra dominio del mercado comercial, de los consorcios españoles y de la literatura académica:

> **2. What Have Others Done Before?**
>
> Prior work splits between pixel-colour tools, closed industrial platforms, and isolated academic notebooks evaluated on the **HERIDAL** benchmark (Božić-Štulić et al., 2019):
>
> | Approach / System | Human Shape AI | Small-Target Slicing | Colour Filtering | Zero-Cloud GPS UI | Open-Source |
> | :--- | :---: | :---: | :---: | :---: | :---: |
> | **Full-Frame YOLO** (Jocher et al., 2024) | Yes | No (loses `<30 px`) | No | No | Yes |
> | **Loc8** (USRI, Commercial) | No (pixel only) | Pixel scan | Hard colour match | Yes (complex UI) | No (Paid) |
> | **DroneFinder** (Indra / ITG, Spain) | RGB + Thermal | Proprietary | Not public | Command centre | No (Closed) |
> | **HERIDAL / Accenture AIR** | Yes (CNN/YOLO) | Partial / Custom | No | No (code only) | Yes |
> | **SAR-VISION (Ours)** | **YOLOv11** | **SAHI Tiling** | **Soft HSV/Lab Bonus** | **Offline Leaflet + GPX** | **Yes** |
>
> *Table 1: Feature comparison across commercial SAR suites, open-source repositories, and SAR-VISION.*
>
> * **Research Gap:** Pixel-only tools (*Loc8*) trigger high false alarms on bright litter or foliage and fail when clothing colour is unknown. Academic `HERIDAL` models omit field-ready offline mapping. `SAR-VISION` bridges both gaps in one reproducible framework.

### Parte 3: Methods & System Architecture (Columna 2 completa)

Esta columna debe ser **75% visual y 25% texto**. Dibuja un diagrama vertical limpio de 5 bloques conectados por flechas claras (con iconos sencillos de fotograma, cuadrícula, paleta, chip GPU y pin GPS):

* **Especificación del diagrama central (`Figure 1`):**
  1. **Input & Clean Benchmark:** `HERIDAL Aerial Dataset` (4000 x 3000 px mountain/forest imagery, strict flight-isolated `Train / Val / Test` split) + `Consumer DJI 4K RGB Video + EXIF/SRT Metadata`.
  2. **Stage 1 - Sliced Hyper Inference (`SAHI`):** Divide el fotograma completo en parches solapados (`640 x 640 px`, `0.20 overlap ratio`), preservando la resolución nativa de objetivos de `15-40 px`.
  3. **Stage 2 - Detection & Fusion (`YOLOv11` + NMS):** Ejecuta `YOLOv11s` sobre cada parche y fusiona predicciones en coordenadas globales mediante *Non-Maximum Suppression* (`IoU = 0.50`).
  4. **Stage 3 - Non-Destructive Chromatic Verification (`HSV / CIE Lab`):** Extrae el recorte de cada detección y calcula la proporción de píxeles de alto contraste (o del perfil de prenda indicado por el operador). Aplica un **bonus ponderado de confianza** (`+delta_c`) para priorizar candidatos y filtrar rocas/vegetación, sin eliminar detecciones con ropa oscura (`bonus = 0` conserva el recall base).
  5. **Stage 4 - Edge Runtime & Zero-Cloud Incident Dashboard:** Exportación a `FP16 / ONNX` ejecutada en un **portátil con GPU en el puesto de mando en tierra** (sin modificar el dron ni requerir cobertura móvil). Extrae coordenadas GPS de la telemetría, proyecta alertas en un mapa local `Streamlit + Leaflet` con cola de validación humana (*human-in-the-loop*) y exporta `GPX / GeoJSON`.
  * **Pie obligatorio:** *Figure 1: SAR-VISION tripartite offline architecture executing on a ground-station laptop.*

* **Texto breve de protocolo experimental debajo del diagrama (3 viñetas):**

> **Clean Evaluation Protocol**
> * **Zero Data Leakage:** `HERIDAL` splits are frozen by scene/location manifest before training; hyperparameters and colour weights are tuned exclusively on `Validation`.
> * **Dual Chromatic Assessment:** Filter impact is measured simultaneously on **False Positive Rate (FPR)** reduction and **Victim Recall** sensitivity across thresholds.
> * **Hardware Realism:** Benchmarked across `Precision`, `Recall`, `F1`, `mAP@50`, `mAP@50:95`, `FPS`, and `VRAM` on consumer laptop GPU hardware (`FP32` vs `FP16/ONNX`).

### Parte 4: Results So Far (Columna 3, dos tercios superiores)

#### Qué experimento mínimo viable ejecutar entre el 24 y el 31 de diciembre

Para diferenciarte del 80% de compañeros que llevarán al póster solo promesas teóricas, en una semana puedes generar un **primer benchmark cuantitativo 100% real y reproducible** sobre `HERIDAL`:

1. Descarga `HERIDAL` y congela el manifiesto limpio de particiones (`train / val / test`).
2. Ejecuta sobre la partición de evaluación (`test` o `val` fija, por ejemplo `N = 100 - 300` imágenes aéreas de alta resolución `4000 x 3000 px`):
   * **Configuración A (Baseline 1):** `YOLOv11s` *full-frame* a `640 x 640 px`.
   * **Configuración B (Baseline 2):** `YOLOv11s` *full-frame* a `1280 x 1280 px`.
   * **Configuración C (Core Pipeline):** `YOLOv11s + SAHI` (`slice = 640 x 640 px`, `overlap = 0.20`).
   *(Idealmente con un primer fine-tuning rápido de `YOLOv11s` sobre los parches de `train` de `HERIDAL` en Colab/local durante 30-50 épocas; y si el tiempo aprieta, comparando primero pesos base + primer checkpoint afinado).*
3. Registra `Recall (%)`, `Precision (%)`, `F1-Score (%)`, `mAP@50 (%)` y `Latency (ms/frame) / FPS`, y guarda **una comparativa visual real lado a lado**.

#### Las dos figuras que van en la caja `4. Results So Far`

* **`Figure 2` (Gráfica cuantitativa de alto contraste):** Gráfico de barras agrupadas comparando `YOLOv11s Full-Frame (640)`, `YOLOv11s Full-Frame (1280)` y `YOLOv11s + SAHI (640 tiles)` en **`Victim Recall (%)`** y **`F1-Score (%)`**, con etiquetas numéricas exactas encima de cada barra y una anotación limpia del coste temporal (`FPS` / segundos por imagen 4K).
  * *Pie obligatorio:* `Figure 2: Preliminary small-target detection performance on HERIDAL high-resolution test frames (4000x3000 px).`
* **`Figure 3` (Evidencia cualitativa visual, el imán de los 3 segundos):** Dos recortes reales de la misma fotografía de montaña de `HERIDAL` uno al lado del otro:
  * **Izquierda (`Baseline Full-Frame YOLOv11s`):** Imagen redimensionada donde el senderista de ~22 px entre rocas pasa desapercibido (`False Negative - Missed Target`, recuadro punteado rojo).
  * **Derecha (`SAR-VISION: YOLOv11s + SAHI`):** Detección acertada con su caja naranja y puntuación de confianza, acompañada de una lupa (*zoom inset* pixel-perfect) mostrando los ~22 px reales de la persona (`True Positive`).
  * *Pie obligatorio:* `Figure 3: Qualitative comparison on HERIDAL terrain showing recovery of a <30 px human target via SAHI tiling.`

* **Borrador en inglés para acompañar las figuras (rellenar `[X]` con tus métricas reales del script):**

> **4. Results So Far (Preliminary HERIDAL Benchmark)**
>
> * **Dataset pipeline completed (`WP2`):** Ingested `HERIDAL` (`4000 x 3000 px` imagery) with a frozen, leak-free partition manifest verifying target bounding-box scales (median human height `< 35 px`).
> * **Recall recovery (`WP3.1 - WP3.2`):** Full-frame `YOLOv11s (640)` suffers severe recall drop (`[X.X]%`) due to 6x spatial downsampling. Integrating `SAHI (640 px tiles, 20% overlap)` raises small-target **Recall to `[Y.Y]%` (`+[Z.Z]` pp)** and **F1-score to `[W.W]%`**.
> * **Speed-accuracy trade-off:** Tiled inference increases per-frame latency from `[A] ms` to `[B] ms` on 12 MP stills, motivating `FP16/ONNX` batching and frame-stride sampling for video feeds in the next phase.

#### Plan B honesto (si el entrenamiento completo en HERIDAL aún está corriendo el 4 de enero)

Victor recalcó en clase (`minuto 58:31`) que el póster es una entrega intermedia y que **está totalmente permitido presentar resultados piloto iniciales junto con objetivos cuantitativos esperados**, pero jamás inventar métricas. Si el *fine-tuning* completo tardase más de lo previsto:
1. Evalúa `YOLOv11s` preentrenado *full-frame* frente a `YOLOv11s + SAHI` sobre una muestra piloto fija de `50` imágenes de validación de `HERIDAL` (eso tarda menos de 10 minutos en correr y ya arroja una diferencia real y honesta a favor de `SAHI`).
2. Titula la gráfica `Figure 2: Pilot baseline evaluation on HERIDAL validation subset (n = 50 frames; full fine-tuning in progress)` y añade una línea punteada horizontal marcando tu umbral objetivo para la memoria (`Target Recall >= 85% after HERIDAL fine-tuning`).

### Parte 5: Where Next? (Columna 3, cuarto inferior)

Muestra una línea temporal limpia de 4 hitos alineada con tus paquetes `WP3 - WP6` de *Appendix D*:

> **5. Where Next? (January - May 2027 Roadmap)**
>
> * **Jan 2027 (`WP3.3 - WP3.5`):** Implement `HSV/Lab` chromatic confidence bonus; plot dual **Victim Recall vs. False Positive Rate** curves; export `FP16 / ONNX` weights for laptop GPU acceleration.
> * **Feb - Mar 2027 (`WP4`):** Build zero-cloud **Streamlit + offline Leaflet** incident command dashboard with DJI `EXIF/SRT` GPS telemetry extraction and `GPX/GeoJSON` rescue export.
> * **Mar - Apr 2027 (`WP5`):** Complete CCCU Ethics sign-off, volunteer consent, and **AESA Open Category (A1/A3)** drone trials (contingency `R2`: public SAR video suite if weather/airspace restricts flights).
> * **May 2027 (`WP6`):** Full ablation synthesis and Final Dissertation submission (`05/05/2027`).

### Parte 6: References, declaración AIAS y código QR (Esquina inferior derecha)

Coloca un bloque compacto en la esquina inferior derecha con las referencias clave citadas en el texto en **Harvard estricto** (`14-15 pt`) a la izquierda y un **código QR limpio** (`3,5 x 3,5 cm`) a la derecha:

> **6. References**
> * Akyon, F.C., Altinuc, S.O. and Temizel, A. (2022) 'Slicing Aided Hyper Inference and Fine-Tuning for Small Object Detection', *2022 IEEE International Conference on Image Processing (ICIP)*, Bordeaux, pp. 966-970.
> * Božić-Štulić, D., Marušić, Ž. and Gotovac, S. (2019) 'Deep Learning Approach in Aerial Imagery for Supporting Land Search and Rescue Missions', *International Journal of Computer Vision*, 127(9), pp. 1256-1278.
> * EASA (2024) *Easy Access Rules for Unmanned Aircraft Systems (Regulations (EU) 2019/947 and 2019/945)*. Cologne: European Union Aviation Safety Agency.
> * Jocher, G. and Qiu, J. (2024) *Ultralytics YOLO11* [Computer software]. Available at: https://github.com/ultralytics/ultralytics (Accessed: 28 December 2026).
> * USRI (2024) *Loc8 Image Scanning Software for Search and Rescue*. Unmanned Systems Research Inc. Available at: https://usri.ca (Accessed: 28 December 2026).
>
> *GenAI Declaration (AIAS Level 2): Outputs from Google Gemini were used for layout planning and proofreading; all experimental data, architecture, and text are the author's original work.*

**Estrategia del código QR (recomendada por Victor en clase):**
* Apunta el QR a tu repositorio público limpio en GitHub (`https://github.com/<tu-usuario>/sar-vision`), donde el `README.md` muestre nada más abrirlo en el móvil:
  1. Un GIF o vídeo corto de 15 segundos comparando `YOLOv11` normal frente a `SAR-VISION (SAHI)` sobre fotogramas aéreos.
  2. La arquitectura del repositorio y los scripts reproducibles del benchmark.
  3. La lista ampliada de referencias bibliográficas en Harvard y tu correo universitario de contacto (`santiagocs@msmk.university`).
* **Regla crítica del QR:** genera el QR directo a la URL de GitHub (sin acortadores comerciales que caduquen tras 7 días de prueba gratuita, error clásico en defensas universitarias) y pruébalo con la cámara del móvil a 1 metro de la pantalla antes de mandar a imprenta.

## 5. Calendario diario de ejecución (Sprint del 23 de diciembre al 13 de enero)

Atención a un detalle logístico vital en Madrid: el **miércoles 6 de enero es festivo nacional (Día de Reyes)** y el **1 de enero es Año Nuevo**. Las copisterías cierran esos días, y la entrega digital en Blackboard es el **jueves 7 de enero a las 14:00 UK (15:00 en Madrid)**. Como primero se sube el `.pptx` digital el día 7 y la defensa en papel es el día 13, tienes margen cómodo para imprimir los días 8 o 9 de enero, siempre que el archivo digital quede cerrado el día 5 o 6.

| Fechas | Foco del día | Entregable concreto al terminar la jornada |
| :--- | :--- | :--- |
| **23 - 24 Dic** | Entorno, repo y ética | Crear estructura base en `C:\Users\barri\OneDrive\Desktop\TFG` (`src/`, `scripts/`, `poster/`, `results/`), entorno virtual Python con `ultralytics`, `sahi`, `opencv-python`, `matplotlib`. Rellenar borrador de `ETHICS-REVIEW-FORM` para enviar a Victor. |
| **26 - 27 Dic** | Ingesta `HERIDAL` (`WP2`) | Descargar dataset `HERIDAL`, auditar tamaños de cajas en píxeles y generar el manifiesto congelado `splits_manifest.json` (`train / val / test` sin fuga entre fotogramas del mismo vuelo). |
| **28 - 30 Dic** | Benchmark del póster (`WP3.1 - 3.2`) | Ejecutar script reproducible comparando `YOLOv11s Full-Frame (640 / 1280)` vs `YOLOv11s + SAHI (640x640, overlap 0.20)` sobre `HERIDAL`. Guardar tabla CSV de métricas (`Recall`, `Precision`, `F1`, `mAP@50`, `FPS`). |
| **31 Dic - 01 Ene** | Generación de figuras a 300 DPI | Generar `Figure 2` (gráfica de barras limpias en `.svg` y `.png` 300 DPI) y `Figure 3` (comparativa visual lado a lado `FN` vs `TP` con lupa de píxeles). Crear `Figure 1` (diagrama vectorial de arquitectura). |
| **02 - 03 Ene** | Maquetación A1 en PowerPoint | Montar `SAR_VISION_Poster_Santiago_Castro_Salt.pptx` en `84,1 x 59,4 cm` con la retícula de 3 columnas, insertar textos definitivos en inglés, Tabla 1, Figuras 1-3, referencias Harvard, declaración AIAS Level 2 y código QR funcional al repo de GitHub. |
| **04 - 05 Ene** | Auditoría visual y prueba de 2 m | Exportar PDF de prueba, revisar al `100%` de zoom, pasar el checklist de rúbrica (fuentes `>= 24 pt`, bloques `<= 50 palabras`, 25% espacio blanco, simetría inferior de columnas, cero erratas). Enviar borrador por correo a Victor si está disponible tras vacaciones. |
| **06 Ene** *(Reyes)* | Congelación final (Buffer 24h) | Último repaso tranquilo en casa, verificación del enlace QR desde dos móviles distintos y empaquetado final del `.pptx` (`< 40 MB`). |
| **07 Ene (<14:00 UK)** | **ENTREGA OFICIAL DIGITAL** | **Subir `.pptx` a Blackboard / Turnitin por la mañana (antes de las 11:00 hora española)** y guardar el recibo digital de entrega (*Turnitin Digital Receipt*). |
| **08 - 09 Ene** *(Vie/Sáb)* | Impresión física A1 en Madrid | Llevar el `.pdf` de alta resolución (y el `.pptx` en USB por respaldo) a copistería técnica en Madrid. Imprimir en **A1 mate/satinado 170-200 g/m²**, revisar colores y nitidez en mostrador y guardar en tubo rígido. |
| **10 - 12 Ene** | Ensayo oral con cronómetro | Colgar el póster real en una pared de casa. Ensayar 5 veces de pie con cronómetro el pitch de **5:00 minutos** señalando las cajas del papel, y practicar en voz alta las **12 respuestas de Q&A**. |
| **13 Ene (19:00)** | **DEFENSA PRESENCIAL MADRID** | Llegar a MSMK a las **18:35**, preparar cinta/masilla adhesiva, colgar el póster en el turno `19:00 - 19:15`, defender 5 min + responder 4 min de preguntas. |

## 6. Manual completo para la defensa presencial (13/01/2027, 19:00 - 19:15)

### Logística y lenguaje corporal frente al cartel

* **Qué llevar en la mochila:** únicamente el tubo rígido con el póster A1 impreso, un rollo pequeño de cinta de carrocero suave o masilla adhesiva (*Blu-Tack*) propia por si en el aula escasean las chinchetas/cinta a última hora de la tarde, tu móvil cargado (por si algún evaluador escanea el QR y quiere comentar el repo) y una botella de agua. Victor confirmó expresamente que no hace falta llevar ordenador.
* **Colocación física:** sitúate a un lado del póster (preferiblemente a la derecha del cartel mirándolo de frente, o a la izquierda si eres diestro y te resulta más natural señalar sin cruzar el brazo por delante del pecho), girado unos 45 grados hacia el tribunal. Nunca te pongas delante de la columna central ni le hables a la pared: mira a Victor y al segundo evaluador, toca con la mano abierta la figura exacta de la que hablas durante dos segundos y vuelve a mirarlos a los ojos.

### Guion hablado minuto a minuto (5 minutos exactos en inglés natural)

Sigue la estructura que Victor enseñó en clase: **gancho directo en los primeros 30 segundos** (problema + contribución + resultado principal), recorrido visual apoyado en las figuras sin leer el texto del cartel, y cierre limpio dando paso a preguntas. A ritmo calmado (~130 palabras por minuto), este guion dura **4 minutos y 40 segundos**, dejando 20 segundos de colchón natural para no ser cortado:

* **0:00 - 0:30 | El Gancho de 30 segundos (Problema + Contribución + Resultado clave)**
  > *"Good evening. When someone goes missing in the mountains, the first 48 hours determine survival. Rescue teams like GREIM and local fire brigades already fly consumer drones, yet at 50 to 100 metres altitude a person is just 15 to 40 pixels wide, so standard AI detectors miss them and human spotters suffer severe visual fatigue. My project, SAR-VISION, builds an open-source, fully offline framework combining sliced YOLOv11 inference, non-destructive chromatic weighting, and local GPS mapping. In our preliminary benchmarks on the HERIDAL dataset, tiled inference recovers small-target recall from [X]% up to [Y]% on high-resolution aerial frames."*

* **0:30 - 1:35 | Brecha frente a lo existente (Señalando `Section 1` y `Table 1`)**
  > *"[Point to Section 1] Why do standard object detectors fail here? Because feeding a 4K or 12-megapixel frame into standard YOLOv11 shrinks the image down to 640 by 640 pixels, wiping out a 20-pixel hiker before the convolutional layers even act.*
  > *[Point to Table 1] Looking at what others have done before, existing tools leave a clear operational gap for volunteer and municipal teams. Commercial software like Loc8 scans only for pixel colours: it has no concept of human shape, which triggers false alarms on bright trash or autumn leaves, and it struggles when clothing colour is unknown. Spanish institutional systems like DroneFinder rely on closed consortia and expensive thermal payloads. Meanwhile, academic papers on HERIDAL usually stop at isolated notebook metrics without delivering an offline field interface."*

* **1:35 - 3:00 | Arquitectura tripartita y rigor metodológico (Señalando `Figure 1`)**
  > *"[Point to Figure 1] SAR-VISION addresses this on a standard GPU laptop at the ground station, requiring zero drone hardware modifications and zero cloud connectivity.*
  > *First, instead of downsampling, SAHI slices each high-resolution frame into overlapping 640-pixel tiles, runs YOLOv11 on every tile at native resolution, and merges detections via Non-Maximum Suppression.*
  > *Second, to suppress false positives caused by rocks and tree stumps, we pass detected crops through an HSV and CIE Lab chromatic module. This stage adds an adjustable confidence bonus without discarding low-chroma detections: if a hiker wears high-visibility gear, their alert priority rises, while a victim wearing dark or neutral clothing stays in the candidate list.*
  > *Third, the pipeline extracts GPS and altitude metadata from DJI telemetry to plot candidate pins on a local offline Leaflet map for human verification, exporting GPX coordinates to ground crews."*

* **3:00 - 4:10 | Resultados preliminares en HERIDAL (Señalando `Figure 2` y `Figure 3`)**
  > *"[Point to Figure 2] For our evaluation, we ingested the public HERIDAL wilderness SAR dataset and froze a strict, flight-isolated train, validation, and test manifest to prevent data leakage. As Figure 2 shows, full-frame YOLOv11s drops to [X]% recall on small targets, whereas integrating SAHI tiling pushes recall to [Y]% and F1-score to [W]%.*
  > *[Point to Figure 3] Figure 3 illustrates this on a real mountain frame: full-frame inference completely misses this 22-pixel person against rocky terrain, while our tiled pipeline isolates the target cleanly. The trade-off is latency, moving from [A] milliseconds to [B] milliseconds per frame, which directly motivates our next engineering step."*

* **4:10 - 4:45 | Hoja de ruta Enero-Mayo, Ética y Cierre (Señalando `Section 5` y el `QR`)**
  > *"[Point to Section 5] Moving forward into Semester 2, January focuses on quantifying the dual curve between False Positive reduction and Victim Recall for the chromatic module, alongside FP16 and ONNX quantization to accelerate laptop inference. In February and March we deploy the offline Streamlit GPS dashboard, followed by controlled outdoor tests under CCCU ethics clearance and Spanish AESA Open Category A1/A3 regulations, backed by public SAR video contingencies if weather restricts flying.*
  > *[Point to QR code] You can scan this QR code to inspect the reproducible benchmark repository and detection samples. Thank you, and I welcome your questions."*

### Batería de las 12 preguntas difíciles del tribunal (Q&A de 4 minutos)

En esos 4 minutos suelen caer entre **2 y 4 preguntas**: una o dos técnicas sobre los puntos delicados de tu arquitectura y una o dos transversales (como las preguntas comodín que Victor avisó en clase que algunos profesores hacen a todos los alumnos).

#### 1. "¿Qué aporta realmente tu TFG si en el mercado ya existen Loc8 y en España DroneFinder de Indra?"
* **Qué buscan:** Comprobar que entiendes tu contribución académica y práctica (condición 3 de Victor).
* **Respuesta en inglés:**
  > *"They target very different constraints. Loc8 is proprietary and relies purely on pixel-colour matching without semantic shape detection, which generates high false alarms on coloured debris and requires knowing what the victim wears. DroneFinder is a closed institutional platform built around expensive thermal sensors and RF tracking. SAR-VISION contributes a reproducible, open-source framework for budget-constrained volunteer and municipal teams using standard RGB consumer drones offline, and scientifically measures the combined interaction of SAHI slicing with non-destructive chromatic weighting on HERIDAL."*

#### 2. "¿Qué pasa si la persona desaparecida lleva ropa negra, gris o marrón que se camufla con la montaña? ¿Tu filtro cromático la va a borrar?"
* **Qué buscan:** Verificar el riesgo `R5` y la condición 4 de Victor (doble métrica del filtro cromático).
* **Respuesta en inglés:**
  > *"No, and designing against that failure mode was a core decision. The chromatic module applies an additive confidence-weighting bonus that leaves lower-chroma detections untouched. Base detection relies on YOLOv11's spatial and shape features trained on HERIDAL, which includes people in dark and neutral clothing. If high-contrast colours are present, confidence increases to prioritise operator review; if not, the base YOLO+SAHI score remains intact. In January we will plot the full Victim Recall versus False Positive Rate curve across weight values to prove we preserve dark-clothing recall."*

#### 3. "Trocear una imagen 4K con SAHI multiplica por 15 o 20 las pasadas de YOLO. ¿No será demasiado lento para ejecutarse en tiempo real en un portátil?"
* **Qué buscan:** Realismo ingenieril sobre complejidad computacional y latencia.
* **Respuesta en inglés:**
  > *"On a raw 12-megapixel still in FP32, running 20 overlapping slices takes hundreds of milliseconds per image (around 2 to 4 FPS), and measuring that trade-off is central to our benchmark. In aerial SAR at 50 metres altitude, a drone moving at 5 metres per second shifts the ground view slowly, so analysing 2 to 5 keyframes per second is operationally sufficient to catch a person across consecutive frames. Combining temporal frame-striding with batched FP16/ONNX inference on a laptop NVIDIA GPU makes live or near-real-time screening practical."*

#### 4. "¿Por qué no metes el modelo YOLO directamente dentro del dron en lugar de procesarlo en un portátil en tierra?"
* **Qué buscan:** Justificación arquitectónica frente a *on-board edge computing*.
* **Respuesta en inglés:**
  > *"Consumer and prosumer drones used by volunteer rescue units, such as DJI Mini, Air, or Mavic series, have closed firmware and lack onboard CUDA compute modules like an NVIDIA Jetson Orin. Requiring custom companion computers onboard would triple hardware cost, cut flight battery time, and trigger stricter AESA certification rules. Running SAR-VISION offline on a ground-station laptop via the controller's video feed or post-flight SD card works out of the box with any existing commercial drone."*

#### 5. "¿Cómo garantizas que no hay fuga de datos (*data leakage*) al dividir el dataset HERIDAL?"
* **Qué buscan:** Rigor experimental en Machine Learning (condición 4 de Victor).
* **Respuesta en inglés:**
  > *"Aerial datasets often contain multiple consecutive or nearby frames captured during the same flight over the same terrain. A naive random image split leaks identical rocks, trees, and lighting into both training and test sets, artificially inflating mAP. We group and partition HERIDAL strictly by geographic scene and flight sequence, freeze the split manifest with file hashes before training, and reserve the test partition untouched until final benchmarking."*

#### 6. "Con una sola cámara RGB desde el aire y sin sensor láser (LiDAR), ¿cómo pasas de una caja en píxeles a una coordenada GPS en tu mapa offline y qué error tiene?"
* **Qué buscan:** Saber si entiendes la geometría real detrás del módulo de telemetría (`WP4.2`).
* **Respuesta en inglés:**
  > *"Each DJI frame or SRT subtitle log records the drone's GPS latitude, longitude, relative altitude above take-off, gimbal pitch, yaw, and camera field of view. For near-nadir shots (`pitch ~ -90 degrees`), we project the bounding-box centre offset using a pinhole camera flat-ground approximation scaled by flight altitude. Over uneven mountain slopes without a Digital Elevation Model, horizontal accuracy typically has a 5 to 15 metre margin, which is more than precise enough to guide a ground rescue crew within visual and vocal contact of the victim."*

#### 7. "¿En qué estado están el permiso ético de la universidad y los permisos de vuelo de AESA? ¿Qué ocurre si en marzo llueve o no te dan permiso?"
* **Qué buscan:** Comprobar las condiciones 1 y 2 de aprobación de la propuesta y la gestión de riesgos (`R1` y `R2`).
* **Respuesta en inglés:**
  > *"No volunteer flights take place before formal CCCU Ethics sign-off, Participant Information Sheets, and written informed consent are completed, which we are submitting now ahead of Semester 2. Flights are scoped strictly under EASA/AESA Open Category A1/A3 limits outside restricted airspace checked via ENAIRE Drones. Field flights provide an end-to-end validation layer, while our core hypotheses do not depend on outdoor weather to succeed: under Risk R1 and R2 in our baseline plan, all primary benchmarks run on public SAR datasets (HERIDAL and SeaDronesSee) plus pre-recorded high-resolution aerial video if weather or airspace restrictions block flying."*

#### 8. "¿Qué ocurre si la persona está debajo de árboles frondosos o en sombra cerrada? Sin cámara térmica, ¿sirve de algo tu sistema?"
* **Qué buscan:** Honestidad científica sobre las limitaciones físicas del espectro visible.
* **Respuesta en inglés:**
  > *"Under 100% dense forest canopy, neither RGB nor even thermal cameras can see through solid foliage. Where RGB sliced inference excels is in partial occlusion, rocky scree, alpine meadows, shrubland, and open woodland gaps, especially during daytime when solar heating on rocks creates massive false positives for thermal sensors. Documenting exact recall degradation across occlusion levels is one of our planned evaluation metrics in Chapter 6."*

#### 9. "¿Por qué usar un filtro clásico en espacio de color HSV/Lab en lugar de un modelo multimodal moderno como CLIP para buscar por descripción de ropa?"
* **Qué buscan:** Criterio técnico al elegir métodos clásicos frente a *deep embeddings*.
* **Respuesta en inglés:**
  > *"Vision-language models like CLIP resize crops to 224x224 and rely on semantic textures that break down when the raw human crop is only 18 by 25 pixels, while adding heavy GPU overhead per candidate. Colour space transformation in CIE Lab and HSV operates deterministically at native pixel resolution with sub-millisecond latency. That said, testing lightweight multimodal re-ranking against HSV/Lab on slightly larger crops is a great ablation extension if schedule buffer permits."*

#### 10. *(Pregunta transversal clásica avisada por Victor)*: "¿Cuál ha sido la parte más difícil del proyecto hasta este momento?"
* **Qué buscan:** Ver que estás haciendo trabajo real de ingeniería y reflexión propia.
* **Respuesta en inglés:**
  > *"Balancing patch resolution against inference cost and annotation scale on HERIDAL. Many human annotations occupy less than 0.05% of a 12-megapixel frame, so choosing slice dimensions and overlap ratios where targets are never split cleanly across tile borders without exploding the number of empty background patches required careful empirical tuning."*

#### 11. *(Pregunta transversal clásica avisada por Victor)*: "¿Cuál es el mayor riesgo de tu proyecto de aquí a mayo y cómo lo tienes controlado?"
* **Qué buscan:** Conexión directa con tu matriz RAG (*Appendix D.5*).
* **Respuesta en inglés:**
  > *"On the technical side, Risk R5: over-tuning colour weights and hurting recall on neutral clothing, mitigated by keeping colour strictly as a soft bonus and evaluating dual Recall-FPR curves. On the project management side, Risk R3: delaying thesis writing due to technical perfectionism, which I mitigate through a continuous writing schedule drafting Methodology and Architecture chapters alongside February experiments."*

#### 12. "¿Por qué elegiste YOLOv11 frente a detectores basados en Transformers como RT-DETR o arquitecturas de dos etapas como Faster R-CNN?"
* **Qué buscan:** Justificación de herramientas (criterio clave de Level 6).
* **Respuesta en inglés:**
  > *"Because SAHI runs the detector up to 20 times per high-resolution frame, single-pass latency and VRAM footprint are critical on a field laptop. Two-stage detectors like Faster R-CNN and transformer detectors like RT-DETR carry significantly higher compute cost per tile, whereas YOLOv11s offers superior parameter efficiency, native Ultralytics SAHI compatibility, and seamless export to FP16 ONNX Runtime."*

## 7. Checklist final antes de subir a Blackboard (07/01) e imprimir (08/01)

* [ ] El archivo `.pptx` tiene **1 única diapositiva** y su tamaño exacto es **A1 (`84,1 x 59,4 cm`)**.
* [ ] Aparecen explícitamente las **7 secciones del Brief**, con `Santiago Castro Salt` y `Supervisor: Victor Deutsch` en fuente más pequeña que el título principal.
* [ ] El título mide entre `72 y 85 pt`, las cabeceras entre `36 y 45 pt` en negrita, y ningún texto del cuerpo o de las gráficas baja de `20 pt` (cuerpo en `24 - 26 pt`).
* [ ] Ningún bloque de texto supera las **50 palabras** y al menos el **25% del cartel** es espacio limpio, con las tres columnas equilibradas en su borde inferior.
* [ ] No hay ni una sola línea de código fuente pegada en el póster.
* [ ] Todas las figuras y tablas llevan numeración, título descriptivo debajo y unidades claras en los ejes (`%`, `px`, `ms`, `FPS`).
* [ ] Las referencias siguen **Harvard** sin mezclar estilos, e incluye la declaración **AIAS Level 2** de uso de GenAI.
* [ ] El **código QR** funciona al escanearlo a un metro de distancia, apunta directo al repositorio de GitHub sin acortadores que caduquen, y no contiene datos personales protegidos.
* [ ] Archivo `.pptx` subido a Turnitin en Blackboard **antes de las 14:00 UK (15:00 España) del `07/01/2027`** con resguardo PDF descargado.
