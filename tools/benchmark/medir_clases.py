#!/usr/bin/env python3
"""
medir_clases.py — Mide la generación de clases en OpenMAIC.

Para cada tema:
  1. Pide a OpenMAIC que genere la clase (POST /api/generate-classroom).
  2. Va mostrando el progreso hasta que termina.
  3. Mide el tiempo total, cuántos tokens / peticiones consumió
     (diferencia de /api/usage antes y después) y estima el costo en USD
     usando `precios.json`.
  4. Guarda una fila en un CSV, con columnas vacías para tus notas manuales.

Uso (con `pnpm dev` corriendo en otra terminal):
  python3 medir_clases.py                           # los 3 temas de prueba
  python3 medir_clases.py "Tema 1" "Tema 2"         # tus propios temas
  python3 medir_clases.py --temas temas.txt         # un tema por línea
  python3 medir_clases.py --etiqueta "Hydrogen"

Solo usa la librería estándar de Python. No necesita instalar nada.
"""

import argparse
import csv
import http.cookiejar
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Optional

TEMAS_POR_DEFECTO = [
    "Fracciones para 6.º de primaria",
    "La fotosíntesis explicada para secundaria",
    "La independencia del Perú",
]

RUTA_PRECIOS_POR_DEFECTO = Path(__file__).resolve().parent / "precios.json"

COLUMNAS = [
    "fecha", "configuracion", "tema", "estado", "segundos", "minutos",
    "segundos_esperando_cuota", "minutos_activos", "reintentos", "escenas",
    "peticiones_ia", "tokens_entrada", "tokens_salida", "tokens_total",
    "costo_usd", "detalle_por_modelo", "url", "error",
    # Para llenar a mano después de ver la clase:
    "nota_diapositivas_1a5", "nota_examen_1a5", "nota_espanol_1a5",
    "errores_de_contenido", "comentarios",
]


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------

def leer_env(ruta: Path) -> dict:
    """Lee un archivo .env sencillo (CLAVE=valor), ignorando comentarios."""
    valores = {}
    if not ruta.exists():
        return valores
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        valores[clave.strip()] = valor.strip().strip('"').strip("'")
    return valores


def modelo_configurado(ruta_yml: Path) -> str:
    """Saca el modelo del slot `llm:` de openmaic.yml (sin librerías YAML)."""
    if not ruta_yml.exists():
        return "desconocido"
    lineas = ruta_yml.read_text(encoding="utf-8").splitlines()
    for i, linea in enumerate(lineas):
        m = re.match(r"^\s*llm:\s*([^\s#]*)", linea)
        if not m:
            continue
        if m.group(1):
            return m.group(1)
        for siguiente in lineas[i + 1:i + 4]:  # forma objeto: llm: / model: ...
            m2 = re.match(r"^\s*model:\s*([^\s#]+)", siguiente)
            if m2:
                return m2.group(1)
    return "desconocido"


def leer_temas_de_archivo(ruta: Path) -> list[str]:
    """Lee un archivo de texto con un tema por línea.

    Ignora líneas vacías y líneas de comentario que empiezan con `#`.
    """
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo de temas: {ruta}")

    temas = []
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        texto = linea.strip()
        if not texto or texto.startswith("#"):
            continue
        temas.append(texto)

    if not temas:
        raise ValueError(f"El archivo de temas no contiene temas válidos: {ruta}")
    return temas


def resolver_temas(
    temas_posicionales: list[str],
    ruta_temas: Optional[Path] = None,
) -> list[str]:
    """Resuelve la lista final de temas entre `--temas`, posicionales o defecto."""
    posicionales = [t.strip() for t in temas_posicionales if t and t.strip()]
    if ruta_temas is not None and posicionales:
        raise ValueError("No uses --temas y temas posicionales al mismo tiempo.")
    if ruta_temas is not None:
        return leer_temas_de_archivo(ruta_temas)
    if posicionales:
        return posicionales
    return list(TEMAS_POR_DEFECTO)


