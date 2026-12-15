# Campaña de Reyes 2027 — VÉLANNE Lumière

**Objetivo:** vender la máscara como regalo de Reyes (6 de enero).
**Fecha límite de pedido: 23 de diciembre.** Con entregas de 3–7 días laborables (contando los festivos del 25 de diciembre y el 1 de enero), un pedido del 23 llega como muy tarde el 5 de enero.

> ⚠️ Esa fecha solo vale si tu proveedor tiene stock en **España o Alemania**. Si tarda más, cambia la fecha y vuelve a generar los creativos:
> `node creatives/render.js "21 de diciembre"`

---

## Calendario

| Fecha | Qué hacer |
|---|---|
| Hasta el 19 dic | Tienda lista: proveedor UE, pagos, nombre, políticas y sin contraseña |
| **20 dic** | Lanzar la campaña: 20 €/día |
| 20–22 dic | No tocar nada. Apagar solo los creativos con más de 15 € gastados y CTR por debajo del 0,6 % |
| **23 dic** | Último día: el presupuesto de los mejores creativos sube a 30 €/día y se activan las stories "Última llamada" |
| **24 dic** | Parar la campaña de Reyes (o quitar la fecha límite y seguir con el ángulo "autocuidado de enero") |
| 26 dic – 5 ene | Campaña "Año nuevo, nuevo ritual" con los creativos normales (`/creatives/export`) |

**Presupuesto total de Reyes:** unos 80–100 € (4 días).

## Estructura en Meta Ads Manager

- **Campaña:** Ventas · Advantage+ Shopping (o manual) · Evento: Compra.
- **Público:** España · 25–60 años · todos los géneros. En regalos compran también parejas e hijos, así que **no limites el público a mujeres**.
- **Ubicaciones:** Advantage+ (automáticas).
- **Anuncios** (cada uno con versión feed 4:5 + story 9:16):

| Anuncio | Feed | Story |
|---|---|---|
| A · Regalo cada noche | `reyes/feed-r1-regalo-cada-noche.png` | `reyes/story-r1-regalo.png` |
| B · Los Reyes traen luz | `reyes/feed-r2-reyes-traen-luz.png` | `reyes/story-r1-regalo.png` |
| C · Pack Dúo | `reyes/feed-r3-pack-duo.png` | `story-02-precio.png` |
| D · ¿Y si no acierta? | `reyes/feed-r4-y-si-no-acierta.png` | `story-03-garantia.png` |
| E · Última llamada (solo 22–23 dic) | `reyes/feed-r1-regalo-cada-noche.png` | `reyes/story-r2-ultima-llamada.png` |

**Enlace de destino:** la ficha del producto (`/products/mascara-led-lumiere`), no la portada.

---

## Textos

### Texto principal

**A — Regalo cada noche**
> ¿Buscas un regalo de Reyes que no acabe en un cajón? 🎁
>
> La máscara LED Lumière convierte 10 minutos de cada noche en un ritual de autocuidado: luz roja, infrarroja cercana y azul, desde el sofá.
>
> ✓ Pide antes del 23 de diciembre y llega a tiempo
> ✓ Envío gratis desde la UE
> ✓ 30 días para devolverla si no acierta

**B — Los Reyes traen luz**
> Este año, los Reyes traen luz. ✨
>
> Lumière lleva la tecnología LED de las cabinas de estética a casa. Un regalo que se usa cada noche, no un detalle más.
>
> Envío gratis · Garantía 2 años · Pide antes del 23 de diciembre.

**C — Pack Dúo**
> Una para ella. Otra para ti. 💫
>
> El pack Dúo trae 2 máscaras Lumière por 229 €: regala una y quédate la otra (o compartid el ritual).
>
> Envío gratis desde la UE · 30 días de prueba.

**D — ¿Y si no acierta?**
> El miedo de todo regalo: ¿y si no le gusta?
>
> Con Lumière, quien la recibe tiene 30 días para devolverla. Sin complicaciones.
>
> Regala con tranquilidad. Pide antes del 23 de diciembre para recibirla antes de Reyes.

**E — Última llamada (22–23 dic)**
> ⏳ Último día para recibirla antes de Reyes.
>
> Pide hoy tu máscara Lumière: envío gratis desde la UE y 30 días para devolverla.

### Titulares
- El regalo que va a usar cada noche
- Llega antes de Reyes
- Regalar sin riesgo: 30 días
- 2 máscaras · 229 €

### Descripción
- Envío gratis · Pide antes del 23 dic

**Botón:** "Comprar".

---

## Antes de lanzar, cambia la tienda a "modo Reyes" (te lo hago yo si me lo pides)
- **Barra superior:** "Pide antes del 23 de diciembre y llega a tiempo para Reyes · Envío gratis".
- **Portada:** el titular pasa a "El regalo que va a usar cada noche".
- **Ficha:** una línea con la fecha límite de entrega para Reyes.
- **El 24 de diciembre** se quita la fecha límite para que nadie compre pensando que llegará a tiempo.

## Reglas para no meterse en líos
- **No prometas "llega antes de Reyes" sin condiciones.** Di siempre "pide antes del X". Si un paquete se retrasa, tu política de 30 días te cubre.
- **Si tu proveedor no confirma la entrega en 7 días laborables, retrasa la fecha límite.** Es mejor vender menos que acumular reclamaciones el 7 de enero.
- **No pongas "Caja de regalo"** si el proveedor no la incluye.
