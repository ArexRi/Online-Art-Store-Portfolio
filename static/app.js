//Cart Functionality
function renderCart() {
    const cartContainer = document.getElementById('cart-items');
    const cart = JSON.parse(localStorage.getItem('cart')) || [];

    if (!cartContainer) return;

    //Handle Empty cart state safely
    if (cart.length === 0) {
        cartContainer.innerHTML = '<h3>Your cart is empty, please add some items by viewing the <a href="/gallery">Gallery</a>.</h3>';

        updateCartCount();
        updateCartTotal();
        return;
    }else {}
        let HTML= '';
        cart.forEach(item => {
            // Force the correct path format if it's missing /static/image/
            let imageSrc = item.image || item.preview || item.fulfillment || '/static/image/placeholder.png';
            const price = Number(item.price) || 0;
            const quantity = Number(item.quantity) || 1;
            const subtotal = price * quantity

            HTML += `
                <div class = "cart-item" data-id = "${item.id}">
                    <img src="${imageSrc}" alt="${item.title}" class="cart-item-thumb">

                    <div class="cart-item-details">
                        <h3 class="cart-item-title">${item.title}</h3>
                        <p class="cart-item-variant">Size: <strong>${item.size}</strong></p>
                        <p class="cart-item-price">$${price.toFixed(2)}</p>
                    </div>

                    <div class="cart-quantity-controls">
                        <button class="qty-btn" onclick="updateQuantity(${item.variant_id}, -1)">-</button>
                        <span class="qty-amount">${quantity}</span>
                        <button class="qty-btn" onclick="updateQuantity(${item.variant_id}, +1)">+</button>
                    </div>

                    <div class="cart-item-subtotal">
                        $${subtotal.toFixed(2)}
                    </div>

                    <button class="remove-btn" onclick="removeFromCart(${item.variant_id})">&times;</button>
                </div>
            `;
        });

    //Update innerHTML once after building the loop
    cartContainer.innerHTML = HTML;
    updateCartTotal();
}

//Update quantity (+ and -)
function updateQuantity(variantId, change) {
    let cart = JSON.parse(localStorage.getItem('cart')) ||[];
    const item = cart.find(i => i.variant_id === variantId);

    if (item) {
        item.quantity += change;

        //Remove item if quantity becomes 0 or lower
        if (item.quantity <= 0) {
            removeFromCart(variantId);
            return;
        }

        localStorage.setItem('cart', JSON.stringify(cart));
        renderCart();
        if (typeof updateCartCount === 'function') updateCartCount();
    }
}

//Remove Item
function removeFromCart(variantId) {
    let cart = JSON.parse(localStorage.getItem('cart')) || [];
    cart = cart.filter(item => item.variant_id !== variantId);
    //Save updated array to storage
    localStorage.setItem('cart', JSON.stringify(cart))
    //re-render cart UI & update total display
    renderCart();
    //Force navbar badge to update 
    if (typeof updateCartCount === 'function') updateCartCount();
}

//Proceed to checkout
function proceedToCheckout() {
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    if (cart.length === 0) return;

    fetch('/create-checkout-session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: cart })
    })
    .then(res => res.json())
    .then(data => {
        if (data.url) {
            window.location.href = data.url;
        } else {
            alert('Error creating checkout session.');
        }
    });
}

//Calculate Cart Total
const flat_shipping_fee = 7.00; // Flat shipping fee
function updateCartTotal() {
    const totalContainer = document.getElementById('cart-total');
    const subtotalContainer = document.getElementById('cart-subtotal');
    const shippingContainer = document.getElementById('cart-shipping');

    if (!totalContainer) return;

    const cart =JSON.parse(localStorage.getItem('cart')) ||[];
    //Calculate subtotal
    const subtotal = cart.reduce((sum, item) => {
        const price = Number(item.price) || 0;
        const quantity = Number(item.quantity) || 1;
        return sum + (price * quantity);
    }, 0);
    //Calculate shipping fee based on cart contents
    const shippingFee = cart.length > 0 ? flat_shipping_fee : 0;
    const total = subtotal + shippingFee;
    //
    if (subtotalContainer) {subtotalContainer.innerText = `$${subtotal.toFixed(2)}`;}
    if (shippingContainer) {shippingContainer.innerText = `$${shippingFee.toFixed(2)}`;}
    totalContainer.innerText = `$${total.toFixed(2)}`;
}

//Cart count functionality
function updateCartCount() {
    const badge = document.getElementById('cart-count');
    if (!badge) return;
    //retrieve cart array from local storage
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    //sum up all quantities of items in cart
    const totalCount = cart.reduce((sum, item) => sum + item.quantity, 0);
    //update badge text
    badge.innerText = totalCount;
    //hides badge if cart is empty
    badge.style.display = totalCount > 0 ? 'inline' : 'none';
}

//Add to cart button functionality
function addtocart(artwork, variant) {
    // Declare the cart variable from localStorage
    let cart = JSON.parse(localStorage.getItem('cart')) || [];
    // declares a variable called cart to store data from local storage
    const existing = cart.find(item => item.variant_id === variant.variant_id);
    
    // Safely pull image URL from variant or artwork
    let imageUrl = variant.image || variant.image_url || variant.url || artwork.image || '';
    if (existing) {
        existing.quantity += 1;
    } else {
        cart.push({ 
            id:artwork.id, 
            variant_id: variant.variant_id,
            title:artwork.title, 
            size:variant.size,
            image:variant.image,
            price:Number(variant.price),
            quantity: 1 
        });
    }
    // saves the updated cart back to local storage
    localStorage.setItem('cart', JSON.stringify(cart));
    //refreshes the cart count badge in navbar
    if (typeof updateCartCount==='function') updateCartCount();
}

//automatically update cart count when page loads
document.addEventListener('DOMContentLoaded', () => {
    renderCart(); 
    updateCartCount();
});
//auotmatically update cart count when cart is updated in another tab
window.addEventListener('storage', updateCartCount);

document.addEventListener('DOMContentLoaded', () => {
    // Find the dropdown button and content
    const dropBtn = document.querySelector('.dropbtn');
    const dropdownContent = document.querySelector('.dropdown-content');

    if (dropBtn && dropdownContent) {
        // Toggle menu when clicking the button
        dropBtn.addEventListener('click', (e) => {
            e.stopPropagation(); // Prevents click from bubbling to document
            dropdownContent.classList.toggle('show');
        });

        // Close dropdown when clicking anywhere outside of it
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.dropdown')) {
                dropdownContent.classList.remove('show');
            }
        });
    }
});