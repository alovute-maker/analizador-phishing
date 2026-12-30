"""Reglas sobre enlaces. Se analiza solo el texto: NUNCA se visitan."""
import ipaddress
import re
from urllib.parse import urlsplit

from .dominios import dominio_registrado, marca_imitada
from .modelos import Correo, Indicio

ACORTADORES = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "ow.ly", "goo.gl", "rebrand.ly"}
TLD_ABUSADOS = {"xyz", "top", "click", "tk", "ml", "ga", "cf", "gq", "icu", "buzz", "zip", "mov"}
DESCARGAS = (".exe", ".scr", ".apk", ".js", ".vbs", ".bat", ".iso", ".msi", ".hta")


def es_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def host_de(url: str) -> str:
    if url.startswith("//"):
        url = "https:" + url
    elif not re.match(r"https?://", url, re.I):
        url = "https://" + url
    return (urlsplit(url).hostname or "").lower()


def revisar_enlaces(correo: Correo) -> list[Indicio]:
    hallados = []
    dominio_remitente = dominio_registrado(correo.remitente_email.rpartition("@")[2])

    def anotar(regla, puntos, titulo, explicacion, evidencia):
        hallados.append(Indicio(regla, puntos, titulo, explicacion, [evidencia]))

    for enlace in correo.enlaces:
        url = enlace.url
        try:
            host, partes = host_de(url), urlsplit(url)
        except ValueError:
            anotar("url_rota", 15, "Enlace mal formado",
                   "La dirección no es válida; a veces se hace para esquivar filtros.", url)
            continue
        if not host:
            continue

        if es_ip(host):
            anotar("ip", 30, "El enlace va a una IP, no a un dominio",
                   "Las empresas usan su dominio. Una IP suelta oculta quién hay detrás.", url)
        elif marca := marca_imitada(host):
            anotar("marca", 40, f"El enlace parece imitar a «{marca}»",
                   "El dominio contiene la marca o se le parece, pero no es el oficial.", url)
        if dominio_remitente and dominio_registrado(host) != dominio_remitente:
            anotar("otro_dominio", 15, "El enlace va a un dominio distinto del remitente",
                   "Señal débil: también pasa en correos legítimos, pero suma con otras.",
                   f"Escribe {correo.remitente_email} → enlaza a {url}")
        if "@" in partes.netloc:
            anotar("arroba", 30, "El enlace lleva una @ que engaña",
                   "El navegador ignora lo que va antes de la @: el destino real es lo de después.", url)
        if "xn--" in host or not host.isascii():
            anotar("punycode", 25, "El dominio usa caracteres especiales",
                   "Puede haber letras de otro alfabeto que parecen iguales a las normales.", url)
        if dominio_registrado(host) in ACORTADORES:
            anotar("acortador", 15, "Enlace acortado",
                   "No se ve a dónde lleva hasta que se abre.", url)
        if host.rsplit(".", 1)[-1] in TLD_ABUSADOS:
            anotar("tld", 15, "Terminación de dominio muy usada en fraudes",
                   "No es prueba por sí sola, pero suma con otras señales.", url)
        if host.count(".") >= 4 and not es_ip(host):
            anotar("subdominios", 15, "Demasiados subdominios",
                   "Se usan para que al principio se lea un nombre conocido.", url)
        if partes.scheme.lower() == "http":
            anotar("http", 10, "Enlace sin cifrar (http)",
                   "Lo que escribas viajaría sin proteger. Ojo: tener https tampoco garantiza que sea legítimo.", url)
        if partes.path.lower().endswith(DESCARGAS):
            anotar("descarga", 35, "El enlace descarga un programa",
                   "Es una vía típica de instalar malware.", url)

        visible = re.match(r"(?:https?://)?((?:[\w-]+\.)+[a-z]{2,})(?=[/:\s]|$)", enlace.texto, re.I)
        if visible and dominio_registrado(visible.group(1)) != dominio_registrado(host):
            anotar("texto_distinto", 40, "El texto del enlace no coincide con su destino",
                   "Enseña una dirección, pero lleva a otra.", f"Muestra «{enlace.texto}» → va a {url}")
    return hallados
