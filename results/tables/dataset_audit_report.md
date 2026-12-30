# Auditoría real del dataset HERIDAL (`10.5281/zenodo.5662351`)

- **Total de imágenes verificadas:** `1619`
- **Total de personas anotadas válidas:** `3091`
- **Fugas entre splits detectadas:** `Ninguna (0)`
- **Anomalías XML / duplicados registrados:** `1`
- **Mediana de tamaño humano (`sqrt(w*h)`):** `60.9 px` (P90: `86.9 px`)
- **Porcentaje de objetivos `<= 40 px`:** `8.2%`

## Resumen por partición congelada

| Split | Imágenes | Con persona | Vacías (FPR real) | Cajas GT | `<15px` | `15-25px` | `25-40px` | `>40px` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `train` | 1156 | 734 | 422 | 2370 | 0 | 1 | 205 | 2164 |
| `val` | 362 | 186 | 176 | 384 | 0 | 0 | 12 | 372 |
| `test` | 101 | 101 | 0 | 337 | 0 | 0 | 36 | 301 |

## Resoluciones nativas encontradas (top 10)

- `4000x3000`: 1615 imágenes
- `4000x2250`: 4 imágenes