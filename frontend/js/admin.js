import { getToken, logout, API_BASE_URL } from "./auth.js"; 

document.addEventListener('DOMContentLoaded', () => {
    // Kiểm tra và gắn sự kiện Logout
    const logoutButton = document.getElementById('logout-button');
    if (logoutButton) {
        logoutButton.addEventListener('click', logout);
    }
    
    // Gắn sự kiện cho Form thêm sản phẩm
    const addProductForm = document.getElementById('add-product-form');
    if (addProductForm) {
        addProductForm.addEventListener('submit', handleAddProduct);
    }
});

// ==========================================================
// HÀM XỬ LÝ THÊM SẢN PHẨM (POST /products/ - Cần Token)
// ==========================================================
async function handleAddProduct(event) {
    event.preventDefault();

    const name = document.getElementById('name').value;
    const price = parseFloat(document.getElementById('price').value);
    const description = document.getElementById('description').value;
    const messageElement = document.getElementById('product-message');

    const token = getToken();

    if (!token) {
        messageElement.textContent = "Bạn cần đăng nhập để thực hiện chức năng này.";
        messageElement.className = 'message error';
        return;
    }

    try {
        messageElement.textContent = 'Đang thêm sản phẩm...';
        messageElement.className = 'message';

        const response = await fetch(`${API_BASE_URL}/products/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                // ⚠️ BƯỚC QUAN TRỌNG: Thêm Header Authorization
                'Authorization': `Bearer ${token}`, 
            },
            body: JSON.stringify({
                name: name,
                description: description,
                price: price
            })
        });

        const data = await response.json();

        if (response.ok) {
            messageElement.textContent = `Thêm sản phẩm "${data.name}" thành công! ID: ${data.id}`;
            messageElement.className = 'message success';
            // Reset form sau khi thêm thành công
            document.getElementById('add-product-form').reset();
            
        } else if (response.status === 401 || response.status === 403) {
            // Lỗi 401 (chưa đăng nhập) hoặc 403 (không có quyền Admin)
            messageElement.textContent = `Lỗi: ${data.detail || 'Không có quyền Admin hoặc phiên đăng nhập đã hết hạn.'}`;
            messageElement.className = 'message error';
            if (response.status === 401) {
                 setTimeout(() => logout(), 2000); // Đăng xuất nếu token hết hạn
            }
        } else {
            // Lỗi khác
            messageElement.textContent = `Lỗi: ${data.detail || 'Không thể thêm sản phẩm.'}`;
            messageElement.className = 'message error';
        }
    } catch (error) {
        console.error('Lỗi mạng hoặc server:', error);
        messageElement.textContent = 'Lỗi kết nối tới máy chủ.';
        messageElement.className = 'message error';
    }
}