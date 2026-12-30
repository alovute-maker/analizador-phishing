"""Estructuras de datos que comparten todos los módulos."""
from dataclasses import dataclass, field


@dataclass
class Indicio:
    """Una señal de phishing: qué es, cuánto pesa y por qué importa."""
    regla: str
    puntos: int
    titulo: str
    explicacion: str
    evidencias: list[str] = field(default_factory=list)


@dataclass
class Enlace:
    url: str
    texto: str = ""  # texto visible, si el correo es HTML


@dataclass
class Correo:
    asunto: str = ""
    remitente_nombre: str = ""
    remitente_email: str = ""
    responder_a: str = ""
    autenticacion: str = ""
    texto: str = ""
    enlaces: list[Enlace] = field(default_factory=list)
    adjuntos: list[str] = field(default_factory=list)
