console.log("app.js loaded");

const API = "http://127.0.0.1:8000";

/* ---------------- REGISTER ---------------- */
async function register() {
    const username = document.getElementById("reg-username").value;
    const email = document.getElementById("reg-email").value;
    const password = document.getElementById("reg-password").value;

    try {
        const response = await fetch(`${API}/api/auth/register`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "User already exists");
            return;
        }

        alert("🎉 Registered successfully! Please login.");
        window.location.href = "login.html";

    } catch (err) {
        alert("Server not reachable");
        console.error(err);
    }
}

/* ---------------- LOGIN ---------------- */
async function login() {
    const username = document.getElementById("login-username").value.trim();
    const password = document.getElementById("login-password").value.trim();

    if (!username || !password) {
        alert("Please enter username and password");
        return;
    }

    const formData = new URLSearchParams();
    formData.append("username", username);
    formData.append("password", password);

    const response = await fetch(`${API}/api/auth/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: formData
    });

    if (!response.ok) {
        alert("Invalid username or password");
        return;
    }

    const data = await response.json();
    localStorage.setItem("token", data.access_token);

    window.location.href = "dashboard.html";
}

/* ---------------- LOGOUT ---------------- */
function logout() {
    localStorage.removeItem("token");
    window.location.href = "login.html";
}

/* ---------------- LOAD SWEETS ---------------- */
async function loadSweets() {
    const token = localStorage.getItem("token");
    const container = document.getElementById("sweets");

    if (!container) return; // safety guard

    const res = await fetch(`${API}/api/sweets`, {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    const sweets = await res.json();

    container.innerHTML = ""; // ✅ CRITICAL LINE (prevents duplicates)

     sweets.forEach(sweet => {
        const card = document.createElement("div");
        card.className = "sweet-card";

        card.innerHTML = `
            <h3>${sweet.name}</h3>
            <p class="price">₹${sweet.price}</p>
            <p class="stock">Stock: ${sweet.quantity}</p>
            <button class="purchase-btn"
                onclick="purchaseSweet(${sweet.id})"
                ${sweet.quantity === 0 ? "disabled" : ""}>
                ${sweet.quantity === 0 ? "Out of Stock" : "Purchase"}
            </button>
        `;

        container.appendChild(card);
    });
}


/* ---------------- PURCHASE ---------------- */
async function purchaseSweet(id) {
    const token = localStorage.getItem("token");

    const response = await fetch(`${API}/api/sweets/${id}/purchase`, {
        method: "POST",
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    if (!response.ok) {
        alert("Purchase failed");
        return;
    }

    alert("🎉 Sweet purchased!");
    loadSweets();
}

/* ---------------- AUTO LOAD DASHBOARD ---------------- */
// document.addEventListener("DOMContentLoaded", () => {
//     if (window.location.pathname.includes("dashboard.html")) {
//         loadSweets(); // ✅ CALLED ONLY ONCE
//     }
// });

function goToRegister() {
    window.location.href = "index.html";
}
