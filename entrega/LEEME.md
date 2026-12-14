# Colección «CUMBRE»: entrega de vinilo, pegatina e ilustración

Tema común: montañas y sol, con el lema **«Cada cima empieza con un paso»**.
Cada diseño va en **su propio archivo** (no está montado en un 50x50), en **.ai y .eps** (y .pdf).
Todos los textos están **convertidos a curvas**, así que no hacen falta las fuentes.

| # | Diseño | Tamaño | Colores | Material |
|---|---|---|---|---|
| 1 | Pegatina | 8 x 8 cm (círculo) | Color completo | Impresión a color + plotter de corte |
| 2 | Vinilo de pared | 45 x 18 cm | 1 (negro) | Vinilo de corte |
| 3 | Vinilo de camiseta | 25 x 25 cm | 3 (naranja, blanco, amarillo) | Vinilo textil termoadhesivo |
| 4 | Ilustración | 15 x 20 cm (+3 mm de sangrado) | Color completo, con degradados | Papel adhesivo / láser color |

Ocupación total aproximada: unas 2.150 cm² de las 2.500 cm² disponibles (50x50).
En `_REFERENCIA_ocupacion_50x50.png` se ve cómo cabe todo. **Es solo una referencia y no se entrega.**

## 1. Pegatina (`01_pegatina/`)
- Impresión a color con ilustración vectorial.
- **Trazado de corte**: círculo de 0,25 pt en la tinta plana **`CutContour`** (magenta), 1,2 mm por fuera del dibujo, de modo que queda un borde blanco.
- Si queréis varias, duplicadlas en el software de impresión y corte, no en el archivo.

## 2. Vinilo de pared (`02_vinilo_pared/`)
- Un solo color, sin rellenos superpuestos. El trazado de corte es el propio dibujo.
- El sol es un anillo y la nieve de la montaña es un **hueco** dentro del trazado.
- Comprobad en **Modo Contorno (Ctrl+Y)** que solo se ven las líneas que deben cortarse.
- Pelado: retirad el interior de la O, A, P, el anillo y el hueco de nieve. Para colocar, usad cinta de transferencia.

## 3. Vinilo de camiseta (`03_vinilo_camiseta/`)
- `vinilo_camiseta_cumbre_250x250mm`: diseño completo al derecho, con 3 tintas planas (`Vinilo_Naranja`, `Vinilo_Blanco`, `Vinilo_Amarillo`).
- `CORTE_espejo_<color>`: **un archivo por color, ya reflejado**, porque el vinilo textil se corta en espejo.
- Los colores **no se superponen**: cada uno va en su zona (sol, montañas y texto), así que solo hay que alinearlos.
- En la vista previa el diseño aparece sobre una camiseta azul marino.

## 4. Ilustración (`04_ilustracion/`)
- Ilustración vectorial a todo color con degradado, estrellas, cordilleras y pinos.
- Lleva 3 mm de sangrado y marcas de corte. Si va al plotter, tiene un contorno `CutContour` con las esquinas redondeadas.
- Hay una versión en mapa de bits a 300 ppp (`_300ppp.png`) por si la queréis en píxel.

## Antes de entregar: aportación personal
Lo exige el enunciado («APORTACIONES PERSONALES»). Abrid los .ai en Illustrator y dadles vuestro toque: colores, lema, alguna forma más… Después:
1. Ctrl+Y para revisar los contornos. En los vinilos no debe haber trazados duplicados ni superpuestos; si añadís formas, unidlas con *Buscatrazos → Unificar*.
2. Guardad como .ai y como EPS (*Archivo → Guardar como → EPS*).

## Regenerar
`python3 generar.py` (requiere `reportlab`, `fonttools` y `poppler-utils`).
