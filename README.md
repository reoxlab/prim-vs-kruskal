# Prim contra Kruskal en Morelia — Reox Lab

Vídeo corto de la serie **Algoritmos en Morelia**: conectar todas las
esquinas del centro de Morelia (radio de 1 300 m desde la Catedral) con
el cable total más corto — el árbol de expansión mínima — sobre las
calles reales de la ciudad. Prim crece como mancha desde la Catedral;
Kruskal une los tramos más baratos sueltos por todo el mapa.

## Cifras medidas

- Cable total (ambos, verificado por test): **57,42 km**
- Tramos del árbol: **1 492**, uniendo **1 493 esquinas**
- Tramos revisados: Prim **4 030** contra Kruskal **1 982**
- Zona: 2 015 tramos de calle candidatos

## Cómo correr

```sh
python3 modelo.py       # mide e imprime las cifras (cifras.json)
python3 test_modelo.py  # tests: mismo costo, árbol válido sin ciclos
python3 render.py       # vídeo 1080×1920, 45 s (necesita ffmpeg y PIL)
```

El grafo vial (`datos/morelia.json.gz`, 64 115 nodos y 77 782 tramos) se
descargó de OpenStreetMap con `descargar_grafo.py` (Overpass API) y se
reutiliza en toda la serie. La música es el tema propio de Reox Lab
(CC0 1.0), variante «pulso» derivada del slug.

## Datos y licencias

Calles © colaboradores de OpenStreetMap, licencia ODbL.
Código y vídeo: Reox Lab. Simulado con Python.
