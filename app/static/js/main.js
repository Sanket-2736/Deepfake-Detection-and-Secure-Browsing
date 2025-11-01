// Main JavaScript for DeepSecure

// JWT Token management
const tokenKey = 'deepsecure_token';
const userKey = 'deepsecure_user';

function getToken() {
    return localStorage.getItem(tokenKey);
}

function setToken(token) {
    localStorage.setItem(tokenKey, token);
}

function removeToken() {
    localStorage.removeItem(tokenKey);
    localStorage.removeItem(userKey);
}

function getUser() {
    const userStr = localStorage.getItem(userKey);
    return userStr ? JSON.parse(userStr) : null;
}

function setUser(user) {
    localStorage.setItem(userKey, JSON.stringify(user));
}

// API request helper
async function apiRequest(url, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    try {
        const response = await fetch(url, {
            ...options,
            headers
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Request failed');
        }
        
        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// Check authentication
function checkAuth() {
    const token = getToken();
    const user = getUser();
    return token && user;
}

// Redirect if not authenticated
function requireAuth() {
    if (!checkAuth()) {
        window.location.href = '/login';
        return false;
    }
    return true;
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

// Format percentage
function formatPercent(value) {
    return `${(value * 100).toFixed(2)}%`;
}

// Show notification
function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container') || document.body;
    container.insertBefore(alertDiv, container.firstChild);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Initialize Socket.IO connection
let socket = null;
function initSocket() {
    if (typeof io !== 'undefined') {
        socket = io();
        
        socket.on('connect', () => {
            console.log('Connected to server');
        });
        
        socket.on('detection_progress', (data) => {
            if (window.handleDetectionProgress) {
                window.handleDetectionProgress(data);
            }
        });
        
        socket.on('new_alert', (data) => {
            if (window.handleNewAlert) {
                window.handleNewAlert(data);
            }
        });
        
        socket.on('disconnect', () => {
            console.log('Disconnected from server');
        });
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initSocket();
    
    // Update user info in navbar
    const user = getUser();
    if (user) {
        const userNav = document.getElementById('user-nav');
        if (userNav) {
            userNav.innerHTML = `
                <li class="nav-item dropdown">
                    <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                        ${user.username}
                    </a>
                    <ul class="dropdown-menu">
                        ${user.is_admin ? '<li><a class="dropdown-item" href="/admin">Admin Dashboard</a></li>' : ''}
                        <li><hr class="dropdown-divider"></li>
                        <li><a class="dropdown-item" href="#" onclick="logout()">Logout</a></li>
                    </ul>
                </li>
            `;
        }
    }
});

// Logout function
function logout() {
    removeToken();
    window.location.href = '/login';
}

// Export functions for use in other scripts
window.deepsecure = {
    apiRequest,
    getToken,
    setToken,
    removeToken,
    getUser,
    setUser,
    checkAuth,
    requireAuth,
    formatDate,
    formatPercent,
    showNotification
};

