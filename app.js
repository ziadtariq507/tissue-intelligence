// Authentication
const API_BASE = window.location.origin;
let authToken = localStorage.getItem("tissue_token");

function showApp() {
  document.getElementById("loginScreen").style.display = "none";
  document.getElementById("mainApp").style.display = "flex";
  document.querySelector(".user-info strong").textContent = localStorage.getItem("tissue_username") || "User";
  document.querySelector(".user-info span").textContent = localStorage.getItem("tissue_role") || "employee";
}

function showLogin() {
  document.getElementById("loginScreen").style.display = "flex";
  document.getElementById("mainApp").style.display = "none";
}

async function login(username, password) {
  const formData = new FormData();
  formData.append("username", username);
  formData.append("password", password);

  try {
    const res = await fetch(`${API_BASE}/token`, {
      method: "POST",
      body: formData
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Login failed");
    }
    const data = await res.json();
    authToken = data.access_token;
    localStorage.setItem("tissue_token", authToken);
    localStorage.setItem("tissue_username", data.username);
    localStorage.setItem("tissue_role", data.role);
    showApp();
    return true;
  } catch (e) {
    document.getElementById("loginError").textContent = e.message || "Cannot connect to server. Is the backend running on port 8000?";
    return false;
  }
}

document.getElementById("loginForm")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;
  document.getElementById("loginError").textContent = "Signing in...";
  await login(username, password);
});

// Check existing session
if (authToken) {
  showApp();
} else {
  showLogin();
}

// Logout helper (can be called from UI)
function logout() {
  localStorage.removeItem("tissue_token");
  localStorage.removeItem("tissue_username");
  localStorage.removeItem("tissue_role");
  authToken = null;
  showLogin();
}

// Navigation
document.querySelectorAll('.nav-item').forEach(item => {
  item.addEventListener('click', (e) => {
    e.preventDefault();
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    item.classList.add('active');
    const section = item.getAttribute('data-section');
    document.getElementById(section).classList.add('active');
  });
});

// Demo charts (clearly labeled as demonstration)
function initCharts() {
  // Pulp Chart
  const pulpCtx = document.getElementById('pulpChart');
  if (pulpCtx) {
    new Chart(pulpCtx, {
      type: 'line',
      data: {
        labels: ['1 Dec', '3 Dec', '5 Dec', '7 Dec', '9 Dec', '11 Dec', '13 Dec'],
        datasets: [
          { label: 'BHKP (DEMO)', data: [520, 525, 518, 530, 528, 535, 532], borderColor: '#3b82f6', tension: 0.3, fill: false },
          { label: 'BEK (DEMO)', data: [510, 515, 508, 520, 518, 525, 522], borderColor: '#10b981', tension: 0.3, fill: false },
          { label: 'NBSK (DEMO)', data: [680, 685, 678, 690, 688, 695, 692], borderColor: '#f59e0b', tension: 0.3, fill: false }
        ]
      },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#e2e8f0' } } },
        scales: {
          x: { ticks: { color: '#94a3b8' }, grid: { color: '#2d3f57' } },
          y: { ticks: { color: '#94a3b8' }, grid: { color: '#2d3f57' } }
        }
      }
    });
  }

  // Shipping Chart
  const shipCtx = document.getElementById('shippingChart');
  if (shipCtx) {
    new Chart(shipCtx, {
      type: 'bar',
      data: {
        labels: ['China→UK', 'Egypt→UK', 'Turkey→UK', 'Brazil→UK'],
        datasets: [{
          label: '40ft FCL (DEMO USD)',
          data: [1850, 1420, 1680, 2100],
          backgroundColor: '#3b82f6'
        }]
      },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#e2e8f0' } } },
        scales: {
          x: { ticks: { color: '#94a3b8' }, grid: { color: '#2d3f57' } },
          y: { ticks: { color: '#94a3b8' }, grid: { color: '#2d3f57' } }
        }
      }
    });
  }

  // Detail pulp chart if present
  const pulpDetail = document.getElementById('pulpDetailChart');
  if (pulpDetail) {
    new Chart(pulpDetail, {
      type: 'line',
      data: {
        labels: ['W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', 'W8'],
        datasets: [
          { label: 'BHKP China', data: [500, 510, 505, 520, 515, 525, 530, 528], borderColor: '#3b82f6', tension: 0.3 },
          { label: 'BEK Europe', data: [490, 500, 495, 510, 505, 515, 520, 518], borderColor: '#10b981', tension: 0.3 }
        ]
      },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#e2e8f0' } } },
        scales: {
          x: { ticks: { color: '#94a3b8' }, grid: { color: '#2d3f57' } },
          y: { ticks: { color: '#94a3b8' }, grid: { color: '#2d3f57' } }
        }
      }
    });
  }
}

// AI Assistant demo
function sendAssistantMessage() {
  const input = document.getElementById('assistantInput');
  const chat = document.getElementById('chatWindow');
  if (!input.value.trim()) return;

  const userMsg = document.createElement('div');
  userMsg.className = 'message';
  userMsg.style.background = '#1e3a5f';
  userMsg.style.marginLeft = 'auto';
  userMsg.textContent = input.value;
  chat.appendChild(userMsg);

  const reply = document.createElement('div');
  reply.className = 'message system';
  reply.innerHTML = '<strong>Assistant:</strong> This is a demonstration response. In the full platform, answers will be drawn from stored daily reports, price databases, and competitor records with source citations. Example: "Pulp prices are currently being monitored via the daily automation. Latest available data will appear here with links."<br><span class="demo-label">DEMO RESPONSE</span>';
  chat.appendChild(reply);

  input.value = '';
  chat.scrollTop = chat.scrollHeight;
}

// Global search placeholder
document.getElementById('globalSearch')?.addEventListener('input', (e) => {
  console.log('Search:', e.target.value); // Ready for filtering implementation
});

// Initialize on load
document.addEventListener('DOMContentLoaded', () => {
  initCharts();
});

// Competitor search filter
document.getElementById('competitorSearch')?.addEventListener('input', (e) => {
  const term = e.target.value.toLowerCase();
  document.querySelectorAll('#competitorTable tbody tr').forEach(row => {
    row.style.display = row.textContent.toLowerCase().includes(term) ? '' : 'none';
  });
});
