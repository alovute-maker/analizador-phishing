"""Convierte lo que pega el usuario (correo, texto o enlace) en un Correo."""
import re
from email import message_from_string, policy
from email.utils import parseaddr
from html.parser import HTMLParser

from .modelos import Correo, Enlace

RE_URL = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.I)
RE_CABECERA = re.compile(r"^(from|to|subject|date|received|return-path|reply-to|"
                         r"message-id|mime-version|delivered-to|authentication-results):", re.I | re.M)


class _LectorHTML(HTMLParser):
    """Saca el texto visible y los enlaces, sin ejecutar ni cargar nada."""

    def __init__(self):
        super().__init__()
        self.texto, self.enlaces = [], []
        self._href, self._visible, self._oculto = None, [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._oculto += 1
        elif tag == "a":
            self._href, self._visible = dict(attrs).get("href") or "", []

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._oculto = max(0, self._oculto - 1)
        elif tag == "a" and self._href is not None:
            if re.match(r"(https?:)?//", self._href, re.I):
                self.enlaces.append(Enlace(self._href, "".join(self._visible).strip()))
            self._href = None

    def handle_data(self, data):
        if self._oculto:
            return
        self.texto.append(data)
        if self._href is not None:
            self._visible.append(data)


def _enlaces_de_texto(texto: str) -> list[Enlace]:
    return [Enlace(u.rstrip(".,;:!?)]")) for u in RE_URL.findall(texto)]


def _leer_html(html: str) -> tuple[str, list[Enlace]]:
    lector = _LectorHTML()
    lector.feed(html)
    lector.close()
    return " ".join(lector.texto), lector.enlaces


def _contenido(parte) -> str:
    try:
        return parte.get_content()
    except (LookupError, UnicodeError):  # codificación desconocida o rota
        return (parte.get_payload(decode=True) or b"").decode("utf-8", "replace")


def _leer_mensaje(crudo: str) -> Correo:
    msg = message_from_string(crudo, policy=policy.default)
    nombre, direccion = parseaddr(str(msg.get("From", "")))
    correo = Correo(
        asunto=str(msg.get("Subject", "")),
        remitente_nombre=nombre,
        remitente_email=direccion.lower(),
        responder_a=parseaddr(str(msg.get("Reply-To", "")))[1].lower(),
        autenticacion=" ".join(map(str, msg.get_all("Authentication-Results", []))),
    )
    textos = []
    for parte in msg.walk():
        if parte.is_multipart():
            continue
        if parte.get_filename():
            correo.adjuntos.append(parte.get_filename())
        elif parte.get_content_type() == "text/html":
            texto, enlaces = _leer_html(_contenido(parte))
            textos.append(texto)
            correo.enlaces += enlaces
        elif parte.get_content_type() == "text/plain":
            texto = _contenido(parte)
            textos.append(texto)
            correo.enlaces += _enlaces_de_texto(texto)
    correo.texto = "\n".join(textos)
    return correo


def leer(entrada: str) -> Correo:
    entrada = entrada.strip().replace("\r\n", "\n")
    # Un único enlace o dominio, sin espacios
    if re.fullmatch(r"(https?://)?[^\s/@]+\.[^\s]+", entrada, re.I):
        url = entrada if re.match(r"https?://", entrada, re.I) else "https://" + entrada
        return Correo(enlaces=[Enlace(url)])
    # Un correo completo: dos o más cabeceras en el primer bloque
    if len(RE_CABECERA.findall(entrada.split("\n\n", 1)[0])) >= 2:
        return _leer_mensaje(entrada)
    if re.search(r"<a\s|<html", entrada, re.I):
        texto, enlaces = _leer_html(entrada)
        return Correo(texto=texto, enlaces=enlaces)
    return Correo(texto=entrada, enlaces=_enlaces_de_texto(entrada))
