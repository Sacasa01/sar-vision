# TFG MASTER GUIDE — `SAR-VISION`

> **Propósito de este documento:** Ser la **única fuente de verdad** en la raíz del proyecto (`C:\Users\barri\OneDrive\Desktop\TFG`) para ejecutar, evaluar, documentar y defender el TFG de principio a fin sin perder el foco ni incumplir ningún requisito académico, técnico, ético o de formato de **Canterbury Christ Church University (CCCU) / MSMK**.
>
> **Planes maestros extendidos (carpeta `plans/`):**
> - **I+D de Frontera y Máximo Rendimiento (25 mejoras + forense real):** [frontier-max-performance-rd-plan.md](file:///c:/Users/barri/OneDrive/Desktop/TFG/plans/frontier-max-performance-rd-plan.md)
> - **Sprint inmediato al Póster + Pruebas Reales e Incrementales (`I1–I5`):** [poster-sprint-and-incremental-test-plan.md](file:///c:/Users/barri/OneDrive/Desktop/TFG/plans/poster-sprint-and-incremental-test-plan.md)
> - **Ingeniería, arquitectura, tests y benchmarks:** [general-project-plan.md](file:///c:/Users/barri/OneDrive/Desktop/TFG/plans/general-project-plan.md)
> - **Póster A1 y defensa oral (15% · Ene 2027):** [poster-delivery-plan.md](file:///c:/Users/barri/OneDrive/Desktop/TFG/plans/poster-delivery-plan.md)
> - **Memoria final `U10838` y apéndices `A–E` (85% · May 2027):** [thesis-memory-plan.md](file:///c:/Users/barri/OneDrive/Desktop/TFG/plans/thesis-memory-plan.md)

---

## 1. Ficha Oficial, Fechas Críticas y Normativa de Entrega

| Campo | Valor Oficial |
| :--- | :--- |
| **Título oficial** | *SAR-VISION: An Open-Source Computer Vision Framework for Small-Target Person Detection in Aerial Search and Rescue Operations* |
| **Grado / Universidad** | BSc (Hons) Computer Science — Canterbury Christ Church University (CCCU) |
| **Módulo / Código** | `U19964` (*Final Dissertation* / IS40 · Plantilla oficial `U10838`) |
| **Nivel y Carga** | **Level 6 · 40 UK Credits · 400 horas totales** (33h contacto/supervisión + 28h guiadas + 339h estudio independiente) |
| **Autor** | Santiago Castro Salt (`santiagocs@msmk.university` / `SC1872@canterbury.ac.uk`) |
| **Supervisor** | **Victor Deutsch** (`victor.deutsch@msmk.university`) |
| **Module Leader (CCCU)** | Dr. Scott Turner (`scott.turner@canterbury.ac.uk`) |
| **Estado de Propuesta** | 🟡 **APPROVED WITH CONDITIONS** (`16/10/2026`, propuesta enviada `14/10/2026`). Condiciones integradas en *Appendix D*. **Falta entregar el `ETHICS-REVIEW-FORM`.** |
| **Nivel GenAI (AIAS)** | **Nivel 2** para Assessment 1 y Assessment 2 *(declaración obligatoria al inicio + referenciación con Cite Them Right 13th Edn)*. |
| **Estilo de Referencias** | **Harvard** estricto en todo (póster y memoria). |

### Calendario de Entregas Oficiales (Manda SIEMPRE Blackboard)

| Entregable | Peso | Fecha Oficial | Formato y Canal |
| :--- | :---: | :--- | :--- |
| **1. Ethics Review Form** | Obligatorio (Gate) | **Lo antes posible (Dic 2026 / Ene 2027)** *(antes de contactar voluntarios o volar)* | Enviar `ETHICS-REVIEW-FORM` (+ PIS y Consent Form si hay voluntarios) a Victor Deutsch. |
| **2. Assessment 1: Póster A1** | **15%** *(equiv. 1.500 palabras)* | **07/01/2027 — 14:00 UK (2pm)** | Digital en **Blackboard / Turnitin**: 1 página tamaño **A1** en **PowerPoint (`.pptx`)** (también exportable a PDF para imprenta). |
| **3. Defensa Presencial Póster** | Parte del 15% *(33.3% de la nota del póster)* | **13/01/2027 · 19:00–19:15** (Madrid) | **Impreso en papel formato A1** (se cuelga en pared; no hace falta llevar portátil). **5 min exposición + 4 min Q&A**. |
| **4. Assessment 2: Memoria Final + Artefacto** | **85%** *(equiv. 8.500 palabras)* | **05/05/2027 — 14:00 UK (2pm)** *(el Gantt interno marca 14/05/2027; respetar siempre la fecha de Blackboard)* | Memoria en plantilla `U10838` vía Blackboard/Turnitin + repositorio open-source completo en GitHub. |

> [!CAUTION]
> **Penalización por entrega tardía (CCCU):** Toda entrega vía Turnitin cierra a las **14:00 (2pm) hora UK**. Entregar hasta 2 días laborables tarde conlleva una **penalización fija del -10%**; pasados 2 días laborables la nota es **0 (non-submission)**.

### Declaración Obligatoria de Uso de GenAI (AIAS Level 2)
Tanto Assessment 1 como Assessment 2 están clasificados como **AIAS Level 2**. No declararlo constituye *academic misconduct*. Incluir al inicio del trabajo la declaración correspondiente:
> *"I acknowledge the use of outputs from [insert the name of generative AI tool(s) used] in the learning, preparation, planning or proofreading of this work. [AIAS Level 2]"*

Y referenciar cualquier uso siguiendo **Cite Them Right (13th Edn o posterior)**.

---

## 2. Condiciones de Aprobación de Victor Deutsch (Checklist de Cumplimiento)

El `16/10/2026`, la propuesta fue **Approved with Conditions**. Estas 5 condiciones son innegociables y deben quedar evidenciadas tanto en el código como en la memoria:

| # | Condición del Supervisor / Comité | Estado Actual | Evidencia Obligatoria para Cerrarla |
| :-: | :--- | :---: | :--- |
| **1** | **Ética y consentimiento informado** para vuelos y voluntarios | ⚠️ **PENDIENTE DE ENVÍO** | Rellenar y enviar `ETHICS-REVIEW-FORM-Taught-Programmes-0924.docx`, preparar `Participant-Information` (PIS) y `Consent-form` antes de grabar a ningún voluntario. |
| **2** | **Cumplimiento normativo aéreo AESA / EASA** (Open Category A1/A3) | ✅ Planificado (`WP5.2`) | Documentar registro de operador AESA, evaluación de riesgos de vuelo y zona libre de NOTAMs. **Contingencia (`R2`):** usar solo datasets públicos (`HERIDAL` / `SeaDronesSee`) si el clima o permisos bloquean el vuelo. |
| **3** | **Diferenciación y novedad frente a literatura previa de `HERIDAL`** | ✅ Definido | Posicionamiento tripartito explícito: **`SAHI` (tiled inference) + Filtro Cromático (`HSV/Lab`) + Interfaz de Mando 100% Offline (zero-cloud)**. Comparar directamente contra benchmarks publicados en `HERIDAL` y contra herramientas comerciales (*Loc8*). |
| **4** | **Protocolo de evaluación limpio sin fuga de datos + doble métrica** | ✅ Definido | Split estricto `train / val / test` sin *data leakage*. Evaluar el filtro cromático en **ambas direcciones**: reducción de *False Positive Rate (FPR)* **y** posible impacto en *Victim Recall Sensitivity* (curva Recall vs. FPR). |
| **5** | **Sección de gestión de riesgos (RAG) y plan de proyecto** | ✅ Integrado en `Appendix D` | Mantener viva la matriz `R1–R6` ($Probabilidad \times Impacto$), el Gantt (`WP1–WP6`, 400h) y registrar avances reales vs. planificados en *Appendix D* y cambios en *Appendix C*. |

---

## 3. Problema, Preguntas de Investigación, Hipótesis y Objetivos SMART

### Problema Real
Equipos de búsqueda y rescate en montaña (GREIM, bomberos, voluntarios) emplean drones comerciales, pero a altitudes operativas de **40–100 m** una persona ocupa apenas **15–40 píxeles**:
1. Los detectores estándar (YOLO full-frame) redimensionan la imagen (ej. 4K → 640×640) y destruyen la señal del objetivo pequeño.
2. Los operadores humanos sufren fatiga visual severa al escrutar pantallas pequeñas durante horas.
3. Las soluciones forenses comerciales (como *Loc8*) tienen licencias prohibitivas para unidades voluntarias o municipales.

### Preguntas de Investigación (Research Questions)
- **RQ1:** ¿Cómo se pueden detectar de forma fiable objetivos humanos pequeños (15–40 px) en vídeo aéreo de alta resolución de drones?
- **RQ2:** ¿Cómo se compara la inferencia por parches (**SAHI**) frente a la detección estándar *full-frame* (**YOLOv11**) en *recall*, *precision*, *F1-score*, *mAP*, velocidad (FPS) y consumo de hardware?
- **RQ3:** ¿Puede un filtro cromático guiado por el operador (**HSV/Lab**) reducir significativamente los falsos positivos causados por rocas y vegetación **sin degradar críticamente el *recall* de víctimas**?
- **RQ4:** ¿Cuáles son las limitaciones prácticas de ejecutar este pipeline completamente **offline** en un portátil con GPU en campo, integrando telemetría GPS para equipos de rescate?

### Hipótesis Central
> Combinar **SAHI + YOLOv11** con una etapa de **verificación cromática ajustable** (como *confidence-weighting bonus*, no como filtro binario duro) permite ofrecer un sistema *open-source* y *offline* capaz de igualar o superar en *recall* de objetos pequeños a YOLO estándar, reduciendo falsos positivos y tiempo de revisión manual en un portátil estándar con GPU.

### Matriz de Objetivos y Medidas de Éxito (Compromiso Oficial del RP)

| # | Objetivo | Medida de Éxito / Entregable Verificable |
| :-: | :--- | :--- |
| **O1** | Estudio de limitaciones visuales y computacionales en SAR aéreo (SOTA) | Revisión crítica documentada de pérdida de resolución, ángulo nadir, oclusión y fatiga del operador. |
| **O2** | Análisis de mecanismos de detección (YOLO estándar vs. SAHI) | Explicación técnica y comparativa de *downsampling* tradicional frente a *tiled slicing*. |
| **O3** | Benchmark comparativo `YOLOv11` full-frame vs. `YOLOv11 + SAHI` | Evaluación cuantitativa en `HERIDAL` (y 4K/1080p): `Precision`, `Recall`, `F1-score`, `mAP@50`, `mAP@50:95`, `FPS`, latencia, VRAM/RAM, sensibilidad a altitud y oclusión. |
| **O4** | Desarrollo y evaluación del Filtro Cromático (`HSV/Lab`) | Medición dual sobre terreno rocoso/boscoso: reducción de *False Positive Rate (FPR)* vs. impacto en *Victim Recall* (curvas Recall vs. FPR). |
| **O5** | Interfaz de Mando de Incidentes **100% Offline** | Dashboard local (`Streamlit` + mapa offline `Folium/Leaflet`) que extrae telemetría GPS/EXIF del dron, geolocaliza detecciones, muestra alertas de confirmación visual y exporta `GPX/GeoJSON`. |
| **O6** | Pruebas de campo con metraje de dron simulado *(o contingencia pública)* | Evaluación *end-to-end* sobre vídeo propio de voluntarios en campo abierto (o suite offline de vídeo SAR de alta resolución si `R1`/`R2` bloquean el vuelo). |
| **O7** | Análisis ético, legal y de viabilidad operativa | Análisis riguroso de **GDPR**, normativa aérea **EASA/AESA**, privacidad, sesgos de vestimenta y uso responsable por equipos de rescate. |

---

## 4. Arquitectura Técnica, Stack y Protocolo Experimental

```mermaid
flowchart LR
    A["Dataset HERIDAL\n(Train / Val / Test)\n+ Vídeo Dron Opcional"] --> B["Baseline:\nYOLOv11 Full-Frame"]
    A --> C["Pipeline SAR-VISION:\nSAHI Tiled Slicing\n(patch, stride, overlap)\n+ YOLOv11 + NMS"]
    C --> D["Filtro Cromático HSV/Lab\n(Confidence Bonus Ajustable,\nNO Gate Binario Duro)"]
    D --> E["Optimización Edge\nFP16 / ONNX / TensorRT"]
    E --> F["Dashboard 100% Offline\nStreamlit + Leaflet/Folium\nEXIF/GPS + Export GPX/GeoJSON"]
    B --> G["Benchmark Cuantitativo\nPrecision · Recall · F1 · mAP\nFPS · VRAM · Curva Recall vs FPR"]
    E --> G
```

### Stack Tecnológico Oficial
- **Lenguaje y Core ML:** Python 3.10+, PyTorch (CUDA), Ultralytics `YOLOv11` (y comparativa opcional con `YOLOv8`), `SAHI`.
- **Visión y Color:** OpenCV (`cv2`, espacios `HSV` y `CIE Lab`), NumPy, SciPy.
- **Optimización Edge:** Cuantización `FP16`, exportación `ONNX` / `TensorRT`, *weight pruning* (si aplica).
- **Dashboard Offline (Zero-Cloud):** `Streamlit` + `Folium / Leaflet` con teselas de mapa cacheadas localmente, parser EXIF/telemetría (GPS, altitud, *gimbal pitch*, FOV), exportación `GPX` y `GeoJSON`.
- **Evaluación y Gráficas:** `matplotlib` / `seaborn` / `pandas` (gráficas limpias en alta resolución listas para póster y tesis).
- **Hardware:** Portátil local con GPU NVIDIA (CUDA) para inferencia/pruebas; Google Colab Pro / Kaggle GPU como *fallback* para entrenamiento pesado (`R4`); dron DJI de consumo (opcional para `WP5`).

### Reglas Metodológicas No Negociables
1. **Cero fuga de datos (*Zero Data Leakage*):** Definir y congelar el split `train / val / test` de `HERIDAL` desde el primer día (guardar manifiesto de splits en JSON/CSV). Nunca ajustar hiperparámetros ni umbrales mirando el conjunto `test`.
2. **Filtro Cromático como *Confidence Weighting* (`R5`):** Nunca descartar una detección de forma binaria dura solo por color (una víctima puede llevar ropa oscura o neutra). Implementarlo como un **ponderador de confianza ajustable** por el operador y evaluar sistemáticamente el compromiso **Recall vs. FPR** (con y sin filtro, y por umbrales).
3. **Ablation Study completo:** Comparar como mínimo 4 configuraciones sobre el mismo `test` set:
   - `(1)` Baseline: `YOLOv11` *full-frame*
   - `(2)` `YOLOv11 + SAHI` (sin filtro cromático)
   - `(3)` `YOLOv11 + SAHI + Filtro Cromático (HSV/Lab)`
   - `(4)` Pipeline optimizado Edge (`FP16 / ONNX / TensorRT`) midiendo *trade-off* precisión vs. FPS/VRAM.
4. **Reproducibilidad:** Fijar semillas aleatorias (`seed`), versionar configuraciones en YAML/JSON y registrar versiones de librerías y hardware exacto en cada experimento.

---

## 5. Assessment 1: Póster Académico A1 (15% de la Nota)

### Entregables y Logística
- **Subida digital:** **07/01/2027 antes de las 14:00 UK** en Blackboard (Turnitin). Archivo de **1 sola página en formato A1** en **PowerPoint (`.pptx`)** *(594 × 841 mm vertical o 841 × 594 mm horizontal; configurar tamaño de diapositiva a A1 desde el minuto 1)*.
- **Impresión y defensa:** **13/01/2027 (19:00–19:15)** presencial en Madrid. Llevar el **póster impreso en papel A1** para colgar en la pared. **No hace falta llevar portátil ni tablet.**
- **Estructura de la defensa:** **5 minutos de exposición** clara y estructurada + **4 minutos de preguntas (Q&A)** ante tribunal (Supervisor + 2nd Marker).

### Las 7 Secciones Obligatorias (Brief Oficial)
1. **Header:** Título impactante + subtítulo de 1 frase + **tu nombre** + **nombre del supervisor (`Victor Deutsch`)** *(nombres con fuente más pequeña que el título)*.
2. **Problem Statement:** El cuello de botella visual en rescate aéreo (15–40 px a 40–100 m, fatiga humana, coste de *Loc8*) + pregunta de investigación e hipótesis.
3. **What have others done before?:** Estado del arte (YOLO full-frame vs. *SAHI*, literatura previa en `HERIDAL`, soluciones comerciales *Loc8*) dejando **cristalina la novedad tripartita** de `SAR-VISION`. *(Victor insistió mucho en clase en que esta sección NO puede faltar ni quedarse floja).*
4. **Methods:** Diagrama visual limpio de la arquitectura (`YOLOv11 + SAHI + HSV/Lab + Dashboard Offline`), splits limpios de `HERIDAL` y protocolo de métricas.
5. **Results so far:** Resultados preliminares reales (baseline `YOLOv11` vs. `SAHI` inicial sobre `HERIDAL`, gráficas de barras/líneas con unidades y ejes claros + ejemplos visuales de detección en imágenes aéreas). *Si faltan resultados finales, mostrar resultados iniciales + expectativas cuantitativas claras.*
6. **Where next?:** Hoja de ruta clara de Enero a Mayo 2027 (filtro cromático dual, optimización `FP16/ONNX`, dashboard offline GPS, aprobación ética/AESA y pruebas de campo).
7. **References:** Formato **Harvard** estricto, ubicadas en una esquina con fuente más pequeña.

### Reglas de Diseño Visual y Tipografía (Rúbrica + Clase 09/12/2026)
- **Regla de los 3 segundos:** A 2 metros de distancia, el evaluador debe entender al instante qué construyes, qué problema resuelves y qué resultados obtienes.
- **Flujo visual:** Estructura en **3 o 4 columnas verticales** con lectura natural de arriba-abajo e izquierda-derecha (*Z-pattern*), numerando secciones o usando flechas sutiles.
- **Tipografía obligatoria:**
  - **Título principal:** `72–85 pt` (legible a 2–3 metros, fuente *sans-serif* en negrita).
  - **Encabezados de sección:** `36–45 pt` en negrita.
  - **Cuerpo de texto:** `24–28 pt` (**nunca menor de `20 pt`** salvo en *References*).
- **Contraste y estética académica:** **Texto oscuro sobre fondo claro/blanco** (máxima legibilidad bajo luz de sala). Paleta sobria de 2–3 colores (sin collages ni aspecto de folleto comercial).
- **Espacio en blanco:** Mantener al menos un **25% de espacio libre/neutro** para que respire.
- **Cero dumps de código:** Prohibido pegar bloques de código. Usar diagramas de arquitectura, flujogramas y gráficas reales con ejes, unidades y **pie de figura con título/fuente**.
- **Recurso extra recomendado por Victor:** Incluir un **código QR** discreto que enlace al repositorio de GitHub o a un vídeo corto de demostración del sistema/dron (no puedes volar un dron en clase, pero el QR extiende la experiencia).

### Rúbrica Exacta del Póster (`POSTER_Marking_Scheme_2025-26.xlsx`)
Evaluado por **2 correctores** (Supervisor + 2nd Marker, media de ambos). Escala por criterio: `0` (inexistente), `0.1–3.4` (Poor), `3.5` (Narrow fail), `4` (Just acceptable), `5` (Adequate), `6` (Good), `7` (Very good), **`8+` (Excellent / First Class)**.

| Criterio | Peso | Qué exige el tribunal para `8+` (Excelente) |
| :--- | :---: | :--- |
| **1. Content** | **33.33%** | Todo el contenido está alineado con el proyecto; destaca claramente el problema y la contribución/novedad; lenguaje técnico preciso; incluye las 7 secciones y referencias Harvard. |
| **2. Layout and Design** | **33.33%** | Ilustraciones gráficas de calidad, diseño limpio y sin sobrecarga (*uncluttered*), estéticamente profesional, flujo claro y lógico. |
| **3. Presentation and Defending** | **33.33%** | Responder con seguridad y rigor a preguntas sobre hechos, teoría, decisiones de diseño y proceso; demostrar dominio real y aprendizaje del proyecto. |

---

## 6. Assessment 2: Memoria Final y Artefacto Digital (85% de la Nota)

- **Entrega oficial:** **05/05/2027 — 14:00 UK** vía Blackboard / Turnitin (equivalente a ~8.500–10.000 palabras + código fuente en GitHub).
- **Plantilla obligatoria:** [U10838-Individual_Study_40_Template.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/GUIAS_Y_DIAPOSITIVAS/U10838-Individual_Study_40_Template.docx).

### Rúbrica Exacta de la Tesis (`U10838-IS40_Module_Thesis_Rubric_1_.pdf`)

| Bloque / Criterio | Peso | Requisitos para *Very Good / Excellent* (**70–100% — First Class**) |
| :--- | :---: | :--- |
| **PART A: DEVELOPMENT** | **15%** | |
| A1. Developing a Work Plan | 5% | Plan exhaustivo y detallado en **Appendix D**: objetivos claros, Gantt realista con hitos, análisis de progreso real vs. planificado y gestión de desviaciones. |
| A2. Working Independently | 5% | Autonomía constante, resolución proactiva de problemas, buena gestión del tiempo y reuniones preparadas con el supervisor (evidenciadas en **Appendix E**). |
| A3. Initiative & Imagination | 5% | Iniciativa y creatividad excepcionales; alcance innovador con elementos únicos (tripartito SAHI + cromático + offline) que aportan valor real. |
| **PART B: REPORT** | **85%** | |
| B1. Introduction | 10% | Introducción atractiva y autosuficiente; contexto, problema, alcance, relevancia y subsección explícita `"Aims and Objectives"`. |
| B2. Literature Review | 20% | Revisión crítica y profunda (*from listing to linking*); sintetiza múltiples fuentes académicas y software existente (*Loc8*, *HERIDAL*); identifica el *gap* y justifica el proyecto. |
| B3. Main Chapters | 35% | Metodología robusta y justificada; implementación detallada y efectiva; resultados claros y analizados en profundidad; novedad demostrada; consideraciones **legales y éticas** completas. |
| B4. Conclusions | 8% | Conclusiones perspicaces y respaldadas por datos; evaluación crítica frente al RP (qué se logró y qué no); aprendizajes y trabajo futuro. *Sin ideas nuevas.* |
| B5. References | 7% | Referencias amplias, académicas (IEEE/ACM/CVPR/Springer/arXiv) y formateadas impecablemente en **Harvard**. |
| B6. Presentation, Org. & Style | 5% | Presentación, coherencia, lenguaje académico, tablas/figuras numeradas y maquetación impecables. |

### Estructura Obligatoria de la Memoria (Plantilla `U10838`)
1. **Portada Oficial:** `FAO Victor Deutsch`, título, autor, email, declaración de originalidad/Data Protection/ética firmada y fecha.
2. **GenAI Declaration:** Declaración **AIAS Level 2** al inicio del documento.
3. **Abstract** *(página propia)*: **Máximo 300 palabras**, interlineado sencillo, autosuficiente (problema, método y resultados clave).
4. **Acknowledgements** *(página propia)*: Obligatorio incluso si no se recibió ayuda (en tal caso, declararlo explícitamente).
5. **Contents** *(página propia)*: Índice completo incluyendo **todos los apéndices** con números de página.
6. **List of Figures** y **List of Tables** *(páginas propias)*: Numeración por capítulo (`Figure 2.1`, `Table 3.1`).
7. **Chapter 1: Introduction:** Contexto, problema, justificación, subsección obligatoria con título exacto **`Aims and Objectives`**, resumen de lo intentado/logrado y mapa de capítulos.
8. **Chapter 2: Literature Review:**
   - **Regla de oro del Workshop:** *From listing to linking* (agrupar por temas y sintetizar críticamente, nunca hacer un catálogo "Autor A dijo X, Autor B dijo Y").
   - Primer párrafo indicando el alcance de la revisión.
   - Incluir papers + software existente (*Loc8*, *SAHI*, *YOLO*) + datasets (*HERIDAL*, *VisDrone*, *SeaDronesSee*) + estándares/normativas (AESA/GDPR).
   - **Tabla comparativa de herramientas/enfoques** que derive directamente en los requisitos de `SAR-VISION`.
   - Resumen final conectando los hallazgos de la literatura con tus decisiones de diseño.
9. **Chapter 3: Legal, Ethical & Professional Considerations:**
   - **Legal:** GDPR / Data Protection Act, privacidad en grabación aérea, normativa EASA/AESA Open Category A1/A3, licencias *open-source*.
   - **Ethical:** Ética CCCU, consentimiento informado de voluntarios, minimización de datos, riesgo de falsos negativos en rescate real (*human-in-the-loop* obligatorio, el software asiste pero nunca sustituye al rescatista), sesgos de color de ropa.
10. **Chapter 4: Methodology & System Design (Architecture):**
    - Justificar **todas las decisiones estratégicas** (por qué `YOLOv11`, por qué `SAHI`, por qué `HSV/Lab` como bonus y no filtro duro, por qué `Streamlit + Leaflet` offline, por qué `HERIDAL` y cómo se diseñó el split sin fuga).
    - Ventajas, desventajas y cómo se mitigaron.
11. **Chapter 5: Implementation:**
    - Pipeline de datos, entrenamiento/inferencia, módulo cromático, optimización `FP16/ONNX`, parser EXIF/GPS y dashboard offline.
    - Diagramas de flujo/arquitectura y decisiones de ingeniería limpias (código extenso va a anexos o GitHub, no en bloques gigantes en el cuerpo).
12. **Chapter 6: Experimental Results, Evaluation & Discussion:**
    - **Findings:** Tablas y gráficas limpias de todos los benchmarks (`Baseline` vs. `SAHI` vs. `SAHI + Chromatic` vs. `FP16/ONNX`, curva `Recall vs. FPR`, FPS, VRAM, rendimiento por altitud/oclusión, pruebas de campo o simulación).
    - **Evaluation:** Responder explícitamente a RQ1–RQ4 y confirmar/matizar la hipótesis.
    - **Discussion:** Conversación a 3 bandas entre **Literatura ↔ Metodología ↔ Resultados** (comparar tus métricas contra papers previos de `HERIDAL`). **NO introducir nueva literatura en este capítulo.**
13. **Chapter 7: Conclusion:**
    - Resumen global sin ideas nuevas.
    - Evaluación crítica explícita de **qué se ha logrado y qué no respecto al Research Proposal (RP)**.
    - Lecciones aprendidas, recomendaciones para equipos de rescate y líneas de trabajo futuro.
14. **References (Harvard)** y **Bibliography** *(si procede)*.

### Reglas Estrictas de los Apéndices A–E (¡ATENCIÓN: PENALIZAN SI SE INCUMPLEN!)

> [!WARNING]
> Los títulos y contenidos de **Appendices A–E son FIJOS**. No uses ninguno para otro propósito. **Cada apéndice debe paginarse por separado (`A1, A2...`, `B1, B2...`, `C1...`, `D1...`, `E1...`)**. Si un apéndice no tiene contenido, debe contener exactamente el texto `"Deliberately Left Blank"`.

| Apéndice | Título Obligatorio | Contenido Estricto |
| :---: | :--- | :--- |
| **Appendix A** | `Glossary` | Solo glosario de términos técnicos (`SAHI`, `mAP`, `NMS`, `EXIF`, `AESA`, `FPR`, etc.) o `"Deliberately Left Blank"`. |
| **Appendix B** | `Marking Scheme` | Esquema de evaluación firmado en el RP o especificar literalmente `Default Marking Scheme`. |
| **Appendix C** | `Changes to the Research Proposal` | **Todos** los cambios acordados con Victor tras la aprobación del RP (o `"Deliberately Left Blank"`). |
| **Appendix D** | `Project Management` | **ÚNICO lugar donde puntúa el Project Management (5%).** Debe incluir: Baseline Plan (v1.0), Gantt, CPM, matriz RAG, **progreso real vs. planificado**, análisis de desviaciones y plan revisado (v2.0) si hubo cambios. |
| **Appendix E** | `Meetings with Supervisor` | Registro de **todas** las reuniones con Victor Deutsch: fecha, hora, lugar/modalidad, propósito, resumen de lo tratado y acciones acordadas. |
| **Appendix F+** | *(Opcionales)* | Research Proposal original, formularios de ética aprobados (sin datos personales), tablas raw extensas, manual de usuario, capturas adicionales del dashboard. |

---

## 7. Ética, Protección de Datos (GDPR) y Normativa Aérea (AESA / EASA)

### Acción Inmediata Pendiente
Antes de grabar cualquier vídeo con personas/voluntarios:
1. Rellenar [ETHICS-REVIEW-FORM-Taught-Programmes-0924.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/Ethics_and_Data/ETHICS-REVIEW-FORM-Taught-Programmes-0924.docx) y enviarlo a Victor Deutsch para aprobación.
2. Preparar los documentos de voluntarios basados en las plantillas oficiales:
   - [Participant-Information-0924.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/Ethics_and_Data/Participant-Information-0924.docx)
   - [Consent-form-0924.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/Ethics_and_Data/Consent-form-0924.docx)

### Checklist Ético-Legal de CCCU (Workshop de Ética)
- [ ] **Legalidad:** Cumplimiento de GDPR/LOPDGDD y normativa EASA/AESA (Categoría Abierta A1/A3, registro operador, seguro si aplica, chequeo de zonas UAS / NOTAMs en ENAIRE Drones).
- [ ] **Consentimiento informado:** Ningún tercero no consentido grabado; voluntarios mayores de edad con PIS y Consent Form firmados.
- [ ] **Almacenamiento y anonimización:** Vídeos guardados en almacenamiento cifrado/OneDrive CCCU, acceso restringido, sin metadatos personales identificables en el repositorio público de GitHub, y borrado tras la evaluación si así se pacta en el PIS.
- [ ] **Minimización de datos:** No recoger ningún dato que no se vaya a usar en el estudio.
- [ ] **Seguridad física y reputacional:** Evaluación de riesgos del vuelo (distancia a personas/edificios, viento, VLOS).

---

## 8. Plan de Trabajo Oficial (`Appendix D` · 400h) y Matriz de Riesgos

### Work Packages e Hitos (`WP1–WP6`, máximo 20h por tarea hoja)

| WP | Contenido | Horas | Fechas Gantt Baseline | Hito / Entregable |
| :---: | :--- | :---: | :---: | :--- |
| **WP1** | Revisión bibliográfica, posicionamiento vs. `HERIDAL` y base Harvard | **50h** | 26/10/2026 – 20/11/2026 | **M1:** Lit Review & SOTA Notes |
| **WP2** | Dataset `HERIDAL`, splits limpios `train/val/test`, pipeline slicing y auditoría anotaciones | **45h** | 23/11/2026 – 16/12/2026 | **M2:** Dataset & Pipeline Listos |
| **WP3** | `YOLOv11` baseline + `SAHI` + filtro cromático `HSV/Lab` + `FP16/ONNX` + benchmark dual | **95h** | 17/12/2026 – 08/02/2027 | **M3:** Motor CV Validado *(3.1 y 3.2 prioritarios para el póster)* |
| **WP4** | Arquitectura offline + parser EXIF/GPS + dashboard `Streamlit/Leaflet` + export `GPX/GeoJSON` | **60h** | 09/02/2027 – 12/03/2027 | **M4:** Dashboard Offline Operativo |
| **WP5** | Aprobación ética/consentimiento + cumplimiento AESA + vuelos de campo (o fallback) + validación E2E | **50h** | 15/03/2027 – 13/04/2027 | **M5:** Evidencia de Campo Completa |
| **WP6** | Gestión (`Appendix D/E`), **Póster (15%)**, redacción continua Cap. 3–6 y **Memoria Final (85%)** | **100h** | 26/10/2026 – 05/05/2027* | **M6:** Entrega Final Blackboard |
| **TOTAL** | **Esfuerzo Nominal BSc (Hons)** | **400h** | **~14–15 h/semana** | **60h (~15%) de buffer en WP3, WP5, WP6** |

> **Camino Crítico ($Slack = 0$):** `WP1 → WP2 → WP3 → WP4 → WP5 → WP6`. Cualquier retraso aquí impacta directamente la entrega final.

### Matriz de Riesgos RAG (`Appendix D.5`)

| ID | Riesgo y Disparador | P×I | Nivel | Mitigación y Plan de Contingencia |
| :-: | :--- | :-: | :-: | :--- |
| **R1** | Retraso en aprobación ética o consentimiento de voluntarios | 3×4=**12** | 🔴 RED | Enviar `ETHICS-REVIEW-FORM` ya. Si se bloquea, pivotar 100% a datasets públicos (`HERIDAL`, `SeaDronesSee`). |
| **R2** | Mal tiempo o restricciones aéreas AESA/NOTAM en Mar–Abr | 4×3=**12** | 🔴 RED | Ventana flexible de 3 semanas + suite offline de vídeos aéreos SAR de alta resolución para simular *live feed*. |
| **R3** | Retraso en redacción por perfeccionismo técnico | 4×4=**16** | 🔴 RED | **Regla de Escritura Continua:** redactar Cap. 3 (Ética/Metodología) y Cap. 4 (Arquitectura) en Feb–Mar en paralelo al código (≥6.000 palabras antes de `WP5`). |
| **R4** | Cuello de botella GPU / VRAM OOM entrenando parches | 3×3=**9** | 🟡 AMBER | Entrenamiento pesado en Colab Pro / Kaggle GPU; portátil local reservado a inferencia `FP16/ONNX`. |
| **R5** | Filtro cromático reduce el *Victim Recall* (ropa neutra/oscura) | 3×3=**9** | 🟡 AMBER | Implementar como *confidence-weighting bonus* ajustable (nunca gate duro) + medir curva `Recall vs. FPR`. |
| **R6** | Fallo de hardware local / pérdida de código o resultados | 2×5=**10** | 🟡 AMBER | `git push` diario automático a GitHub privado + backup de datasets/pesos/tesis en OneDrive CCCU. |

---

## 9. Estructura Recomendada del Proyecto (`C:\Users\barri\OneDrive\Desktop\TFG`)

Para mantener el repositorio limpio, reproducible y digno de un proyecto de ingeniería *First Class* (todo código y carpetas en inglés `kebab-case`):

```text
C:\Users\barri\OneDrive\Desktop\TFG\
├── TFG_MASTER_GUIDE.md          # Este documento maestro (fuente de verdad)
├── README.md                    # Documentación pública del repo (setup, uso, resultados)
├── pyproject.toml / requirements.txt
├── configs/                     # Configuraciones YAML (splits, YOLO, SAHI, HSV/Lab)
├── data/                        # .gitignored (raw HERIDAL, splits manifest, sample videos)
├── src/
│   └── sar_vision/
│       ├── data/                # Ingesta HERIDAL, splits limpios, validación anotaciones
│       ├── detection/           # Baseline YOLOv11 + wrapper SAHI + NMS
│       ├── chromatic/           # Módulo de ponderación cromática HSV / Lab
│       ├── optimization/        # Exportación y runtime FP16 / ONNX / TensorRT
│       ├── telemetry/           # Parser EXIF/SRT/GPS (lat, lon, altitud, pitch, FOV)
│       ├── evaluation/          # Métricas (mAP, P/R/F1, FPR, FPS, VRAM, gráficas)
│       └── dashboard/           # App Streamlit + mapa offline Leaflet/Folium + GPX/GeoJSON
├── scripts/                     # CLI scripts reproducibles (train, eval, benchmark, export)
├── tests/                       # Tests unitarios y de integración (pytest)
├── results/                     # Tablas CSV/JSON y figuras de alta resolución (300 DPI)
├── poster/                      # Borradores, assets y PPTX A1 final (Assessment 1)
├── thesis/                      # Capítulos, Appendix C/D/E logs y documento final U10838
└── ethics/                      # Formularios de ética, PIS, Consent Form y checklist AESA
```

---

## 10. Consejos Clave de Clase y Trampas a Evitar (Para First Class >70%)

1. **Un TFG NO es solo "hacer una app":** Todo debe responder a las preguntas de investigación con **evidencia empírica y rigor científico** (comparativas controladas, *ablations*, análisis crítico de fallos).
2. **El hilo conductor (*Golden Thread*):** Cada sección del *Literature Review* debe justificar una decisión en *Methodology/Design*, que luego se implementa en *Implementation*, se mide en *Results* y se contrasta de vuelta con la literatura en *Discussion*. Si una sección de literatura no se usa después, sobra.
3. **No esperes a terminar el código para escribir (`R3`):** Documenta cada experimento, decisión técnica y reunión con Victor el mismo día.
4. **Registra TODAS las reuniones con Victor (`Appendix E`):** Fecha, hora, temas, feedback y acciones. Es la prueba directa de *Independent Working* (5%).
5. **Cuida el *Abstract* y la *Conclusion*:** Como advierte la plantilla `U10838`, son lo primero y lo último que leen los examinadores, y la conclusión suele "quedarse sin fuelle". Resérvale tiempo de calidad.
6. **Para el Póster (07/01/2027):** Prioriza tener cuanto antes `WP2` (split limpio de `HERIDAL`) y un **primer benchmark cuantitativo real** (`YOLOv11` full-frame vs. `YOLOv11 + SAHI`) con 1–2 gráficas claras + 1 comparativa visual (imagen aérea con detección fallida en baseline vs. detectada con SAHI). Eso marca la diferencia entre un 6 y un 8+.

---

## 11. Índice de Documentos Fuente (`C:\Users\barri\OneDrive\Desktop\UNI\TFG`)

- **Contexto previo:** [CONTEXTO_COMPLETO_TFG_SAR_VISION.md](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/CONTEXTO_COMPLETO_TFG_SAR_VISION.md)
- **Propuesta aprobada (v2):** [Research_Proposal_Santiago_Castro_Salt_v2.pdf](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/ASSESSMENT_PROPUESTA/ENTREGAS_OFICIALES/Research_Proposal_Santiago_Castro_Salt_v2.pdf)
- **Baseline Project Plan (Appendix D):** [Baseline_Project_Plan_Appendix_D.md](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/ASSESSMENT_PROPUESTA/ENTREGAS_OFICIALES/Baseline_Project_Plan_Appendix_D.md)
- **Brief del Póster:** [assessment-brief_diss_ass1.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/ASSESSMENT_1_POSTER/Brief_y_Guias/assessment-brief_diss_ass1.docx)
- **Rúbrica del Póster:** [POSTER_Marking_Scheme_2025-26.xlsx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/ASSESSMENT_1_POSTER/Brief_y_Guias/POSTER_Marking_Scheme_2025-26.xlsx)
- **Handbook del Módulo:** [Final_Dissertation_Module_Handbook_2025-26.pdf.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/Final_Dissertation_Module_Handbook_2025-26.pdf.docx)
- **Plantilla Oficial Tesis:** [U10838-Individual_Study_40_Template.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/GUIAS_Y_DIAPOSITIVAS/U10838-Individual_Study_40_Template.docx)
- **Rúbrica Oficial Tesis:** [U10838-IS40_Module_Thesis_Rubric_1_.pdf](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/GUIAS_Y_DIAPOSITIVAS/U10838-IS40_Module_Thesis_Rubric_1_.pdf)
- **Formulario de Ética:** [ETHICS-REVIEW-FORM-Taught-Programmes-0924.docx](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/MATERIAL/Ethics_and_Data/ETHICS-REVIEW-FORM-Taught-Programmes-0924.docx)
- **Transcripción Clase Póster:** [Clase_2026-12-09_Poster_Transcript.txt](file:///C:/Users/barri/OneDrive/Desktop/UNI/TFG/TRANSCRIPCIONES/RAW/Clase_2026-12-09_Poster_Transcript.txt)
