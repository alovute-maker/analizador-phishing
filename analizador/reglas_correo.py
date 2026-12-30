"""Reglas sobre remitente, cabeceras y adjuntos."""
import re

from .dominios import MARCAS, dominio_registrado, marca_en_nombre, marca_imitada
from .modelos import Correo, Indicio

EXT_PELIGROSAS = {"exe", "scr", "js", "vbs", "bat", "cmd", "ps1", "iso", "img", "lnk", "hta", "msi", "jar"}
EXT_REVISAR = {"docm", "xlsm", "pptm", "html", "htm", "zip", "rar", "7z", "one"}


def revisar_correo(correo: Correo) -> list[Indicio]:
    hallados = []
    dominio = correo.remitente_email.rpartition("@")[2]

    if dominio:
        marca = marca_en_nombre(correo.remitente_nombre)
        if marca and dominio_registrado(dominio) not in MARCAS[marca]:
            hallados.append(Indicio(
                "remitente_marca", 35, f"Dice ser «{marca}», pero escribe desde otro dominio",
                "El nombre visible lo elige quien envía. Lo que cuenta es la dirección.",
                [f"{correo.remitente_nombre} <{correo.remitente_email}>"]))
        elif marca := marca_imitada(dominio):
            hallados.append(Indicio(
                "remitente_marca", 35, f"El dominio del remitente parece imitar a «{marca}»",
                "Se parece al oficial, pero no lo es.", [correo.remitente_email]))

        otro = correo.responder_a.rpartition("@")[2]
        if otro and dominio_registrado(otro) != dominio_registrado(dominio):
            hallados.append(Indicio(
                "responder_a", 20, "La respuesta iría a otro dominio",
                "Si respondes, le llega a alguien distinto de quien aparece como remitente.",
                [f"De: {correo.remitente_email} → Responder a: {correo.responder_a}"]))

    fallos = re.findall(r"\b(spf|dkim|dmarc)=(fail|softfail)\b", correo.autenticacion, re.I)
    if fallos:
        hallados.append(Indicio(
            "autenticacion", 30, "Falla la autenticación del correo",
            "SPF, DKIM y DMARC comprueban si el servidor puede enviar en nombre de ese dominio.",
            [f"{m.upper()}: {r.lower()}" for m, r in fallos]))

    for nombre in correo.adjuntos:
        partes = nombre.lower().split(".")
        if partes[-1] in EXT_PELIGROSAS:
            doble = len(partes) > 2 and partes[-2] in {"pdf", "doc", "docx", "xls", "xlsx", "jpg", "png"}
            hallados.append(Indicio(
                "adjunto", 45, "Adjunto que puede ejecutar código",
                "Lleva doble extensión para parecer un documento." if doble
                else "Este tipo de archivo puede instalar malware al abrirlo.", [nombre]))
        elif partes[-1] in EXT_REVISAR:
            hallados.append(Indicio(
                "adjunto_revisar", 15, "Adjunto que conviene revisar",
                "Puede llevar macros, una web falsa o archivos ocultos dentro.", [nombre]))
    return hallados
