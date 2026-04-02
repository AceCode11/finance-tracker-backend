const API_BASE = '/api';
let currentToken = localStorage.getItem('finance_token');
let mode = 'login'; 

// Chart instances
let monthlyChart = null;
let categoryChart = null;

const views = {
    auth: document.getElementById('auth-view'),
    dashboard: document.getElementById('dashboard-view')
};

init();

function init() {
    if (currentToken) {
        showDashboard();
    } else {
        showAuth();
    }
}

// ------ UI Toggles ------
function showDashboard() {
    views.auth.style.display = 'none';
    views.dashboard.style.display = 'block';
    const user = JSON.parse(localStorage.getItem('finance_user'));
    
    if (user) {
        document.getElementById('user-display').innerHTML = `<strong>${user.username}</strong> (${user.role})`;
        
        // Admin Panel
        if (user.role === 'Admin') {
            document.getElementById('admin-panel').style.display = 'block';
            fetchPendingUsers();
        } else {
            document.getElementById('admin-panel').style.display = 'none';
        }

        // Analyst/Admin Charts
        if (user.role === 'Admin' || user.role === 'Analyst') {
            document.getElementById('charts-section').style.display = 'block';
            fetchMonthlyTrends();
            fetchCategoryBreakdown();
        } else {
            document.getElementById('charts-section').style.display = 'none';
        }
    }
    
    fetchSummary();
    fetchTransactions();
}

function showAuth() {
    views.auth.style.display = 'flex';
    views.dashboard.style.display = 'none';
    localStorage.removeItem('finance_token');
    localStorage.removeItem('finance_user');
    currentToken = null;
}

function toggleAuthMode(newMode) {
    mode = newMode;
    document.getElementById('tab-login').classList.toggle('active', mode === 'login');
    document.getElementById('tab-signup').classList.toggle('active', mode === 'signup');
    
    const emailInput = document.getElementById('email');
    const roleSelect = document.getElementById('role-select');
    
    emailInput.style.display = mode === 'signup' ? 'block' : 'none';
    roleSelect.style.display = mode === 'signup' ? 'block' : 'none';
    
    document.getElementById('btn-submit').textContent = mode === 'login' ? 'Login' : 'Sign Up';
    document.getElementById('auth-message').textContent = '';
}

function showAddTransaction() { document.getElementById('add-panel').style.display = 'block'; document.getElementById('add-panel').scrollIntoView({behavior: 'smooth'}); }
function hideAddTransaction() { document.getElementById('add-panel').style.display = 'none'; document.getElementById('transaction-form').reset(); }
function showChangePassword() { document.getElementById('password-overlay').style.display = 'flex'; }
function hideChangePassword() { document.getElementById('password-overlay').style.display = 'none'; document.getElementById('password-form').reset(); }

// ------ API Wrapper ------
async function apiCall(endpoint, options = {}) {
    const headers = { 'Content-Type': 'application/json' };
    if (currentToken) headers['Authorization'] = `Bearer ${currentToken}`;

    const res = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
    
    if ((res.status === 401 || res.status === 403) && !endpoint.includes('/auth/')) {
        showAuth();
        throw new Error("Session expired or unauthorized");
    }
    
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || 'API Error');
    return data;
}

// ------ Auth Handlers ------
document.getElementById('auth-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('btn-submit');
    const msg = document.getElementById('auth-message');
    btn.disabled = true; msg.textContent = 'Processing...';

    const payload = {
        username: document.getElementById('username').value,
        password: document.getElementById('password').value
    };
    
    let endpoint = '/auth/login';
    if (mode === 'signup') {
        payload.email = document.getElementById('email').value;
        payload.role = document.getElementById('role-select').value;
        endpoint = '/auth/signup';
    }

    try {
        const response = await apiCall(endpoint, { method: 'POST', body: JSON.stringify(payload) });

        if (response.token) {
            currentToken = response.token;
            localStorage.setItem('finance_token', response.token);
            localStorage.setItem('finance_user', JSON.stringify(response.user));
            showDashboard();
        } else {
            msg.textContent = response.message;
            msg.className = 'msg green';
            if (mode === 'signup') toggleAuthMode('login');
        }
    } catch (err) {
        msg.textContent = err.message;
        msg.className = 'msg red';
    } finally {
        btn.disabled = false;
    }
});

function logout() { showAuth(); }

document.getElementById('password-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const msg = document.getElementById('password-msg');
    const payload = {
        current_password: document.getElementById('current-pass').value,
        new_password: document.getElementById('new-pass').value
    };

    try {
        await apiCall('/auth/change-password', { method: 'PUT', body: JSON.stringify(payload) });
        alert("Password updated! Please login again.");
        hideChangePassword();
        logout();
    } catch (err) {
        msg.textContent = err.message;
        msg.className = 'msg red';
    }
});

