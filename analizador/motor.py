"""Junta todas las reglas y calcula el riesgo final."""
import re

from .dominios import dominio_registrado
from .lector import leer
from .modelos import Correo, Indicio
from .reglas_correo import revisar_correo
from .reglas_enlaces import es_ip, host_de, revisar_enlaces
from .reglas_texto import revisar_texto

UMBRAL_MEDIO, UMBRAL_ALTO = 25, 60

CONSEJOS = {
    "alto": ["No pulses los enlaces ni abras los adjuntos.",
             "No respondas ni des ningún dato.",
             "Avisa a tu equipo de IT o a la empresa suplantada y borra el mensaje.",
             "Si ya diste datos, cambia la contraseña y llama a tu banco."],
    "medio": ["No uses los enlaces: entra tú escribiendo la web oficial.",
              "Confirma con el remitente por otro canal, como su teléfono oficial."],
    "bajo": ["No se han visto señales claras, pero eso no garantiza que sea seguro.",
             "Si no lo esperabas, compruébalo por otro canal."],
}


def desactivar(texto: str) -> str:
    """Deja los enlaces inservibles al mostrarlos: https://a.com -> hxxps://a[.]com"""
    def cambiar(m):
        esquema, resto = m.group(1), m.group(2)
        host, barra, ruta = resto.partition("/")
        return esquema.lower().replace("http", "hxxp") + "://" + host.replace(".", "[.]") + barra + ruta
    return re.sub(r"(https?)://(\S+)", cambiar, texto, flags=re.I)


def _agrupar(indicios: list[Indicio]) -> list[Indicio]:
    """Cada regla puntúa una sola vez aunque salte en diez enlaces."""
    grupos: dict[str, Indicio] = {}
    for i in indicios:
        if i.regla not in grupos:
            grupos[i.regla] = i
        else:
            grupos[i.regla].evidencias += [e for e in i.evidencias
                                           if e not in grupos[i.regla].evidencias]
    return sorted(grupos.values(), key=lambda i: -i.puntos)


def _destinos(correo: Correo) -> list[dict]:
    """Dominio real de cada enlace, sin repetir y sin visitarlo."""
    vistos = {}
    for enlace in correo.enlaces:
        try:
            host = host_de(enlace.url)
        except ValueError:
            continue
        if host:
            dominio = host if es_ip(host) else dominio_registrado(host)
            vistos[enlace.url] = {"dominio": dominio.replace(".", "[.]"),
                                  "url": desactivar(enlace.url)}
    return list(vistos.values())


def analizar(entrada: str) -> dict:
    if not entrada.strip():
        raise ValueError("Pega un correo, un mensaje o un enlace.")
    correo = leer(entrada)
    indicios = _agrupar(revisar_enlaces(correo) + revisar_correo(correo) + revisar_texto(correo))
    puntos = min(100, sum(i.puntos for i in indicios))
    nivel = "alto" if puntos >= UMBRAL_ALTO else "medio" if puntos >= UMBRAL_MEDIO else "bajo"
    for i in indicios:
        i.evidencias = [desactivar(e) for e in i.evidencias]
    return {"puntos": puntos, "nivel": nivel, "indicios": indicios,
            "consejos": CONSEJOS[nivel], "destinos": _destinos(correo),
            "num_enlaces": len(correo.enlaces),
            "num_adjuntos": len(correo.adjuntos)}