def _es_numero_valido(valor) -> bool:
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def cargar_precios(ruta: Path) -> dict[str, dict[str, float]]:
    """Carga la tabla de precios por modelo (USD por millón de tokens)."""
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo de precios: {ruta}")

    datos = json.loads(ruta.read_text(encoding="utf-8"))
    modelos_raw = datos.get("modelos")
    if not isinstance(modelos_raw, dict):
        raise ValueError(f"Formato inválido en {ruta}: falta el objeto 'modelos'.")

    precios: dict[str, dict[str, float]] = {}
    for nombre, info in modelos_raw.items():
        if not isinstance(nombre, str) or not isinstance(info, dict):
            continue
        entrada = info.get("entrada_usd_por_millon")
        salida = info.get("salida_usd_por_millon")
        if not (_es_numero_valido(entrada) and _es_numero_valido(salida)):
            continue
        if entrada < 0 or salida < 0:
            raise ValueError(f"Precio negativo inválido para el modelo '{nombre}'.")
        precios[nombre.strip().lower()] = {
            "entrada_usd_por_millon": float(entrada),
            "salida_usd_por_millon": float(salida),
        }
    return precios


def buscar_tarifa_modelo(modelo: str, precios: dict) -> Optional[dict[str, float]]:
    """Busca la tarifa de un modelo por nombre exacto o quitando prefijo de proveedor."""
    if not modelo or not isinstance(modelo, str) or not isinstance(precios, dict):
        return None

    tabla_raw = precios.get("modelos") if isinstance(precios.get("modelos"), dict) else precios
    tabla = {
        k.strip().lower(): v
        for k, v in tabla_raw.items()
        if isinstance(k, str) and isinstance(v, dict)
    }

    clave = modelo.strip().lower()
    candidatos = [clave]
    if "/" in clave or ":" in clave:
        sin_prefijo = re.split(r"[/:]", clave)[-1].strip()
        if sin_prefijo and sin_prefijo not in candidatos:
            candidatos.append(sin_prefijo)

    for candidato in candidatos:
        tarifa = tabla.get(candidato)
        if not tarifa:
            continue
        entrada = tarifa.get("entrada_usd_por_millon")
        salida = tarifa.get("salida_usd_por_millon")
        if _es_numero_valido(entrada) and _es_numero_valido(salida) and entrada >= 0 and salida >= 0:
            return {
                "entrada_usd_por_millon": float(entrada),
                "salida_usd_por_millon": float(salida),
            }
    return None


def calcular_costo_modelo(
    modelo: str,
    tokens_entrada: int,
    tokens_salida: int,
    precios: dict,
) -> Optional[float]:
    """Calcula el costo estimado en USD para un modelo y sus tokens de entrada/salida.

    Devuelve `None` si el modelo no tiene tarifa conocida.
    """
    if not (_es_numero_valido(tokens_entrada) and _es_numero_valido(tokens_salida)):
        raise ValueError("Los tokens de entrada y salida deben ser valores numéricos.")
    if tokens_entrada < 0 or tokens_salida < 0:
        raise ValueError("Los tokens de entrada y salida no pueden ser negativos.")

    tarifa = buscar_tarifa_modelo(modelo, precios)
    if tarifa is None:
        return None

    costo = (
        tokens_entrada * tarifa["entrada_usd_por_millon"]
        + tokens_salida * tarifa["salida_usd_por_millon"]
    ) / 1_000_000
    return round(costo, 6)


