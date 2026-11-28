#!/usr/bin/env python3
"""Pruebas unitarias para tools/benchmark/medir_clases.py (sin APIs ni red)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DIR_BENCHMARK = Path(__file__).resolve().parent
if str(DIR_BENCHMARK) not in sys.path:
    sys.path.insert(0, str(DIR_BENCHMARK))

import medir_clases  # noqa: E402


class TestLecturaTemas(unittest.TestCase):
    def test_leer_temas_de_archivo_ignora_vacias_y_comentarios(self):
        contenido = (
            "# Lista de prueba\n"
            "\n"
            "  Fracciones equivalentes  \n"
            "# otro comentario\n"
            "La célula eucariota y procariota\n"
            "   \n"
            "El Tahuantinsuyo en 2.º de secundaria\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "temas.txt"
            ruta.write_text(contenido, encoding="utf-8")
            temas = medir_clases.leer_temas_de_archivo(ruta)

        self.assertEqual(
            temas,
            [
                "Fracciones equivalentes",
                "La célula eucariota y procariota",
                "El Tahuantinsuyo en 2.º de secundaria",
            ],
        )

    def test_leer_temas_de_archivo_admite_utf8_con_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "temas_bom.txt"
            ruta.write_text("Ecuaciones de primer grado\nGeografía del Perú\n", encoding="utf-8-sig")
            temas = medir_clases.leer_temas_de_archivo(ruta)

        self.assertEqual(temas, ["Ecuaciones de primer grado", "Geografía del Perú"])

    def test_leer_temas_archivo_inexistente_falla(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "no-existe.txt"
            with self.assertRaises(FileNotFoundError):
                medir_clases.leer_temas_de_archivo(ruta)

    def test_leer_temas_archivo_vacio_o_solo_comentarios_falla(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "vacio.txt"
            ruta.write_text("# solo comentario\n\n   \n", encoding="utf-8")
            with self.assertRaises(ValueError):
                medir_clases.leer_temas_de_archivo(ruta)

    def test_resolver_temas_por_defecto_conserva_los_tres_temas(self):
        temas = medir_clases.resolver_temas([], None)
        self.assertEqual(len(temas), 3)
        self.assertEqual(temas, medir_clases.TEMAS_POR_DEFECTO)
        self.assertEqual(
            temas,
            [
                "Fracciones para 6.º de primaria",
                "La fotosíntesis explicada para secundaria",
                "La independencia del Perú",
            ],
        )

    def test_resolver_temas_posicionales(self):
        temas = medir_clases.resolver_temas(["Tema 1", "  Tema 2  "], None)
        self.assertEqual(temas, ["Tema 1", "Tema 2"])

    def test_resolver_temas_desde_archivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "temas.txt"
            ruta.write_text("Tema A\nTema B\n", encoding="utf-8")
            temas = medir_clases.resolver_temas([], ruta)
        self.assertEqual(temas, ["Tema A", "Tema B"])

    def test_resolver_temas_rechaza_archivo_y_posicionales_juntos(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "temas.txt"
            ruta.write_text("Tema A\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                medir_clases.resolver_temas(["Tema B"], ruta)


class TestCalculoCostos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ruta_precios = DIR_BENCHMARK / "precios.json"
        cls.precios_raw = json.loads(cls.ruta_precios.read_text(encoding="utf-8"))
        cls.precios = medir_clases.cargar_precios(cls.ruta_precios)

    def test_precios_json_tiene_modelos_fuentes_y_fechas(self):
        esperados = {
            "gemini-4-hydrogen": (1.50, 7.50),
            "gemini-4-carbon": (4.00, 20.00),
            "gemini-3.8-flash": (0.75, 3.75),
            "gemini-3.5-flash-lite": (0.30, 2.50),
        }
        modelos = self.precios_raw["modelos"]
        for nombre, (entrada, salida) in esperados.items():
            self.assertIn(nombre, modelos)
            self.assertEqual(modelos[nombre]["entrada_usd_por_millon"], entrada)
            self.assertEqual(modelos[nombre]["salida_usd_por_millon"], salida)
            self.assertTrue(modelos[nombre].get("fuente"))
            self.assertTrue(modelos[nombre].get("fecha_consulta"))

    def test_calcular_costo_distingue_entrada_y_salida(self):
        # 100k entrada + 20k salida en gemini-4-hydrogen (1.50 / 7.50):
        # 0.1 * 1.50 + 0.02 * 7.50 = 0.15 + 0.15 = 0.30
        costo_h = medir_clases.calcular_costo_modelo(
            "gemini-4-hydrogen", 100_000, 20_000, self.precios
        )
        self.assertEqual(costo_h, 0.3)

        # Invertir entrada y salida debe cambiar el costo significativamente:
        # 20k entrada + 100k salida -> 0.02 * 1.50 + 0.1 * 7.50 = 0.03 + 0.75 = 0.78
        costo_h_inv = medir_clases.calcular_costo_modelo(
            "gemini-4-hydrogen", 20_000, 100_000, self.precios
        )
        self.assertEqual(costo_h_inv, 0.78)
        self.assertNotEqual(costo_h, costo_h_inv)

    def test_calcular_costo_todos_los_modelos_definidos(self):
        # 500k entrada + 50k salida
        # Carbon: 0.5*4.00 + 0.05*20.00 = 2.00 + 1.00 = 3.00
        self.assertEqual(
            medir_clases.calcular_costo_modelo("gemini-4-carbon", 500_000, 50_000, self.precios),
            3.0,
        )
        # 3.8 Flash: 0.5*0.75 + 0.05*3.75 = 0.375 + 0.1875 = 0.5625
        self.assertEqual(
            medir_clases.calcular_costo_modelo("gemini-3.8-flash", 500_000, 50_000, self.precios),
            0.5625,
        )
        # 3.5 Flash-Lite: 0.5*0.30 + 0.05*2.50 = 0.15 + 0.125 = 0.275
        self.assertEqual(
            medir_clases.calcular_costo_modelo(
                "gemini-3.5-flash-lite", 500_000, 50_000, self.precios
            ),
            0.275,
        )

    def test_buscar_tarifa_acepta_prefijos_de_proveedor(self):
        self.assertEqual(
            medir_clases.calcular_costo_modelo(
                "google/gemini-4-hydrogen", 1_000_000, 0, self.precios
            ),
            1.5,
        )
        self.assertEqual(
            medir_clases.calcular_costo_modelo(
                "gemini:gemini-3.8-flash", 0, 1_000_000, self.precios
            ),
            3.75,
        )
        self.assertEqual(
            medir_clases.calcular_costo_modelo(
                "models/gemini-3.5-flash-lite", 1_000_000, 1_000_000, self.precios
            ),
            2.8,
        )

    def test_modelo_desconocido_no_se_presenta_como_cero(self):
        costo = medir_clases.calcular_costo_modelo(
            "modelo-desconocido-xyz", 100_000, 50_000, self.precios
        )
        self.assertIsNone(costo)
        self.assertEqual(medir_clases.formatear_costo_usd(costo), "")

    def test_precio_nulo_en_json_es_desconocido(self):
        tabla = {
            "modelos": {
                "gemini-sin-precio": {
                    "entrada_usd_por_millon": None,
                    "salida_usd_por_millon": None,
                }
            }
        }
        self.assertIsNone(
            medir_clases.calcular_costo_modelo("gemini-sin-precio", 10_000, 5_000, tabla)
        )

    def test_tokens_negativos_lanzan_error(self):
        with self.assertRaises(ValueError):
            medir_clases.calcular_costo_modelo("gemini-4-hydrogen", -1, 100, self.precios)
        with self.assertRaises(ValueError):
            medir_clases.calcular_costo_modelo("gemini-4-hydrogen", 100, -5, self.precios)

    def test_diferencia_y_costo_con_multiples_modelos(self):
        antes = {
            "google/gemini-3.8-flash": {
                "unidad": "token",
                "peticiones": 2,
                "entrada": 10_000,
                "salida": 2_000,
                "cantidad": 0,
            }
        }
        despues = {
            "google/gemini-3.8-flash": {
                "unidad": "token",
                "peticiones": 6,
                "entrada": 110_000,
                "salida": 22_000,
                "cantidad": 0,
            },
            "gemini-3.5-flash-lite": {
                "unidad": "token",
                "peticiones": 3,
                "entrada": 200_000,
                "salida": 10_000,
                "cantidad": 0,
            },
        }
        uso = medir_clases.diferencia_de_uso(antes, despues)
        self.assertEqual(uso["peticiones"], 7)
        self.assertEqual(uso["entrada"], 300_000)
        self.assertEqual(uso["salida"], 30_000)

        # 3.8 flash delta: 100k in * 0.75 + 20k out * 3.75 = 0.075 + 0.075 = 0.15
        # 3.5 flash-lite delta: 200k in * 0.30 + 10k out * 2.50 = 0.06 + 0.025 = 0.085
        # Total = 0.235
        costo = medir_clases.calcular_costo_uso(uso, self.precios)
        self.assertEqual(costo, 0.235)
        self.assertEqual(medir_clases.formatear_costo_usd(costo), "0.235000")

    def test_costo_uso_vacio_o_incompleto_devuelve_none(self):
        # Sin uso registrado
        uso_vacio = medir_clases.diferencia_de_uso({}, {})
        self.assertIsNone(medir_clases.calcular_costo_uso(uso_vacio, self.precios))

        # Peticiones > 0 pero sin tokens medidos (0/0)
        uso_sin_tokens = {
            "peticiones": 2,
            "entrada": 0,
            "salida": 0,
            "por_modelo": {
                "gemini-4-hydrogen": {
                    "unidad": "token",
                    "peticiones": 2,
                    "entrada": 0,
                    "salida": 0,
                    "cantidad": 0,
                }
            },
        }
        self.assertIsNone(medir_clases.calcular_costo_uso(uso_sin_tokens, self.precios))

        # Mezcla de modelo conocido + desconocido
        uso_parcial = {
            "peticiones": 2,
            "entrada": 20_000,
            "salida": 2_000,
            "por_modelo": {
                "gemini-4-hydrogen": {
                    "unidad": "token",
                    "peticiones": 1,
                    "entrada": 10_000,
                    "salida": 1_000,
                    "cantidad": 0,
                },
                "modelo-sin-tarifa": {
                    "unidad": "token",
                    "peticiones": 1,
                    "entrada": 10_000,
                    "salida": 1_000,
                    "cantidad": 0,
                },
            },
        }
        self.assertIsNone(medir_clases.calcular_costo_uso(uso_parcial, self.precios))

        # Unidad distinta de token (p. ej. imagen)
        uso_imagen = {
            "peticiones": 1,
            "entrada": 0,
            "salida": 0,
            "por_modelo": {
                "imagen-3": {
                    "unidad": "image",
                    "peticiones": 1,
                    "entrada": 0,
                    "salida": 0,
                    "cantidad": 1,
                }
            },
        }
        self.assertIsNone(medir_clases.calcular_costo_uso(uso_imagen, self.precios))


class TestCLIYColumnas(unittest.TestCase):
    def test_columna_costo_usd_presente(self):
        self.assertIn("costo_usd", medir_clases.COLUMNAS)

    def test_parser_admite_temas_y_precios_sin_colision(self):
        parser = medir_clases.crear_parser()
        args_archivo = parser.parse_args(["--temas", "mis_temas.txt", "--etiqueta", "prueba"])
        self.assertEqual(args_archivo.archivo_temas, "mis_temas.txt")
        self.assertEqual(args_archivo.temas, [])
        self.assertEqual(args_archivo.etiqueta, "prueba")

        args_pos = parser.parse_args(["Tema 1", "Tema 2"])
        self.assertIsNone(args_pos.archivo_temas)
        self.assertEqual(args_pos.temas, ["Tema 1", "Tema 2"])

    def test_cli_help_funciona_sin_servidor(self):
        proc = subprocess.run(
            [sys.executable, str(DIR_BENCHMARK / "medir_clases.py"), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("--temas", proc.stdout)
        self.assertIn("--precios", proc.stdout)


if __name__ == "__main__":
    unittest.main()
