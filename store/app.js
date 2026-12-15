// Carrito de demostración. En producción, sustituir por el checkout de Shopify
// (botón "Comprar" de Shopify Buy Button o el tema de Shopify con estos textos/diseño).
const names = { esencial: "Lumière · Esencial", ritual: "Lumière · Ritual", duo: "Lumière · Dúo" };
const cart = JSON.parse(localStorage.getItem("velanne_cart") || "[]");
const $ = (id) => document.getElementById(id);
const eur = (n) => n.toLocaleString("es-ES") + " €";

function selected() { return document.querySelector('input[name="b"]:checked'); }

function render() {
  $("cartCount").textContent = cart.reduce((a, i) => a + i.qty, 0);
  $("drawerItems").innerHTML = cart.length
    ? cart.map((i, k) => `<div class="item"><img src="assets/mask.svg" alt=""><div><strong>${names[i.id]}</strong><br><span class="small muted">Cantidad: ${i.qty}</span><br><button data-k="${k}">Eliminar</button></div><span>${eur(i.price * i.qty)}</span></div>`).join("")
    : '<p class="muted">Tu cesta está vacía.</p>';
  $("drawerTotal").textContent = eur(cart.reduce((a, i) => a + i.price * i.qty, 0));
  localStorage.setItem("velanne_cart", JSON.stringify(cart));
}

function open(state) {
  $("drawer").classList.toggle("open", state);
  $("overlay").classList.toggle("show", state);
}

document.querySelectorAll('input[name="b"]').forEach((r) =>
  r.addEventListener("change", () => ($("btnPrice").textContent = eur(+selected().dataset.price)))
);

$("addBtn").onclick = () => {
  const s = selected();
  const found = cart.find((i) => i.id === s.value);
  found ? found.qty++ : cart.push({ id: s.value, price: +s.dataset.price, qty: 1 });
  render(); open(true);
};
$("drawerItems").onclick = (e) => { if (e.target.dataset.k) { cart.splice(+e.target.dataset.k, 1); render(); } };
$("cartBtn").onclick = () => open(true);
$("closeDrawer").onclick = $("overlay").onclick = () => open(false);
$("checkoutBtn").onclick = () => alert("Demo: conecta aquí el checkout de Shopify.");

// Fecha de entrega estimada (3–7 días laborables)
function addBusinessDays(d, n) { d = new Date(d); while (n > 0) { d.setDate(d.getDate() + 1); if (d.getDay() % 6) n--; } return d; }
const f = (d) => d.toLocaleDateString("es-ES", { day: "numeric", month: "short" });
$("eta").textContent = `${f(addBusinessDays(new Date(), 3))} – ${f(addBusinessDays(new Date(), 7))}`;

render();