// ------ Analytics & Charts ------
async function fetchSummary() {
    try {
        const data = await apiCall('/analytics/summary');
        document.getElementById('total-income').textContent = formatCurrency(data.total_income);
        document.getElementById('total-expense').textContent = formatCurrency(data.total_expense);
        const bal = document.getElementById('current-balance');
        bal.textContent = formatCurrency(data.current_balance);
        bal.className = 'value ' + (data.current_balance >= 0 ? 'green' : 'red');
    } catch (e) { console.error(e); }
}

async function fetchMonthlyTrends() {
    try {
        const data = await apiCall('/analytics/monthly-trends');
        const labels = data.monthly_data.map(d => d.month);
        const income = data.monthly_data.map(d => d.income);
        const expense = data.monthly_data.map(d => d.expense);

        if (monthlyChart) monthlyChart.destroy();
        
        const ctx = document.getElementById('monthly-chart').getContext('2d');
        monthlyChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels,
                datasets: [
                    { label: 'Income', data: income, borderColor: '#16a34a', tension: 0.3, fill: false },
                    { label: 'Expenses', data: expense, borderColor: '#dc2626', tension: 0.3, fill: false }
                ]
            },
            options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
        });
    } catch (e) { console.error(e); }
}

async function fetchCategoryBreakdown() {
    const type = document.getElementById('breakdown-type').value;
    try {
        const data = await apiCall(`/analytics/category-breakdown/${type}`);
        const labels = data.breakdown.map(b => b.category);
        const values = data.breakdown.map(b => b.total);

        if (categoryChart) categoryChart.destroy();

        const ctx = document.getElementById('category-chart').getContext('2d');
        categoryChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels,
                datasets: [{
                    data: values,
                    backgroundColor: ['#4f46e5', '#16a34a', '#dc2626', '#f59e0b', '#06b6d4', '#ec4899', '#8b5cf6']
                }]
            },
            options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
        });
    } catch (e) { console.error(e); }
}

async function fetchTransactions() {
    try {
        const data = await apiCall('/transactions/?per_page=50');
        const list = document.getElementById('transaction-list');
        list.innerHTML = data.items.length === 0 ? '<p class="msg">No records found</p>' : '';
        
        data.items.forEach(t => {
            const isInc = t.type === 'income';
            list.innerHTML += `
                <div class="list-item">
                    <div class="list-item-info">
                        <h4>${t.category}</h4>
                        <span>${t.date} ${t.note ? '• ' + t.note : ''}</span>
                    </div>
                    <div class="list-item-val ${isInc ? 'green' : 'red'}">
                        ${isInc ? '+' : '-'}${formatCurrency(t.amount)}
                    </div>
                </div>
            `;
        });
    } catch (e) { console.error(e); }
}

// ------ Admin ------
async function fetchPendingUsers() {
    try {
        const data = await apiCall('/admin/pending-users');
        const list = document.getElementById('pending-users-list');
        list.innerHTML = data.pending_users.length === 0 ? '<p class="msg">No pending approvals</p>' : '';
        
        data.pending_users.forEach(u => {
            list.innerHTML += `
                <div class="pending-item">
                    <span><strong>${u.username}</strong> (${u.role})</span>
                    <button class="btn-sm" onclick="approveUser(${u.id})">Approve</button>
                </div>
            `;
        });
    } catch (e) { console.error(e); }
}

async function approveUser(id) {
    try {
        await apiCall(`/admin/approve/${id}`, { method: 'PUT' });
        fetchPendingUsers();
    } catch (e) { alert(e.message); }
}

// ------ Transaction Creation ------
document.getElementById('transaction-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        amount: parseFloat(document.getElementById('t-amount').value),
        type: document.getElementById('t-type').value,
        category: document.getElementById('t-category').value,
        date: document.getElementById('t-date').value,
        note: document.getElementById('t-note').value
    };

    try {
        await apiCall('/transactions/', { method: 'POST', body: JSON.stringify(payload) });
        hideAddTransaction();
        showDashboard(); // Refresh all
    } catch (err) { alert(err.message); }
});

async function exportCSV() {
    try {
        const res = await fetch(`${API_BASE}/transactions/?export_csv=true`, {
            headers: { 'Authorization': `Bearer ${currentToken}` }
        });
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url; a.download = 'finance_export.csv'; a.click();
    } catch (e) { alert("Export failed"); }
}

function formatCurrency(val) {
    return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val);
}
