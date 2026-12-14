# VÉLANNE — Tienda dropshipping luxury (máscara LED)

| Carpeta | Contenido |
|---|---|
| `docs/ESTRATEGIA.md` | Por qué este producto, proveedor, precios, márgenes, plan para 2.000–2.500 €/mes, campañas Meta, aspectos legales |
| `store/` | Landing de producto completa (abre `store/index.html`). Sirve como diseño y textos para tu tema de Shopify |
| `creatives/export/` | 8 creativos listos para Meta (5 feed 4:5 + 3 stories 9:16) |
| `creatives/COPY.md` | Textos de anuncios, titulares, 3 guiones de vídeo UGC y reglas de Meta |
| `docs/preview-tienda-*.png` | Capturas de la tienda (escritorio y móvil) |

Regenerar los creativos (p. ej. tras poner una foto real en `creatives/src/mask.svg`):

```bash
node creatives/render.js   # requiere playwright
```
