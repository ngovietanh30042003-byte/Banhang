import { API_BASE_URL } from "./auth.js"; 
import { addToCart } from "./cart.js"; // Import hàm thêm vào giỏ hàng

// ==========================================================
// HÀM CHUNG: TẠO THẺ SẢN PHẨM
// ==========================================================

/**
 * Tạo HTML cho một thẻ sản phẩm
 * @param {object} product - Dữ liệu sản phẩm
 * @returns {Element} - Thẻ HTML (Element)
 */
function createProductCard(product) {
    const card = document.createElement('a');
    card.href = `/static/product-detail.html?id=${product.id}`;
    card.className = 'product-card';
    
    const priceFormatted = new Intl.NumberFormat('vi-VN', { 
        style: 'currency', 
        currency: 'VND' 
    }).format(product.price);
    
    // Escape name cho sự kiện onclick
    const escapedName = product.name.replace(/'/g, "\\'");

    // Tạo nội dung HTML cho thẻ sản phẩm
    card.innerHTML = `
        <div class="product-image">
            <img src="https://via.placeholder.com/300x200?text=${product.name.replace(/\s/g, '+')}" alt="${product.name}">
        </div>
        <div class="product-info">
            <h3 class="product-name">${product.name}</h3>
            <p class="product-price">${priceFormatted}</p>
            <p class="product-description">${product.description.substring(0, 50)}...</p>
            <span class="btn-view-detail">Xem Chi Tiết</span>
            <button class="btn-primary btn-add-cart" 
                onclick="event.preventDefault(); window.addToCart(${product.id}, '${escapedName}', ${product.price});">
                Thêm vào Giỏ
            </button>
        </div>
    `;

    return card;
}

// ==========================================================
// HÀM TẢI DANH SÁCH SẢN PHẨM (Trang Chủ: GET /products/)
// ==========================================================
async function fetchProducts() {
    const listElement = document.getElementById('product-list');
    const loadingMessage = document.getElementById('loading-message');

    if (loadingMessage) loadingMessage.textContent = 'Đang tải sản phẩm...';

    try {
        const response = await fetch(`${API_BASE_URL}/products/`, {
            method: 'GET',
        });

        const products = await response.json();

        if (response.ok) {
            listElement.innerHTML = ''; // Xóa thông báo loading
            if (products.length === 0) {
                listElement.innerHTML = '<p>Hiện chưa có sản phẩm nào được đăng tải.</p>';
                return;
            }

            products.forEach(product => {
                listElement.appendChild(createProductCard(product));
            });
        } else {
            listElement.innerHTML = `<p class="message error">Lỗi tải dữ liệu: ${products.detail || 'Không xác định'}</p>`;
        }

    } catch (error) {
        console.error('Lỗi kết nối API danh sách sản phẩm:', error);
        listElement.innerHTML = '<p class="message error">Lỗi kết nối tới máy chủ. Vui lòng kiểm tra backend.</p>';
    }
}

// ==========================================================
// HÀM TẠO GIAO DIỆN CHI TIẾT SẢN PHẨM
// ==========================================================
function createProductDetailView(product) {
    const priceFormatted = new Intl.NumberFormat('vi-VN', { 
        style: 'currency', 
        currency: 'VND' 
    }).format(product.price);
    
    // Escape name cho sự kiện onclick
    const escapedName = product.name.replace(/'/g, "\\'");
    
    return `
        <div class="product-detail-content">
            <div class="detail-image">
                <img src="https://via.placeholder.com/600x400?text=${product.name.replace(/\s/g, '+')}" alt="${product.name}">
            </div>
            <div class="detail-info">
                <h1 class="detail-name">${product.name}</h1>
                <p class="detail-id">ID Sản phẩm: ${product.id}</p>
                <div class="detail-price">${priceFormatted}</div>
                <p class="detail-description-title">Mô tả chi tiết:</p>
                <p class="detail-description">${product.description}</p>
                <button class="btn-add-to-cart btn-primary"
                    onclick="window.addToCart(${product.id}, '${escapedName}', ${product.price})">
                    Thêm vào Giỏ Hàng
                </button>
            </div>
        </div>
    `;
}

// ==========================================================
// HÀM TẢI CHI TIẾT SẢN PHẨM (GET /products/{product_id})
// ==========================================================
async function fetchProductDetail(productId) {
    const container = document.getElementById('product-detail-container');
    const messageElement = document.getElementById('detail-message');

    if (!productId) {
        container.innerHTML = '<p class="message error">Lỗi: Không tìm thấy ID sản phẩm trong URL.</p>';
        return;
    }

    if (messageElement) {
        messageElement.textContent = `Đang tải chi tiết sản phẩm ID: ${productId}...`;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/products/${productId}`, {
            method: 'GET',
        });

        const product = await response.json();

        if (response.ok) {
            // Hiển thị chi tiết sản phẩm
            container.innerHTML = createProductDetailView(product);
            document.getElementById('detail-title').textContent = product.name; // Cập nhật tiêu đề trang
        } else {
            // Xử lý lỗi 404 (Not Found)
            container.innerHTML = `<p class="message error">Sản phẩm có ID ${productId} không tồn tại. (${product.detail})</p>`;
        }

    } catch (error) {
        console.error('Lỗi kết nối API chi tiết sản phẩm:', error);
        container.innerHTML = '<p class="message error">Lỗi kết nối tới máy chủ. Vui lòng kiểm tra backend.</p>';
    }
}


// ==========================================================
// INITIALIZATION
// ==========================================================
document.addEventListener('DOMContentLoaded', () => {
    
    const path = window.location.pathname;
    
    if (path.endsWith('/index.html') || path === '/static/') {
        // Nếu là trang chủ, tải danh sách sản phẩm
        fetchProducts();
    } else if (path.endsWith('/product-detail.html')) {
        // Nếu là trang chi tiết, lấy ID từ URL và tải chi tiết
        const urlParams = new URLSearchParams(window.location.search);
        const productId = urlParams.get('id');
        fetchProductDetail(productId);
    }
});