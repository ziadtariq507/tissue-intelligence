const API_BASE = window.location.origin;
let authToken = localStorage.getItem("tissue_token");

function showApp() {
  document.getElementById("loginScreen").style.display = "none";
  document.getElementById("mainApp").style.display = "flex";
  const nameEl = document.querySelector(".user-info strong");
  const roleEl = document.querySelector(".user-info span");
  if (nameEl) nameEl.textContent = localStorage.getItem("tissue_username") || "User";
  if (roleEl) roleEl.textContent = localStorage.getItem("tissue_role") || "employee";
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
    const res = await fetch(`${API_BASE}/token`, { method: "POST", body: formData });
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
    document.getElementById("loginError").textContent = e.message || "Cannot connect to server.";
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

if (authToken) {
  showApp();
} else {
  showLogin();
}

function logout() {
  localStorage.removeItem("tissue_token");
  localStorage.removeItem("tissue_username");
  localStorage.removeItem("tissue_role");
  authToken = null;
  showLogin();
}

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

function initCharts() {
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
        plugins: { legend: { labels: { color: '#e8eef7' } } },
        scales: {
          x: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } },
          y: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } }
        }
      }
    });
  }

  const shipCtx = document.getElementById('shippingChart');
  if (shipCtx) {
    new Chart(shipCtx, {
      type: 'bar',
      data: {
        labels: ['China→UK', 'Egypt→UK', 'Turkey→UK', 'Brazil→UK'],
        datasets: [{ label: '40ft FCL (DEMO USD)', data: [1850, 1420, 1680, 2100], backgroundColor: '#2563eb' }]
      },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#e8eef7' } } },
        scales: {
          x: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } },
          y: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } }
        }
      }
    });
  }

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
        plugins: { legend: { labels: { color: '#e8eef7' } } },
        scales: {
          x: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } },
          y: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } }
        }
      }
    });
  }

  const energyCtx = document.getElementById('energyChart');
  if (energyCtx) {
    new Chart(energyCtx, {
      type: 'line',
      data: {
        labels: ['W1', 'W2', 'W3', 'W4', 'W5', 'W6'],
        datasets: [
          { label: 'TTF Gas (DEMO)', data: [34, 33, 32, 33, 32, 31], borderColor: '#f59e0b', tension: 0.3 },
          { label: 'UK Electricity (DEMO)', data: [78, 76, 75, 77, 74, 75], borderColor: '#3b82f6', tension: 0.3 }
        ]
      },
      options: { responsive: true, plugins: { legend: { labels: { color: '#e8eef7' } } }, scales: { x: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } }, y: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } } } }
    });
  }

  const shipDetail = document.getElementById('shippingDetailChart');
  if (shipDetail) {
    new Chart(shipDetail, {
      type: 'bar',
      data: {
        labels: ['China→UK', 'Turkey→UK', 'Egypt→UK', 'Brazil→UK'],
        datasets: [{ label: '40ft FCL USD (DEMO)', data: [1850, 1680, 1420, 2100], backgroundColor: '#2563eb' }]
      },
      options: { responsive: true, plugins: { legend: { labels: { color: '#e8eef7' } } }, scales: { x: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } }, y: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } } } }
    });
  }

  const hist = document.getElementById('historicalChart');
  if (hist) {
    new Chart(hist, {
      type: 'line',
      data: {
        labels: ['Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        datasets: [
          { label: 'BHKP (DEMO)', data: [510, 515, 520, 525, 530, 528], borderColor: '#3b82f6', tension: 0.3 },
          { label: 'NBSK (DEMO)', data: [670, 675, 680, 685, 690, 692], borderColor: '#f59e0b', tension: 0.3 }
        ]
      },
      options: { responsive: true, plugins: { legend: { labels: { color: '#e8eef7' } } }, scales: { x: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } }, y: { ticks: { color: '#9db0c9' }, grid: { color: '#2a4060' } } } }
    });
  }
}

function sendAssistantMessage() {
  const input = document.getElementById('assistantInput');
  const chat = document.getElementById('chatWindow');
  if (!input || !input.value.trim()) return;
  const userMsg = document.createElement('div');
  userMsg.className = 'message';
  userMsg.style.background = '#1e3a5f';
  userMsg.style.marginLeft = 'auto';
  userMsg.style.marginBottom = '8px';
  userMsg.style.padding = '10px 14px';
  userMsg.style.borderRadius = '8px';
  userMsg.textContent = input.value;
  chat.appendChild(userMsg);
  const reply = document.createElement('div');
  reply.className = 'message system';
  reply.style.background = '#1b314d';
  reply.style.padding = '10px 14px';
  reply.style.borderRadius = '8px';
  reply.style.marginBottom = '8px';
  reply.innerHTML = '<strong>Assistant:</strong> This is a demonstration response. In the full platform answers are drawn from stored daily reports with sources.<br><span class="demo-label">DEMO RESPONSE</span>';
  chat.appendChild(reply);
  input.value = '';
  chat.scrollTop = chat.scrollHeight;
}

document.addEventListener('DOMContentLoaded', initCharts);
