// Cấu hình URL cơ bản của API backend
export const API_BASE_URL = 'http://127.0.0.1:8000'; // Hoặc cổng bạn đang chạy FastAPI

// ==========================================================
// UTILITY FUNCTIONS: LOCAL STORAGE & TOKEN MANAGEMENT
// ==========================================================
const TOKEN_KEY = 'fastapi_shop_token';

export function getToken() {
    return localStorage.getItem(TOKEN_KEY);
}

function saveToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
}

// ==========================================================
// CORE FUNCTIONS: AUTHENTICATION
// ==========================================================

/**
 * Xử lý Đăng ký người dùng
 */
async function handleRegister(event) {
    event.preventDefault();

    const username = document.getElementById('reg-username').value;
    const email = document.getElementById('reg-email').value;
    const password = document.getElementById('reg-password').value;
    const messageElement = document.getElementById('register-message');

    try {
        messageElement.textContent = 'Đang đăng ký...';
        messageElement.className = 'message';

        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: username,
                email: email,
                password: password,
            }),
        });

        const data = await response.json();

        if (response.ok) {
            messageElement.textContent = `Đăng ký thành công cho user: ${data.user}. Bạn sẽ được chuyển hướng đến trang Đăng nhập.`;
            messageElement.className = 'message success';
            setTimeout(() => {
                window.location.href = '/static/login.html';
            }, 2000);
        } else {
            messageElement.textContent = `Lỗi: ${data.detail || 'Không thể đăng ký.'}`;
            messageElement.className = 'message error';
        }
    } catch (error) {
        console.error('Lỗi mạng hoặc server:', error);
        messageElement.textContent = 'Lỗi kết nối tới máy chủ.';
        messageElement.className = 'message error';
    }
}

/**
 * Xử lý Đăng nhập người dùng
 */
async function handleLogin(event) {
    event.preventDefault();

    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const messageElement = document.getElementById('login-message');

    // Dùng FormData cho API /auth/login vì nó là OAuth2PasswordRequestForm
    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);

    try {
        messageElement.textContent = 'Đang đăng nhập...';
        messageElement.className = 'message';

        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData,
        });

        const data = await response.json();

        if (response.ok) {
            saveToken(data.access_token);
            messageElement.textContent = 'Đăng nhập thành công! Đang chuyển hướng...';
            messageElement.className = 'message success';
            // Chuyển hướng về trang chủ
            setTimeout(() => {
                window.location.href = '/static/index.html'; 
            }, 500);
        } else {
            messageElement.textContent = `Lỗi: ${data.detail || 'Tên đăng nhập hoặc mật khẩu không đúng.'}`;
            messageElement.className = 'message error';
        }
    } catch (error) {
        console.error('Lỗi mạng hoặc server:', error);
        messageElement.textContent = 'Lỗi kết nối tới máy chủ.';
        messageElement.className = 'message error';
    }
}

/**
 * Đăng xuất người dùng
 */
export function logout() {
    localStorage.removeItem(TOKEN_KEY);
    alert('Bạn đã đăng xuất thành công.');
    // Chuyển hướng về trang chủ và làm mới trang
    window.location.href = '/static/index.html'; 
}

// ==========================================================
// UI MANAGEMENT
// ==========================================================

/**
 * Cập nhật trạng thái các link (Đăng nhập/Đăng ký/Đăng xuất/Cá nhân/Admin)
 * dựa trên trạng thái Token
 */
export async function updateHeaderLinks() {
    const token = getToken();
    const authLink = document.getElementById('auth-link');
    const profileLink = document.getElementById('profile-link');
    const adminLink = document.getElementById('admin-link');
    const logoutButton = document.getElementById('logout-button');

    const isLoggedIn = !!token;
    
    // Tải thông tin user để kiểm tra quyền Admin
    let isAdmin = false;
    if (isLoggedIn) {
        try {
            const response = await fetch(`${API_BASE_URL}/auth/me`, {
                method: 'GET',
                headers: {
                    'Authorization': `Bearer ${token}`, 
                }
            });
            const user = await response.json();
            // Giả định backend trả về role='admin' nếu là admin
            isAdmin = user && (user.role === 'admin' || user.username === 'admin'); 
        } catch (error) {
            console.warn('Không thể tải thông tin user để kiểm tra quyền Admin:', error);
            // Có thể token hết hạn, vẫn coi là đăng nhập nhưng không show Admin
        }
    }


    if (authLink) authLink.style.display = isLoggedIn ? 'none' : 'inline';
    if (profileLink) profileLink.style.display = isLoggedIn ? 'inline' : 'none';
    if (logoutButton) logoutButton.style.display = isLoggedIn ? 'inline' : 'none';
    
    // Chỉ hiển thị link Admin nếu là Admin và đã đăng nhập
    if (adminLink) adminLink.style.display = (isLoggedIn && isAdmin) ? 'inline' : 'none';

}

// ==========================================================
// INITIALIZATION
// ==========================================================
document.addEventListener('DOMContentLoaded', () => {
    // 1. Gắn sự kiện cho các Form Đăng ký/Đăng nhập (chỉ khi có form đó)
    const registerForm = document.getElementById('register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }

    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
    
    // 2. Gắn sự kiện cho nút Đăng xuất (chỉ khi có nút đó)
    const logoutButton = document.getElementById('logout-button');
    if (logoutButton) {
        logoutButton.addEventListener('click', logout);
    }
    
    // 3. Cập nhật link header trên các trang không phải login/register
    const path = window.location.pathname;
    if (!path.endsWith('/login.html') && !path.endsWith('/register.html')) {
         updateHeaderLinks();
    }
});