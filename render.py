#!/usr/bin/env python3
"""Render del vídeo prim-vs-kruskal (1080×1920, 45 s, 30 fps).

Abre con los dos árboles creciendo a la vez sobre el centro de Morelia y
la pregunta gancho: Prim como mancha desde la Catedral, Kruskal uniendo
los tramos más baratos sueltos. Después: mismo cable total en km,
fragmento de código, tramos revisados por cada uno y tarjeta final.
Música: tema Reox Lab CC0, variante por MD5 del slug módulo 3 (orden
épica/ambiente/pulso) → «pulso» para este slug.

Uso en Magi: ``nice -n 10 python3 render.py``. Genera
prim-vs-kruskal-9x16-v100.mp4 y prim-vs-kruskal-portada.png.
"""

import hashlib
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw

import estilo
from estilo import (ALTO, ANCHO, BLANCO, CARBON, DORADO, FPS, GRIS,
                    VINO_CLARO, cabecera, fmt_km, fmt_numero, fuente,
                    mapa_base, recuadro_de, tarjeta_codigo, tarjeta_final,
                    texto_centrado, Proyeccion)
from modelo import cifras, medir

SLUG = "prim-vs-kruskal"
PANEL_X, PANEL_ANCHO, PANEL_ALTO = 48, 984, 545
PANEL_Y = (435, 1000)          # Prim arriba, Kruskal abajo
T_CARRERA = 16.0
T_TOTAL = 21.0
T_CODIGO = 27.0
T_REVISADOS = 34.0
T_RESUMEN = 42.0
CODIGO = [
    "# Prim: crece desde la Catedral",
    "costo, a, b = heapq.heappop(cola)",
    "",
    "# Kruskal: el tramo más barato del mapa",
    "for a, b, costo in sorted(tramos, key=costo):",
]


def ruta_musica():
    """Localiza el master WAV de la variante que toca a este slug.

    La variante se deriva del MD5 del slug módulo 3 (orden épica,
    ambiente, pulso), como manda la regla del tema musical.
    Devuelve: ruta al .wav normalizado en Magi o en el workspace.
    """
    variantes = ["epica", "ambiente", "pulso"]
    indice = int(hashlib.md5(SLUG.encode()).hexdigest(), 16) % 3
    nombre = f"reoxlab-tema-{variantes[indice]}-45s-norm.wav"
    for carpeta in (Path("/home/rixuko/musica-reoxlab"),
                    Path.home() / "workspace/reoxlab/musica"):
        if (carpeta / nombre).exists():
            print(f"música: {nombre}")
            return carpeta / nombre
    raise FileNotFoundError(nombre)


def lienzo_base(titulo_lineas):
    """Crea el lienzo con cabecera, título y marcos de panel.

    Parámetros: líneas del título principal.
    Devuelve: imagen RGB lista para pegar los paneles del mapa.
    """
    lienzo = Image.new("RGB", (ANCHO, ALTO), CARBON)
    cabecera(lienzo, "Simulado con Python · OpenStreetMap")
    dibujo = ImageDraw.Draw(lienzo)
    y = 282
    for linea in titulo_lineas:
        texto_centrado(dibujo, ANCHO // 2, y, linea,
                       fuente(54, "ExtraBold"), BLANCO)
        y += 68
    for py in PANEL_Y:
        dibujo.rounded_rectangle(
            [PANEL_X - 4, py - 4, PANEL_X + PANEL_ANCHO + 4,
             py + PANEL_ALTO + 4], radius=18, outline=(70, 70, 78), width=2)
    return lienzo


def etiqueta_panel(dibujo, py, nombre, tramos, km, terminado):
    """Dibuja nombre del algoritmo y contador de cable sobre un panel.

    Parámetros: dibujo, y del panel, nombre, tramos aceptados, km de
    cable acumulado y si el árbol ya está completo. No devuelve nada.
    """
    dibujo.rounded_rectangle([PANEL_X + 18, py + 16, PANEL_X + 430, py + 92],
                             radius=16, fill=(16, 16, 20))
    dibujo.text((PANEL_X + 38, py + 28), nombre,
                font=fuente(42, "ExtraBold"), fill=DORADO)
    texto = f"{fmt_numero(tramos)} tramos · {fmt_km(km)} km de cable"
    if terminado:
        texto += "  · ¡completo!"
    f = fuente(36, "Bold")
    caja = dibujo.textbbox((0, 0), texto, font=f)
    ancho = caja[2] - caja[0]
    x1 = PANEL_X + PANEL_ANCHO - 18 - ancho - 36
    dibujo.rounded_rectangle([x1, py + PANEL_ALTO - 84,
                              PANEL_X + PANEL_ANCHO - 18,
                              py + PANEL_ALTO - 16], radius=16,
                             fill=(16, 16, 20))
    dibujo.text((x1 + 18 - caja[0], py + PANEL_ALTO - 72 - caja[1]),
                texto, font=f, fill=BLANCO)


