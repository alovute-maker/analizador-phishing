"""Utilidades de dominios y detección de imitación de marcas."""
import re

# Sufijos de dos niveles frecuentes. Simplificación de la Public Suffix List.
SUFIJOS_DOBLES = {
    "com.es", "org.es", "gob.es", "nom.es", "edu.es", "co.uk", "org.uk",
    "com.mx", "com.ar", "com.br", "com.co", "com.au",
}

# marca -> dominios oficiales. Ampliad esta lista con las que os interesen.
# "bancoejemplo" es una marca INVENTADA para las demos.
MARCAS = {
    "bancoejemplo": {"bancoejemplo.example"},
    "correos": {"correos.es", "correos.com"},
    "santander": {"santander.com", "bancosantander.es", "santander.es"},
    "bbva": {"bbva.es", "bbva.com"},
    "caixabank": {"caixabank.es", "caixabank.com"},
    "paypal": {"paypal.com", "paypal.es"},
    "amazon": {"amazon.es", "amazon.com"},
    "microsoft": {"microsoft.com", "microsoftonline.com"},
    "google": {"google.com", "google.es", "google.co.uk"},
    "apple": {"apple.com"},
    "netflix": {"netflix.com"},
    "agenciatributaria": {"agenciatributaria.gob.es", "agenciatributaria.es"},
    "dhl": {"dhl.com", "dhl.es"},
}

PARECIDOS = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t"})


def dominio_registrado(host: str) -> str:
    """'login.banco.com.es' -> 'banco.com.es'."""
    partes = host.lower().strip(".").split(".")
    if len(partes) <= 2:
        return ".".join(partes)
    n = 3 if ".".join(partes[-2:]) in SUFIJOS_DOBLES else 2
    return ".".join(partes[-n:])


def distancia(a: str, b: str) -> int:
    """Distancia de Levenshtein: cambios de una letra entre dos palabras."""
    fila = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        nueva = [i]
        for j, cb in enumerate(b, 1):
            nueva.append(min(fila[j] + 1, nueva[-1] + 1, fila[j - 1] + (ca != cb)))
        fila = nueva
    return fila[-1]


def marca_imitada(host: str) -> str | None:
    """Devuelve la marca que el dominio parece imitar, o None."""
    registrado = dominio_registrado(host)
    if any(registrado in oficiales for oficiales in MARCAS.values()):
        return None
    for trozo in re.split(r"[.-]", host.lower()):
        # Se prueba el trozo tal cual y con los números cambiados por letras
        for t in {trozo, trozo.translate(PARECIDOS)}:
            for marca in MARCAS:
                if t == marca:
                    return marca
                if len(marca) >= 6 and (
                    t.startswith(marca) or t.endswith(marca)
                    or (len(t) >= 6 and distancia(t, marca) == 1)
                ):
                    return marca
    return None


def marca_en_nombre(nombre: str) -> str | None:
    """Marca mencionada en el nombre visible del remitente."""
    limpio = re.sub(r"[^a-z0-9 ]", "", nombre.lower())
    for marca in MARCAS:
        if marca in limpio.split() or (len(marca) >= 6 and marca in limpio.replace(" ", "")):
            return marca
    return None
