// ---------- Config ----------
const WHATSAPP_NUMBER = '573015166927'; // <-- REEMPLAZA con tu número en formato internacional (sin + ni espacios)
const SHIPPING_COST = 5000; // costo de envío fijo (ajusta si quieres)

// ---------- Helpers ----------
function parsePriceToNumber(priceText){
    // acepta "$40.000" o "$40,000" o "40.000"
    const digits = priceText.replace(/[^\d]/g, '');
    return parseInt(digits || '0', 10);
}
function formatCurrency(number){
    return '$' + number.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

// ---------- Estado del carrito ----------
let cart = JSON.parse(localStorage.getItem('cart_vetmatch')) || [];

// ---------- DOM ----------
const addToCartButtons = document.querySelectorAll('.btn-add');
const cartBadge = document.getElementById('cartBadge');
const cartFloating = document.getElementById('cartFloating');
const cartOverlay = document.getElementById('cartOverlay');
const cartItemsContainer = document.getElementById('cartItemsContainer');
const closeCartBtn = document.getElementById('closeCartBtn');
const cartItemsCountText = document.getElementById('cartItemsCountText');
const cartSubtotalEl = document.getElementById('cartSubtotal');
const cartShippingEl = document.getElementById('cartShipping');
const cartTotalEl = document.getElementById('cartTotal');
const buyBtn = document.getElementById('buyBtn');
const clearCartBtn = document.getElementById('clearCartBtn');
const continueBtn = document.getElementById('continueBtn');

// ---------- Inicializar contador y UI ----------
updateCartUI();

// Añadir al carrito desde las tarjetas
addToCartButtons.forEach(button => {
    button.addEventListener('click', function(e) {
        e.preventDefault();

        const productCard = this.closest('.product-card');
        const productName = productCard.querySelector('h3').textContent.trim();
        const productPriceText = productCard.querySelector('.price').textContent.trim();
        const productType = productCard.querySelector('.product-type') ? productCard.querySelector('.product-type').textContent.trim() : '';
        const productImg = productCard.querySelector('.product-image img') ? productCard.querySelector('.product-image img').src : '';

        const priceNumber = parsePriceToNumber(productPriceText);

        // Buscar item existente
        const existing = cart.find(i => i.name === productName);
        if (existing) {
            existing.qty += 1;
        } else {
            cart.push({
                id: Date.now() + Math.random(),
                name: productName,
                price: priceNumber,
                qty: 1,
                type: productType,
                img: productImg
            });
        }

        // efecto visual en el botón
        const btn = this;
        btn.textContent = '¡Añadido!';
        btn.style.background = '#27ae60';
        setTimeout(() => {
            btn.textContent = 'Añadir al carrito';
            btn.style.background = '#2ecc71';
        }, 1200);

        saveCart();
        updateCartUI();
        console.log(`Producto añadido: ${productName} - ${productPriceText}`);
    });
});

// Mostrar panel al hacer click en carrito flotante
cartFloating.addEventListener('click', () => {
    showCartPanel();
});

// cerrar
closeCartBtn.addEventListener('click', () => hideCartPanel());
cartOverlay.addEventListener('click', (e) => {
    if (e.target === cartOverlay) hideCartPanel();
});
continueBtn.addEventListener('click', () => hideCartPanel());

// Vaciar carrito
clearCartBtn.addEventListener('click', () => {
    if (!cart.length) return;
    if (confirm('¿Deseas cancelar la compra y vaciar el carrito?')) {
        cart = [];
        saveCart();
        updateCartUI();
        hideCartPanel();
    }
});

// Comprar -> abrir WhatsApp con el resumen
buyBtn.addEventListener('click', () => {
    if (!cart.length) {
        alert('El carrito está vacío.');
        return;
    }

    // construir mensaje
    let mensaje = 'Hola, quiero hacer un pedido:%0A';
    cart.forEach(item => {
        mensaje += `- ${item.name} (${item.qty}) - ${formatCurrency(item.price)} c/u%0A`;
    });
    const subtotal = cart.reduce((s,i) => s + i.price * i.qty, 0);
    mensaje += `%0ASubtotal: ${formatCurrency(subtotal)}%0AEnvío: ${formatCurrency(SHIPPING_COST)}%0ATotal: ${formatCurrency(subtotal + SHIPPING_COST)}%0A%0ADatos de envío:%0A(Nombre, dirección, teléfono)`;

    const waUrl = `https://wa.me/${WHATSAPP_NUMBER}?text=${mensaje}`;
    window.open(waUrl, '_blank');
});

// ---------- funciones de carrito UI ----------
function saveCart(){
    localStorage.setItem('cart_vetmatch', JSON.stringify(cart));
}

function updateCartUI(){
    // contador total de ítems
    const totalQty = cart.reduce((s,i) => s + i.qty, 0);
    cartBadge.textContent = totalQty;
    cartItemsCountText.textContent = `${totalQty} artículo${totalQty !== 1 ? 's' : ''}`;

    // update summary
    const subtotal = cart.reduce((s,i) => s + i.price * i.qty, 0);
    cartSubtotalEl.textContent = formatCurrency(subtotal);
    cartShippingEl.textContent = formatCurrency(cart.length ? SHIPPING_COST : 0);
    cartTotalEl.textContent = formatCurrency(subtotal + (cart.length ? SHIPPING_COST : 0));

    // si no hay items, badge puede ocultarse (opcional)
    cartBadge.style.display = totalQty ? 'inline-block' : 'none';
}

// renderizar items en panel
function renderCartItems(){
    cartItemsContainer.innerHTML = '';
    if (!cart.length) {
        cartItemsContainer.innerHTML = `<p style="color:#6b6b6b">Tu carrito está vacío. Añade productos para comenzar.</p>`;
        return;
    }

    cart.forEach(item => {
        const itemEl = document.createElement('div');
        itemEl.className = 'cart-item';
        itemEl.innerHTML = `
            <img src="${item.img || 'https://via.placeholder.com/120'}" alt="${item.name}">
            <div class="info">
                <h4>${item.name}</h4>
                <p>${item.type}</p>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <div class="qty-controls">
                    <button class="btn-decrease" data-id="${item.id}"><i class='bx bx-minus'></i></button>
                    <div class="qty-count" id="qty-${item.id}">${item.qty}</div>
                    <button class="btn-increase" data-id="${item.id}"><i class='bx bx-plus'></i></button>
                  </div>
                  <div style="text-align:right;">
                    <div class="price">${formatCurrency(item.price * item.qty)}</div>
                    <button class="btn-remove" data-id="${item.id}" style="margin-top:6px; background:none; border:none; color:#ff6b6b; cursor:pointer;">Eliminar</button>
                  </div>
                </div>
            </div>
        `;
        cartItemsContainer.appendChild(itemEl);
    });

    // listeners para botones generados
    cartItemsContainer.querySelectorAll('.btn-increase').forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.dataset.id;
            const it = cart.find(i => i.id == id);
            if (it) it.qty++;
            saveCart();
            updateCartUI();
            renderCartItems();
        });
    });
    cartItemsContainer.querySelectorAll('.btn-decrease').forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.dataset.id;
            const it = cart.find(i => i.id == id);
            if (it) {
                it.qty = Math.max(1, it.qty - 1);
                saveCart();
                updateCartUI();
                renderCartItems();
            }
        });
    });
    cartItemsContainer.querySelectorAll('.btn-remove').forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.dataset.id;
            cart = cart.filter(i => i.id != id);
            saveCart();
            updateCartUI();
            renderCartItems();
        });
    });
}

function showCartPanel(){
    renderCartItems();
    updateCartUI();
    cartOverlay.classList.add('show');
    cartOverlay.setAttribute('aria-hidden', 'false');
}

function hideCartPanel(){
    cartOverlay.classList.remove('show');
    cartOverlay.setAttribute('aria-hidden', 'true');
}

// ON LOAD
updateCartUI();