def calcular_costo_uso(
    uso: dict,
    precios: dict,
    modelo_respaldo: Optional[str] = None,
) -> Optional[float]:
    """Calcula el costo total estimado en USD a partir de `diferencia_de_uso`.

    Devuelve `None` si el costo no puede determinarse con certeza (modelo sin
    tarifa, unidad distinta de token, uso sin mediciones o peticiones con 0
    tokens reportados), para no presentar costos desconocidos como cero.
    """
    if not isinstance(uso, dict):
        return None

    por_modelo = uso.get("por_modelo")
    if isinstance(por_modelo, dict):
        if not por_modelo:
            return None

        total = 0.0
        for modelo, datos in por_modelo.items():
            if not isinstance(datos, dict):
                return None
            if datos.get("unidad", "token") != "token":
                return None
            entrada = datos.get("entrada", 0)
            salida = datos.get("salida", 0)
            peticiones = datos.get("peticiones", 0)
            if peticiones > 0 and entrada == 0 and salida == 0:
                return None
            tarifa = buscar_tarifa_modelo(modelo, precios)
            if tarifa is None:
                return None
            if not (_es_numero_valido(entrada) and _es_numero_valido(salida)):
                raise ValueError("Los tokens de entrada y salida deben ser valores numéricos.")
            if entrada < 0 or salida < 0:
                raise ValueError("Los tokens de entrada y salida no pueden ser negativos.")
            total += (
                entrada * tarifa["entrada_usd_por_millon"]
                + salida * tarifa["salida_usd_por_millon"]
            ) / 1_000_000
        return round(total, 6)

    entrada = uso.get("entrada", 0)
    salida = uso.get("salida", 0)
    if modelo_respaldo and (entrada > 0 or salida > 0):
        return calcular_costo_modelo(modelo_respaldo, entrada, salida, precios)
    return None


def formatear_costo_usd(costo: Optional[float]) -> str:
    """Formatea el costo para el CSV; devuelve cadena vacía si es desconocido."""
    if costo is None:
        return ""
    return f"{costo:.6f}"


