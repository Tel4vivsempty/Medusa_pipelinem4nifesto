import unittest
import tempfile
import hashlib
from pathlib import Path
from manifesto import verificar

class TestManifesto(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archivo = self.root / "prueba.txt"
        self.archivo.write_bytes(b"evidencia sintetica")
        self.hash = hashlib.sha256(
            self.archivo.read_bytes()
        ).hexdigest()
        self.m = self.root / "MANIFEST.sha256"
        self.m.write_text(f"{self.hash}  prueba.txt\n")

    def test_integridad(self):
        self.assertEqual(verificar(self.m)["integridad"], "OK")

    def test_alteracion(self):
        self.archivo.write_bytes(b"alterado")
        self.assertEqual(verificar(self.m)["integridad"], "FALLIDA")

    def test_archivo_ausente(self):
        self.archivo.unlink()
        self.assertEqual(verificar(self.m)["aprobados"], 0)

    def test_ruta_externa(self):
        self.m.write_text(f"{self.hash}  ../externo.txt\n")
        with self.assertRaises(ValueError):
            verificar(self.m)

    def test_duplicado(self):
        self.m.write_text(self.m.read_text() * 2)
        with self.assertRaises(ValueError):
            verificar(self.m)

    def test_vacio(self):
        self.m.write_text("")
        with self.assertRaises(ValueError):
            verificar(self.m)

    def test_formato(self):
        self.m.write_text("manifiesto invalido")
        with self.assertRaises(ValueError):
            verificar(self.m)

    def test_politica(self):
        r = verificar(self.m)
        self.assertFalse(r["publicacion"])
        self.assertFalse(r["accion_automatica"])
        self.assertTrue(r["revision_humana"])

if __name__ == "__main__":
    unittest.main()
