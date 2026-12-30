"""Ejecutar desde la raíz: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from analizador import analizar  # noqa: E402
from analizador.dominios import dominio_registrado, marca_imitada  # noqa: E402
from app import app  # noqa: E402


def reglas(entrada):
    return {i.regla for i in analizar(entrada)["indicios"]}


class Ejemplos(unittest.TestCase):
    def nivel(self, nombre):
        return analizar((RAIZ / "ejemplos" / nombre).read_text(encoding="utf-8"))["nivel"]

    def test_niveles(self):
        self.assertEqual(self.nivel("1_phishing_banco.eml"), "alto")
        self.assertEqual(self.nivel("2_dudoso_paquete.eml"), "medio")
        self.assertEqual(self.nivel("3_legitimo.eml"), "bajo")


class Enlaces(unittest.TestCase):
    def test_oficiales_limpios(self):
        for u in ("https://www.correos.es/seguimiento", "https://login.microsoftonline.com/", "amazon.es"):
            self.assertEqual(analizar(u)["puntos"], 0, u)

    def test_imitaciones(self):
        self.assertEqual(marca_imitada("correos-entrega.example"), "correos")
        self.assertEqual(marca_imitada("paypa1.example"), "paypal")
        self.assertEqual(marca_imitada("arnazon.example"), None)  # límite conocido: rn por m
        self.assertIsNone(marca_imitada("pineapple.example"))

    def test_dominio_compuesto(self):
        self.assertEqual(dominio_registrado("a.b.tienda.com.es"), "tienda.com.es")

    def test_trucos(self):
        self.assertIn("arroba", reglas("mira https://google.com@malo.example/x"))
        self.assertIn("ip", reglas("http://192.0.2.1/login"))
        self.assertIn("acortador", reglas("https://bit.ly/abc"))
        self.assertIn("descarga", reglas("https://malo.example/factura.exe"))

    def test_url_rota_no_rompe(self):
        self.assertIn("url_rota", reglas("entra en http://[malo y ya"))

    def test_texto_distinto(self):
        self.assertIn("texto_distinto", reglas('<a href="https://x.example">www.correos.es</a>'))


class Mensajes(unittest.TestCase):
    def test_adjunto_doble_extension(self):
        c = ('From: a@b.example\nSubject: Factura\nMIME-Version: 1.0\n'
             'Content-Type: application/octet-stream\n'
             'Content-Disposition: attachment; filename="factura.pdf.exe"\n\nx')
        self.assertIn("adjunto", reglas(c))

    def test_caso_de_clase_factura(self):
        """Caso de la clase de CTI: antes daba 10 (bajo) y se escapaba."""
        r = analizar("From: avisos@mensajeria-rapida-avisos.example\n"
                     "Subject: Factura pendiente de su envio 48213\n\n"
                     "http://portal-clientes.example/factura")
        self.assertEqual((r["puntos"], r["nivel"]), (40, "medio"))

    def test_enlace_del_mismo_dominio_no_suma(self):
        self.assertNotIn("otro_dominio", reglas(
            "From: a@tienda.example\nSubject: Hola\n\nhttps://www.tienda.example/x"))

    def test_tildes_y_mayusculas(self):
        self.assertIn("credenciales", reglas("CONFIRMA TU CONTRASEÑA"))

    def test_sin_falsas_alarmas(self):
        self.assertEqual(reglas("El premio de la rifa lo recoge Ana"), set())
        self.assertIn("premio", reglas("Has ganado. Reclama tu premio"))
        self.assertEqual(reglas("https://www.google.co.uk/"), set())

    def test_vacio(self):
        with self.assertRaises(ValueError):
            analizar("   ")


class Web(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_escapa_html_y_desactiva_enlaces(self):
        html = self.c.post("/", data={"entrada": "<script>alert(1)</script> http://192.0.2.1/a"}).text
        self.assertNotIn("<script>alert", html)
        self.assertIn("hxxp://192[.]0[.]2[.]1/a", html)

    def test_destino_real(self):
        d = analizar("https://google.com@malo.example/x https://192.0.2.1/a")["destinos"]
        self.assertEqual([x["dominio"] for x in d], ["malo[.]example", "192[.]0[.]2[.]1"])

    def test_descargar_informe(self):
        r = self.c.post("/informe", data={"entrada": "Urgente: http://192.0.2.1/a"})
        self.assertIn("attachment", r.headers["Content-Disposition"])
        self.assertIn("Riesgo: MEDIO", r.text)
        self.assertNotIn("http://", r.text)
        self.assertEqual(self.c.post("/informe", data={}).status_code, 400)

    def test_vacio_y_ejemplo(self):
        self.assertIn("Pega un correo", self.c.post("/", data={"entrada": ""}).text)
        self.assertIn("Laura", self.c.get("/?ejemplo=3_legitimo").text)


if __name__ == "__main__":
    unittest.main()
