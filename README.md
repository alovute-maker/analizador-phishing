# Analizador de phishing

Pegas un correo, un SMS o un enlace y te dice el **riesgo (0-100)**, **por qué** y **qué hacer**.
Funciona sin conexión: no abre los enlaces, no guarda los mensajes y no necesita claves de API.

![Resultado de un correo de ejemplo](docs/captura.png)

Práctica 1 del Máster en Ciberseguridad & IA (Evolve). Desarrollada con ayuda de Claude.

## Qué mira

- **Enlaces:** a dónde van de verdad, si imitan a una marca o si no coinciden con el remitente.
- **Remitente:** nombre y dirección, SPF, DKIM y DMARC.
- **Texto:** prisas, amenazas, pagos y petición de datos.
- **Adjuntos:** programas disfrazados de documentos.

## Instalar y ejecutar

Necesitas Python 3.10 o superior.

**Windows (PowerShell)**
```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

**Linux / Kali**
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Abre http://127.0.0.1:5000

## Tests

Con el mismo Python del entorno: `python -m unittest discover tests`

## Cómo está organizado

| Archivo | Qué hace |
|---|---|
| `app.py` | La web (Flask) |
| `analizador/lector.py` | Lee el correo, el texto o el enlace |
| `analizador/reglas_enlaces.py` | IP, acortadores, @, texto que no coincide… |
| `analizador/reglas_correo.py` | Remitente, SPF/DKIM/DMARC, adjuntos |
| `analizador/reglas_texto.py` | Urgencia, amenazas, petición de datos… |
| `analizador/dominios.py` | Marcas y dominios oficiales |
| `analizador/informe.py` | Pasa el resultado a texto para descargarlo |
| `analizador/motor.py` | Suma puntos y da el nivel |

Niveles: bajo (0-24), medio (25-59), alto (60-100).

## Límites

- Usa reglas, así que puede fallar en los dos sentidos. Riesgo bajo no significa seguro.
- La lista de marcas es corta y no detecta todos los parecidos (por ejemplo, `rn` por `m`).
- Una web oficial de otro país (como `amazon.it`) sale como imitación si no está en la lista de `dominios.py`.
- No consulta listas negras ni la antigüedad del dominio.
- Los pesos se han puesto a mano, no con un conjunto de datos real.

**No subáis correos reales al repositorio**: llevan datos personales.
