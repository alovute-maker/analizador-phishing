# Plan de equipo

## Reparto (cada uno se queda una parte, la entiende y la mejora)

| Parte | Archivos | Mejora propuesta |
|---|---|---|
| A. Enlaces | `reglas_enlaces.py`, `dominios.py` | Más marcas; detectar `rn` por `m` |
| B. Correo | `lector.py`, `reglas_correo.py` | Más cabeceras, como Return-Path |
| C. Texto | `reglas_texto.py` | Más frases en español e inglés; menos falsos positivos |
| D. Web | `app.py`, `templates/`, `static/` | Diseño propio; botón de limpiar el cuadro |
| E. Calidad | `tests/`, `ejemplos/`, `docs/` | Más ejemplos inventados, informe y vídeo |

Si sois 2: A+B+C / D+E. Si sois 3: A+B / C+E / D. Si sois 4: A / B / C+E / D.

## Calendario

| Semana | Objetivo |
|---|---|
| 4-10 enero | Repo creado, a todos les funciona, partes elegidas |
| 11-17 enero | Cada uno termina su mejora con sus tests |
| 18-24 enero | Unir todo, corregir fallos, informe |
| 25-29 enero | Vídeo, ZIP y entrega (límite: 31) |

## Git, para cada cambio

```bash
git switch -c mejora-enlaces
git add -A
git commit -m "Detecta rn como m en dominios"
git push -u origin mejora-enlaces
```
Después, abrid un pull request y que lo revise otro compañero.

## Guion del vídeo (5-7 min, hablan todos)

1. Qué problema resuelve (30 s)
2. Demo: legítimo, dudoso y phishing (2 min)
3. Cada uno explica su parte y enseña su código (3 min)
4. Cómo usasteis la IA y qué corregisteis (1 min)
5. Límites y mejoras (30 s)
