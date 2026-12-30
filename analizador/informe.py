"""Pasa el resultado a texto, para enviarlo a IT o adjuntarlo a una incidencia."""
from datetime import datetime


def _una_linea(texto: str) -> str:
    return " ".join(texto.split())


def a_texto(r: dict, fecha: datetime | None = None) -> str:
    fecha = fecha or datetime.now()
    lineas = ["INFORME DEL ANALIZADOR DE PHISHING", f"Fecha: {fecha:%d/%m/%Y %H:%M}",
              f"Riesgo: {r['nivel'].upper()} ({r['puntos']}/100)", "", "PISTAS"]
    for i in r["indicios"]:
        lineas.append(f"- [+{i.puntos}] {i.titulo}")
        lineas += [f"    {_una_linea(e)}" for e in i.evidencias]
    if not r["indicios"]:
        lineas.append("- Ninguna")
    if r["destinos"]:
        lineas += ["", "DESTINO REAL DE LOS ENLACES"]
        lineas += [f"- {d['dominio']}  ({_una_linea(d['url'])})" for d in r["destinos"]]
    lineas += ["", "QUÉ HACER"] + [f"- {c}" for c in r["consejos"]]
    lineas += ["", "Resultado orientativo, basado en reglas. Los enlaces están desactivados a propósito."]
    return "\n".join(lineas) + "\n"