class Cliente:
    """Cliente HTTP con cookies (OpenMAIC identifica al dueño por cookie)."""

    def __init__(self, base: str):
        self.base = base.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )

    def pedir(self, metodo: str, ruta: str, cuerpo=None, timeout=60):
        url = ruta if ruta.startswith("http") else self.base + ruta
        datos = None
        cabeceras = {"Accept": "application/json"}
        if cuerpo is not None:
            datos = json.dumps(cuerpo).encode("utf-8")
            cabeceras["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=datos, method=metodo, headers=cabeceras)
        try:
            with self.opener.open(req, timeout=timeout) as resp:
                texto = resp.read().decode("utf-8")
                return resp.status, (json.loads(texto) if texto else {})
        except urllib.error.HTTPError as e:
            texto = e.read().decode("utf-8", errors="replace")
            try:
                return e.code, json.loads(texto)
            except json.JSONDecodeError:
                return e.code, {"error": texto[:300]}


def foto_de_uso(cliente: Cliente) -> dict:
    """Totales acumulados por modelo según /api/usage."""
    estado, datos = cliente.pedir("GET", "/api/usage")
    if estado != 200 or not datos.get("success"):
        return {}
    foto = {}
    for b in datos.get("byModel", []):
        foto[b["key"]] = {
            "unidad": b.get("unit", "token"),
            "peticiones": b.get("requests", 0),
            "entrada": b.get("inputTokens", 0),
            "salida": b.get("outputTokens", 0),
            "cantidad": b.get("quantity", 0),
        }
    return foto


def diferencia_de_uso(antes: dict, despues: dict) -> dict:
    total = {"peticiones": 0, "entrada": 0, "salida": 0, "detalle": [], "por_modelo": {}}
    for modelo, d in despues.items():
        a = antes.get(modelo, {"peticiones": 0, "entrada": 0, "salida": 0, "cantidad": 0})
        dp = d["peticiones"] - a["peticiones"]
        if dp <= 0:
            continue
        de = d["entrada"] - a["entrada"]
        ds = d["salida"] - a["salida"]
        dc = d["cantidad"] - a["cantidad"]
        unidad = d.get("unidad", "token")
        total["peticiones"] += dp
        total["entrada"] += de
        total["salida"] += ds
        total["por_modelo"][modelo] = {
            "unidad": unidad,
            "peticiones": dp,
            "entrada": de,
            "salida": ds,
            "cantidad": dc,
        }
        if unidad == "token":
            total["detalle"].append(f"{modelo}: {dp} pet, {de + ds} tok")
        else:
            total["detalle"].append(f"{modelo}: {dp} pet, {dc} {unidad}")
    return total


def mmss(segundos: float) -> str:
    s = int(segundos)
    return f"{s // 60:02d}:{s % 60:02d}"


# --------------------------------------------------------------------------
# Lógica principal
# --------------------------------------------------------------------------

def segundos_sugeridos(error: str) -> float:
    """Lee el 'Please retry in 51.8s' que manda Google; si no hay, 65 s."""
    m = re.search(r"retry in ([0-9.]+)s", error or "")
    return float(m.group(1)) + 5 if m else 65.0


def generar_una(cliente: Cliente, tema: str, limite_min: int, max_reintentos: int) -> dict:
    """Genera una clase y devuelve el resultado medido.

    Si la generación se pausa por un error (cuota, demanda alta…), espera lo
    que pide Google y la reanuda desde el mismo paso, hasta `max_reintentos`.
    """
    resultado = {"tema": tema, "estado": "error", "segundos": 0, "escenas": "",
                 "url": "", "error": "", "espera": 0.0, "reintentos": 0}

    inicio = time.monotonic()
    estado, datos = cliente.pedir("POST", "/api/generate-classroom", {"requirement": tema})
    if estado != 202 or not datos.get("success"):
        resultado["error"] = f"HTTP {estado}: {datos.get('error') or datos}"
        return resultado

    run_id = datos.get("runId") or datos.get("jobId")
    poll_url = datos.get("pollUrl") or f"/api/generate-classroom/{run_id}"
    espera = max(2, int(datos.get("pollIntervalMs", 5000)) / 1000)
    ultimo_mensaje = ""

    while True:
        transcurrido = time.monotonic() - inicio
        if transcurrido > limite_min * 60:
            resultado["error"] = f"Se superó el límite de {limite_min} min"
            resultado["estado"] = "tiempo_agotado"
            break

        time.sleep(espera)
        estado, datos = cliente.pedir("GET", poll_url)
        if estado != 200:
            print(f"   [{mmss(transcurrido)}] aviso: HTTP {estado}, reintento…")
            continue

        paso = datos.get("step", "?")
        progreso = datos.get("progress", 0)
        hechas = datos.get("scenesGenerated", 0)
        totales = datos.get("totalScenes", "?")
        mensaje = f"{paso} · {progreso}% · escenas {hechas}/{totales}"
        if mensaje != ultimo_mensaje:
            print(f"   [{mmss(time.monotonic() - inicio)}] {mensaje}")
            ultimo_mensaje = mensaje

        if not datos.get("done"):
            continue

        # Pausada por un error: esperar y reanudar desde el mismo paso.
        if (datos.get("status") == "failed" and datos.get("retryable")
                and resultado["reintentos"] < max_reintentos):
            error = datos.get("error", "")
            pausa = segundos_sugeridos(error)
            corto = error.split(". ")[0][:110]
            resultado["reintentos"] += 1
            print(f"   ⏸ {corto}")
            print(f"   ⏳ Esperando {pausa:.0f}s y reanudando "
                  f"(reintento {resultado['reintentos']}/{max_reintentos})…")
            time.sleep(pausa)
            resultado["espera"] += pausa
            cmd = f"bench-{run_id}-{resultado['reintentos']}"[:128]
            est, d = cliente.pedir("POST", f"/api/generation-runs/{run_id}/retry",
                                   {"commandId": cmd})
            if est >= 400:
                print(f"   ! No se pudo reanudar (HTTP {est}): {d.get('error', d)}")
                resultado["estado"] = "failed"
                resultado["error"] = error
                break
            ultimo_mensaje = ""
            continue

        resultado["estado"] = datos.get("status", "?")
        resultado["escenas"] = hechas
        if datos.get("result"):
            resultado["url"] = datos["result"].get("url", "")
            if datos["result"].get("warning"):
                resultado["error"] = "Aviso: " + datos["result"]["warning"]
        if datos.get("error"):
            resultado["error"] = datos["error"]
        break

    resultado["segundos"] = round(time.monotonic() - inicio, 1)
    return resultado


def crear_parser() -> argparse.ArgumentParser:
    dir_script = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description="Mide la generación de clases en OpenMAIC.")
    p.add_argument("temas", nargs="*", help="Temas a generar (por defecto, 3 de prueba)")
    p.add_argument(
        "--temas",
        dest="archivo_temas",
        metavar="ARCHIVO",
        default=None,
        help="Archivo de texto con un tema por línea (ignora líneas vacías y # comentarios)",
    )
    p.add_argument(
        "--precios",
        default=str(RUTA_PRECIOS_POR_DEFECTO),
        help="Archivo JSON con precios por modelo en USD por millón de tokens",
    )
    p.add_argument("--url", default="http://localhost:3000")
    p.add_argument("--repo", default=str(Path.home() / "ClassProject" / "OpenMAIC"),
                   help="Carpeta de OpenMAIC (para leer .env.local y openmaic.yml)")
    p.add_argument("--etiqueta", default=None,
                   help='Nombre de esta prueba, p. ej. "Hydrogen gratis". '
                        "Por defecto: el modelo de openmaic.yml")
    p.add_argument("--csv", default=str(dir_script / "resultados.csv"))
    p.add_argument("--limite-min", type=int, default=30,
                   help="Minutos máximos por clase antes de rendirse")
    p.add_argument("--reintentos", type=int, default=8,
                   help="Veces que reanuda una clase pausada por cuota/demanda")
    p.add_argument("--pausa-entre", type=int, default=60,
                   help="Segundos de descanso entre una clase y la siguiente")
    return p


