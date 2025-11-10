import { getToken, logout, API_BASE_URL } from "./auth.js"; 

document.addEventListener('DOMContentLoaded', () => {
    // Luôn kiểm tra trạng thái đăng nhập
    checkLoginStatus(); 
    // Tải thông tin cá nhân
    fetchProfileInfo(); 
    
    // Gắn sự kiện cho nút Logout (đã gắn trong auth.js, nhưng double check)
    const logoutButton = document.getElementById('logout-button');
    if (logoutButton) {
        logoutButton.addEventListener('click', logout);
    }
});

function checkLoginStatus() {
    const token = getToken();
    if (!token) {
        // Nếu không có token, chuyển hướng về trang đăng nhập
        alert("Bạn cần đăng nhập để xem trang này!");
        window.location.href = '/static/login.html';
    }
}

// ==========================================================
// HÀM TẢI THÔNG TIN CÁ NHÂN (GET /auth/me - Cần Token)
// ==========================================================
async function fetchProfileInfo() {
    const container = document.getElementById('profile-info');
    const token = getToken(); // Lấy Token
    const messageElement = document.getElementById('profile-message');

    if (!token) {
        container.innerHTML = '<p class="message error">Vui lòng đăng nhập lại.</p>';
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/auth/me`, {
            method: 'GET',
            headers: {
                // ⚠️ BƯỚC QUAN TRỌNG: Thêm Header Authorization
                'Authorization': `Bearer ${token}`, 
            }
        });

        const data = await response.json();

        if (response.ok) {
            // Đã đăng nhập thành công, hiển thị dữ liệu
            container.innerHTML = createProfileCard(data);
        } else if (response.status === 401 || response.status === 403) {
            // Token hết hạn hoặc không hợp lệ
            alert("Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.");
            logout(); // Đăng xuất để xóa token
        } else {
            // Lỗi khác từ server
            container.innerHTML = `<p class="message error">Lỗi tải dữ liệu: ${data.detail || 'Không xác định'}</p>`;
        }
    } catch (error) {
        console.error('Lỗi mạng hoặc server:', error);
        container.innerHTML = '<p class="message error">Lỗi kết nối tới máy chủ.</p>';
    }
}

// ==========================================================
// HÀM TẠO CARD HIỂN THỊ PROFILE
// ==========================================================
function createProfileCard(user) {
    return `
        <div class="profile-card-content">
            <p><strong>ID:</strong> ${user.id}</p>
            <p><strong>Tên người dùng:</strong> ${user.username}</p>
            <p><strong>Email:</strong> ${user.email}</p>
            <p><strong>Vai trò (Giả định):</strong> ${user.role || (user.username === 'admin' ? 'Quản trị viên' : 'Người dùng thường')}</p>
            <button class="btn-primary" onclick="alert('Chức năng chưa triển khai!')">Cập nhật thông tin</button>
        </div>
    `;
}