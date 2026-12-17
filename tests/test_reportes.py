"""La pagina de Reportes debe abrir con datos para exportar y declarar lo que necesita."""
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


class ReportesTests(unittest.TestCase):
    def test_openpyxl_esta_en_los_requisitos_de_la_app(self):
        self.assertIn("openpyxl", (RAIZ / "requirements.txt").read_text(encoding="utf-8"))

    def test_abre_con_el_ultimo_mes_listo_para_exportar(self):
        codigo = (
            "import sys; sys.path.insert(0, '.')\n"
            "from streamlit.testing.v1 import AppTest\n"
            "at = AppTest.from_file('pages/reportes.py', default_timeout=180).run()\n"
            "assert not at.exception, at.exception[0].value\n"
            "ini, fin = at.select_slider[0].value\n"
            "assert ini == fin, (ini, fin)\n"
            "txt = ' '.join(m.value for m in at.markdown)\n"
            "assert 'registros** listos' in txt and '**0 registros**' not in txt\n"
            "print('OK')\n"
        )
        r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, capture_output=True, text=True, timeout=240)
        self.assertIn("OK", r.stdout, msg=r.stderr[-800:])


if __name__ == "__main__":
    unittest.main()