def main():
    p = crear_parser()
    args = p.parse_args()

    try:
        ruta_temas = Path(args.archivo_temas).expanduser() if args.archivo_temas else None
        temas = resolver_temas(args.temas, ruta_temas)
    except (FileNotFoundError, ValueError) as e:
        sys.exit(f"✗ Error en los temas: {e}")

    try:
        precios = cargar_precios(Path(args.precios).expanduser())
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        sys.exit(f"✗ Error al cargar precios: {e}")

    repo = Path(args.repo).expanduser()
    env = leer_env(repo / ".env.local")
    etiqueta = args.etiqueta or modelo_configurado(repo / "openmaic.yml")

    cliente = Cliente(args.url)

    # 1. ¿Está vivo el servidor?
    try:
        estado, _ = cliente.pedir("GET", "/api/health", timeout=10)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"✗ No puedo conectar con {args.url} ({e}). ¿Está corriendo `pnpm dev`?")
    if estado != 200:
        sys.exit(f"✗ /api/health respondió {estado}. Revisa la terminal de `pnpm dev`.")

    # 2. Si hay contraseña (ACCESS_CODE), iniciar sesión.
    if env.get("ACCESS_CODE"):
        estado, datos = cliente.pedir("POST", "/api/access-code/verify",
                                      {"code": env["ACCESS_CODE"]})
        if estado != 200:
            sys.exit(f"✗ El ACCESS_CODE de .env.local fue rechazado (HTTP {estado}).")

    if env.get("OWNER_SINGLE_USER", "").lower() not in ("true", "1"):
        print("⚠ OWNER_SINGLE_USER no está activado: las clases que genere este script\n"
              "  NO aparecerán en tu navegador (serán de otro 'dueño'). Ver instrucciones.\n")

    print(f"Configuración: {etiqueta}")
    print(f"Temas: {len(temas)}  ·  Resultados → {args.csv}\n")

    ruta_csv = Path(args.csv)
    if ruta_csv.exists():
        with ruta_csv.open(encoding="utf-8") as f:
            cabecera = f.readline().strip().split(",")
        if cabecera != COLUMNAS:
            respaldo = ruta_csv.with_suffix(".viejo.csv")
            ruta_csv.rename(respaldo)
            print(f"(El CSV tenía otro formato; lo guardé como {respaldo.name})\n")
    nuevo = not ruta_csv.exists()
    resumen = []

    with ruta_csv.open("a", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS)
        if nuevo:
            escritor.writeheader()

        for i, tema in enumerate(temas, 1):
            print(f"[{i}/{len(temas)}] {tema}")
            antes = foto_de_uso(cliente)
            try:
                r = generar_una(cliente, tema, args.limite_min, args.reintentos)
            except KeyboardInterrupt:
                print("\nInterrumpido. Las filas ya guardadas siguen en el CSV.")
                break
            time.sleep(2)  # que el registro de uso termine de escribirse
            uso = diferencia_de_uso(antes, foto_de_uso(cliente))
            costo = calcular_costo_uso(uso, precios)

            fila = {
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "configuracion": etiqueta,
                "tema": tema,
                "estado": r["estado"],
                "segundos": r["segundos"],
                "minutos": round(r["segundos"] / 60, 2),
                "segundos_esperando_cuota": round(r["espera"], 1),
                "minutos_activos": round((r["segundos"] - r["espera"]) / 60, 2),
                "reintentos": r["reintentos"],
                "escenas": r["escenas"],
                "peticiones_ia": uso["peticiones"],
                "tokens_entrada": uso["entrada"],
                "tokens_salida": uso["salida"],
                "tokens_total": uso["entrada"] + uso["salida"],
                "costo_usd": formatear_costo_usd(costo),
                "detalle_por_modelo": " | ".join(uso["detalle"]),
                "url": r["url"],
                "error": r["error"],
            }
            escritor.writerow(fila)
            f.flush()
            resumen.append((fila, costo))

            icono = "✓" if r["estado"] == "succeeded" else "✗"
            texto_costo = f"${costo:.6f} USD" if costo is not None else "costo desconocido"
            print(f"   {icono} {r['estado']} en {mmss(r['segundos'])} · "
                  f"{fila['tokens_total']:,} tokens · {uso['peticiones']} peticiones · {texto_costo}")
            if r["url"]:
                print(f"   → {r['url']}")
            if r["reintentos"]:
                print(f"   (de eso, {mmss(r['espera'])} fue esperando cuota; "
                      f"{r['reintentos']} reintentos)")
            if r["error"]:
                print(f"   ! {r['error'][:300]}")
            print()
            if i < len(temas) and args.pausa_entre > 0:
                print(f"   Descanso de {args.pausa_entre}s para liberar cuota…\n")
                time.sleep(args.pausa_entre)

    # 3. Resumen final
    if resumen:
        ok = [(fila, c) for fila, c in resumen if fila["estado"] == "succeeded"]
        print("=" * 60)
        print(f"Resumen · {etiqueta}")
        print(f"  Clases exitosas: {len(ok)}/{len(resumen)}")
        if ok:
            prom_s = sum(fila["segundos"] for fila, _ in ok) / len(ok)
            prom_t = sum(fila["tokens_total"] for fila, _ in ok) / len(ok)
            prom_a = sum(fila["segundos"] - fila["segundos_esperando_cuota"] for fila, _ in ok) / len(ok)
            print(f"  Tiempo promedio: {mmss(prom_s)} (activo, sin esperas: {mmss(prom_a)})")
            print(f"  Tokens promedio: {prom_t:,.0f}")
            costos_ok = [c for _, c in ok if c is not None]
            if costos_ok:
                prom_c = sum(costos_ok) / len(costos_ok)
                total_c = sum(costos_ok)
                nota_cov = (
                    f" ({len(costos_ok)}/{len(ok)} con precio conocido)"
                    if len(costos_ok) < len(ok)
                    else ""
                )
                print(f"  Costo promedio:  ${prom_c:.6f} USD · total ${total_c:.6f} USD{nota_cov}")
            else:
                print("  Costo estimado:  desconocido (modelo sin tarifa o sin tokens medidos)")
        print(f"  CSV: {ruta_csv}")
        print("  Abre las URLs, mira cada clase y llena las columnas de notas.")


if __name__ == "__main__":
    main()
