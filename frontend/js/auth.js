// Helper to display API responses to the user
function showMessage(text, isError = false) {
    const msgBox = document.getElementById('msgBox');
    if (!msgBox) return;
    msgBox.textContent = text;
    msgBox.className = `message ${isError ? 'error' : 'success'}`;
    msgBox.style.display = 'block';
}

// Handle Registration Submit Loop
document.getElementById('registerForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
        const payload = {
            first_name: document.getElementById('firstName').value,
            email: document.getElementById('email').value,
            password: document.getElementById('password').value,
            role: document.getElementById('role').value
        };
        const response = await makeRequest('/register/', 'POST', payload);
        showMessage(response.message);
    } catch (err) {
        showMessage(err.message, true);
    }
});

// Handle Login Submit Loop
document.getElementById('loginForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
        const payload = {
            email: document.getElementById('email').value,
            password: document.getElementById('password').value
        };
        const response = await makeRequest('/login/', 'POST', payload);
        
        // Cache user info locally for context verification on the dashboard page
        localStorage.setItem('userRole', response.role);
        window.location.href = 'dashboard.html';
    } catch (err) {
        showMessage(err.message, true);
    }
});
