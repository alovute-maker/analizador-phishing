"""Reglas sobre lo que dice el mensaje: técnicas de ingeniería social."""
import re
import unicodedata

from .modelos import Correo, Indicio

# (regla, puntos, título, explicación, patrones sin tildes y en minúsculas)
REGLAS = [
    ("urgencia", 15, "Mete prisa",
     "La urgencia busca que actúes sin pensar.",
     [r"urgente", r"inmediatamente", r"de inmediato", r"en (las proximas )?\d+ ?(h|horas)\b",
      r"ultimo aviso", r"antes de que", r"urgent", r"immediately", r"within \d+ hours"]),
    ("amenaza", 20, "Amenaza con una consecuencia",
     "El miedo a perder la cuenta o a una multa es un gancho clásico.",
     [r"(cuenta|tarjeta|acceso)\b.{0,40}\b(suspendid|bloquead|cancelad|limitad)\w*",
      r"(suspender|bloquear|cancelar)\w*.{0,30}(cuenta|tarjeta|acceso)",
      r"account.{0,30}(suspended|locked|limited)", r"accion(es)? legal(es)?"]),
    ("credenciales", 25, "Pide datos o que inicies sesión",
     "Ninguna empresa seria pide contraseñas, PIN o códigos por correo.",
     [r"(verifi|confirm|actualiz|valid|introdu)\w*.{0,40}(contrasena|clave|identidad|tarjeta|pin\b|(tu|su)s? (datos|cuenta))",
      r"codigo (sms|de verificacion)", r"(verify|confirm|update).{0,30}(password|account|identity)"]),
    ("dinero", 15, "Pide un pago o habla de un cobro",
     "Los pagos pequeños (aduanas, envíos) se usan para robar la tarjeta.",
     [r"(pag|abon)(o|ar|ue|a)\b.{0,40}(tasa|aduana|envio|gastos|multa|\d+[,.]?\d* ?(€|eur))",
      r"tarjeta(s)? regalo", r"gift card", r"cambio de (iban|cuenta bancaria)", r"bitcoin"]),
    ("factura", 15, "Habla de una factura o un pago pendiente",
     "Es un cebo clásico: mucha gente abre una factura por si acaso.",
     [r"\b(factura|pago|recibo|cobro)s?\b.{0,20}\bpendientes?\b", r"pendientes? de pago",
      r"(unpaid|overdue) invoice"]),
    ("premio", 20, "Promete un premio o un reembolso",
     "Si no participaste en nada, no hay premio.",
     [r"has ganado", r"(eres el|afortunad[oa]) ganador", r"(tu|reclama\w*|recoge) (el |tu )?premio", r"reembolso pendiente", r"you (have )?won", r"herencia"]),
    ("saludo", 5, "Saludo genérico",
     "Quien tiene tu cuenta suele llamarte por tu nombre. Es una señal débil.",
     [r"estimad[oa](/a)? (cliente|usuari[oa])", r"dear (customer|user|client)"]),
]


def _normalizar(texto: str) -> str:
    sin_tildes = "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                         if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", sin_tildes)


def revisar_texto(correo: Correo) -> list[Indicio]:
    texto = _normalizar(f"{correo.asunto}. {correo.texto}")
    hallados = []
    for regla, puntos, titulo, explicacion, patrones in REGLAS:
        frases = [m.group(0) for p in patrones if (m := re.search(p, texto))]
        if frases:
            hallados.append(Indicio(regla, puntos, titulo, explicacion,
                                    [f"«{f}»" for f in frases[:3]]))
    return hallados
