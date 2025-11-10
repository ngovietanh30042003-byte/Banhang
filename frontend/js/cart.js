// ==========================================================
// CONFIGURATION
// ==========================================================
const CART_STORAGE_KEY = 'shopping_cart';

// ==========================================================
// CART UTILITY FUNCTIONS (LocalStorage CRUD)
// ==========================================================

/**
 * Lấy Giỏ hàng từ Local Storage
 * @returns {Array<{id: number, name: string, price: number, quantity: number}>}
 */
function getCart() {
    const cartJson = localStorage.getItem(CART_STORAGE_KEY);
    try {
        return cartJson ? JSON.parse(cartJson) : [];
    } catch (e) {
        console.error("Lỗi khi phân tích Giỏ hàng từ Local Storage:", e);
        return [];
    }
}

/**
 * Lưu Giỏ hàng vào Local Storage
 * @param {Array} cart - Danh sách các sản phẩm trong giỏ hàng
 */
function saveCart(cart) {
    localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(cart));
}

/**
 * Thêm sản phẩm vào giỏ hàng hoặc cập nhật số lượng
 * @param {number} id - ID sản phẩm
 * @param {string} name - Tên sản phẩm
 * @param {number} price - Giá sản phẩm
 * @param {number} quantityToAdd - Số lượng cần thêm
 */
export function addToCart(id, name, price, quantityToAdd = 1) {
    // Ép kiểu lại để đảm bảo tính toán đúng
    id = Number(id);
    price = Number(price);
    quantityToAdd = Number(quantityToAdd);

    const cart = getCart();
    const existingItem = cart.find(item => item.id === id);

    if (existingItem) {
        existingItem.quantity += quantityToAdd;
    } else {
        cart.push({ id, name, price, quantity: quantityToAdd });
    }

    saveCart(cart);
    alert(`Đã thêm ${name} (x${quantityToAdd}) vào giỏ hàng!`);
    
    // Nếu ở trang Giỏ hàng, cần cập nhật lại giao diện
    if (window.location.pathname.endsWith('/cart.html')) {
        renderCart();
    }
}

// ==========================================================
// CART RENDERING & MANAGEMENT (Trang cart.html)
// ==========================================================

/**
 * Hiển thị nội dung Giỏ hàng lên trang web
 */
function renderCart() {
    const cart = getCart();
    const contentElement = document.getElementById('cart-content');
    const summaryElement = document.getElementById('cart-summary');
    const emptyMessageElement = document.getElementById('empty-cart-message');
    
    // Cập nhật trạng thái hiển thị
    if (cart.length === 0) {
        emptyMessageElement.style.display = 'block';
        summaryElement.style.display = 'none';
        contentElement.innerHTML = '';
        return;
    }
    
    emptyMessageElement.style.display = 'none';
    summaryElement.style.display = 'block';
    
    let totalQuantity = 0;
    let totalAmount = 0;
    let cartHtml = '<div class="cart-items-list">';

    cart.forEach(item => {
        const itemTotal = item.price * item.quantity;
        totalQuantity += item.quantity;
        totalAmount += itemTotal;
        
        const priceFormatted = new Intl.NumberFormat('vi-VN', { 
            style: 'currency', 
            currency: 'VND' 
        }).format(item.price);
        
        const totalFormatted = new Intl.NumberFormat('vi-VN', { 
            style: 'currency', 
            currency: 'VND' 
        }).format(itemTotal);

        cartHtml += `
            <div class="cart-item" data-id="${item.id}">
                <h3 class="cart-item-name">${item.name}</h3>
                <div class="cart-item-details">
                    <p class="cart-item-price">Giá: ${priceFormatted}</p>
                    <div class="quantity-control">
                        <button class="btn-qty" onclick="updateCartQuantity(${item.id}, -1)">-</button>
                        <span class="cart-item-quantity">${item.quantity}</span>
                        <button class="btn-qty" onclick="updateCartQuantity(${item.id}, 1)">+</button>
                    </div>
                    <p class="cart-item-total">Tổng: ${totalFormatted}</p>
                    <button class="btn-remove" onclick="removeFromCart(${item.id})">Xóa</button>
                </div>
            </div>
        `;
    });

    cartHtml += '</div>';
    contentElement.innerHTML = cartHtml;

    // Cập nhật phần tóm tắt
    document.getElementById('total-quantity').textContent = totalQuantity;
    document.getElementById('total-amount').textContent = new Intl.NumberFormat('vi-VN', { 
        style: 'currency', 
        currency: 'VND' 
    }).format(totalAmount);
}

/**
 * Cập nhật số lượng sản phẩm trong giỏ hàng
 * Gắn vào window để có thể gọi từ HTML onclick
 * @param {number} id - ID sản phẩm
 * @param {number} change - Số lượng thay đổi (+1 hoặc -1)
 */
window.updateCartQuantity = function(id, change) {
    const cart = getCart();
    const itemIndex = cart.findIndex(item => item.id === id);

    if (itemIndex > -1) {
        cart[itemIndex].quantity += change;
        
        if (cart[itemIndex].quantity <= 0) {
            // Nếu số lượng <= 0, xóa sản phẩm
            cart.splice(itemIndex, 1);
        }
        
        saveCart(cart);
        renderCart(); // Render lại giao diện
    }
}

/**
 * Xóa hoàn toàn một sản phẩm khỏi giỏ hàng
 * Gắn vào window để có thể gọi từ HTML onclick
 * @param {number} id - ID sản phẩm
 */
window.removeFromCart = function(id) {
    if (!confirm("Bạn có chắc chắn muốn xóa sản phẩm này khỏi giỏ hàng?")) {
        return;
    }
    const cart = getCart().filter(item => item.id !== id);
    saveCart(cart);
    renderCart(); // Render lại giao diện
}


// ==========================================================
// INITIALIZATION
// ==========================================================
document.addEventListener('DOMContentLoaded', () => {
    // 1. Chỉ gọi renderCart nếu đang ở trang giỏ hàng
    if (window.location.pathname.endsWith('/cart.html')) {
        renderCart();
    }
    
    // 2. Gắn sự kiện cho nút Thanh toán (Chỉ là giả lập)
    const checkoutButton = document.getElementById('checkout-button');
    if (checkoutButton) {
        checkoutButton.addEventListener('click', () => {
            const total = document.getElementById('total-amount').textContent;
            if (total === '0 VND') {
                alert('Giỏ hàng trống. Không thể thanh toán.');
                return;
            }
            if (confirm(`Xác nhận thanh toán tổng cộng ${total}?`)) {
                alert('Đã tiến hành thanh toán! Giỏ hàng sẽ được dọn dẹp.');
                saveCart([]); // Xóa giỏ hàng sau khi checkout giả lập
                renderCart();
            }
        });
    }
});

// Gán hàm addToCart vào window để có thể gọi từ HTML onclick (trong product.js và index.html)
window.addToCart = addToCart;