def main():
    """Mide, anima los 1 350 fotogramas y codifica el MP4 con la música."""
    medicion = medir()
    datos = cifras(medicion)
    nodos, aristas = medicion["nodos"], medicion["aristas"]
    res = {"prim": medicion["prim"], "kruskal": medicion["kruskal"]}
    total_tramos = len(res["prim"]["aceptadas"])
    km_acumulado = {
        clave: [0.0] + list(_acumular(res[clave]["aceptadas"]))
        for clave in res}

    recuadro = recuadro_de(nodos, list(nodos), margen_frac=0.04)
    proyeccion = Proyeccion(*recuadro, PANEL_ANCHO, PANEL_ALTO, margen=26)
    base = mapa_base(nodos, aristas, proyeccion, PANEL_ANCHO, PANEL_ALTO)
    capas = {clave: base.copy() for clave in res}
    punteros = {clave: 0 for clave in res}

    lienzo_gancho = lienzo_base(
        ["¿Cómo conectar todo el centro", "con el cable más corto?"])
    lienzo_zona = lienzo_base(
        ["Centro de Morelia", "1 300 m alrededor de la Catedral"])
    lienzo_final = Image.new("RGB", (ANCHO, ALTO), CARBON)
    tarjeta_final(lienzo_final)

    salida = Path(__file__).resolve().parent / f"{SLUG}-9x16-v100.mp4"
    proceso = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
         "-i", str(ruta_musica()),
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-threads", "2", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-shortest", str(salida)],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL)

    total_fotogramas = int(estilo.DURACION_S * FPS)
    portada = None
    for fotograma in range(total_fotogramas):
        t = fotograma / FPS
        if t >= T_RESUMEN:
            proceso.stdin.write(lienzo_final.tobytes())
            continue
        objetivo = int(total_tramos * min(t / T_CARRERA, 1.0))
        for clave in res:
            aceptadas = res[clave]["aceptadas"]
            if objetivo > punteros[clave]:
                dibujo_capa = ImageDraw.Draw(capas[clave])
                for a, b, _ in aceptadas[punteros[clave]:objetivo]:
                    dibujo_capa.line(
                        [proyeccion.punto(*nodos[a]),
                         proyeccion.punto(*nodos[b])],
                        fill=DORADO, width=3)
                punteros[clave] = objetivo

        lienzo = (lienzo_gancho if t < 3.0 else lienzo_zona).copy()
        for i, clave in enumerate(("prim", "kruskal")):
            panel = capas[clave].copy()
            dibujo_panel = ImageDraw.Draw(panel)
            x, y = proyeccion.punto(*nodos[medicion["inicio"]])
            dibujo_panel.ellipse([x - 12, y - 12, x + 12, y + 12],
                                 fill=VINO_CLARO, outline=CARBON, width=3)
            dibujo_panel.text((x + 18, y - 16), "Catedral",
                              font=fuente(30, "Bold"), fill=BLANCO,
                              stroke_width=3, stroke_fill=CARBON)
            lienzo.paste(panel, (PANEL_X, PANEL_Y[i]))
        dibujo = ImageDraw.Draw(lienzo)
        for i, clave in enumerate(("prim", "kruskal")):
            etiqueta_panel(
                dibujo, PANEL_Y[i],
                "Prim" if clave == "prim" else "Kruskal",
                punteros[clave],
                km_acumulado[clave][punteros[clave]] / 1000.0,
                punteros[clave] >= total_tramos)

        if t < T_CARRERA:
            texto_centrado(dibujo, ANCHO // 2, 1660,
                           "Prim crece como mancha desde la Catedral",
                           fuente(40, "SemiBold"), GRIS)
            texto_centrado(dibujo, ANCHO // 2, 1720,
                           "Kruskal une los tramos más baratos",
                           fuente(40, "SemiBold"), GRIS)
        elif t < T_TOTAL:
            texto_centrado(dibujo, ANCHO // 2, 1640,
                           "Mismo cable total para conectar todo",
                           fuente(46, "Bold"), BLANCO)
            texto_centrado(dibujo, ANCHO // 2, 1710,
                           f"{fmt_km(datos['costo_km_prim'])} km",
                           fuente(96, "ExtraBold"), DORADO)
        elif t < T_CODIGO:
            tarjeta_codigo(lienzo, CODIGO, "Dos maneras de crecer")
        elif t < T_REVISADOS:
            texto_centrado(
                dibujo, ANCHO // 2, 1630,
                f"{fmt_numero(datos['tramos_arbol'])} tramos unen "
                f"{fmt_numero(datos['nodos_zona'])} esquinas",
                fuente(52, "Bold"), BLANCO)
            texto_centrado(
                dibujo, ANCHO // 2, 1712,
                f"tramos revisados: Prim "
                f"{fmt_numero(datos['revisados_prim'])} · Kruskal "
                f"{fmt_numero(datos['revisados_kruskal'])}",
                fuente(40, "SemiBold"), GRIS)
        else:
            texto_centrado(dibujo, ANCHO // 2, 1630,
                           "Calles reales de Morelia · OpenStreetMap",
                           fuente(42, "Bold"), BLANCO)
            texto_centrado(dibujo, ANCHO // 2, 1700,
                           "Simulado con Python · código en el repo",
                           fuente(38, "SemiBold"), GRIS)
        if portada is None and t >= 18.0:
            portada = lienzo.copy()
        proceso.stdin.write(lienzo.tobytes())

    proceso.stdin.close()
    proceso.wait()
    if portada is not None:
        portada.save(Path(__file__).resolve().parent
                     / f"{SLUG}-portada.png")
    print(f"vídeo: {salida} ({salida.stat().st_size / 1e6:.1f} MB)")


def _acumular(aceptadas):
    """Genera el costo acumulado en metros tras cada tramo aceptado.

    Parámetros: lista de (a, b, longitud_m). Genera: totales parciales.
    """
    total = 0.0
    for _, _, longitud in aceptadas:
        total += longitud
        yield total


if __name__ == "__main__":
    main()
