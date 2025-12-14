const API = "http://127.0.0.1:8000";

function login() {
  const u = username.value;
  const p = password.value;

  fetch(`${API}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: `username=${u}&password=${p}`
  })
  .then(r => r.json())
  .then(d => {
    if (d.access_token) {
      localStorage.setItem("token", d.access_token);
      loginPage.classList.add("hidden");
      dashboard.classList.remove("hidden");
      loadSweets();
    } else {
      loginMsg.innerText = "Invalid credentials";
    }
  });
}

function authHeader() {
  return {
    "Authorization": "Bearer " + localStorage.getItem("token")
  };
}

function addSweet() {
  fetch(`${API}/api/admin/sweets?name=${addName.value}&category=${addCategory.value}&price=${addPrice.value}&quantity=${addQty.value}`, {
    method: "POST",
    headers: authHeader()
  }).then(() => {
    addMsg.innerText = "Sweet added successfully";
    loadSweets();
  });
}

function updateSweet() {
  fetch(`${API}/api/admin/sweets/${upId.value}?price=${upPrice.value}&quantity=${upQty.value}`, {
    method: "PUT",
    headers: authHeader()
  }).then(() => updateMsg.innerText = "Sweet updated");
}

function deleteSweet() {
  fetch(`${API}/api/admin/sweets/${delId.value}`, {
    method: "DELETE",
    headers: authHeader()
  }).then(() => deleteMsg.innerText = "Sweet deleted");
}

function loadSweets() {
  fetch(`${API}/api/sweets`)
    .then(r => r.json())
    .then(data => {
      sweetTable.innerHTML = "";
      data.forEach(s => {
        sweetTable.innerHTML += `
          <tr>
            <td>${s.id}</td>
            <td>${s.name}</td>
            <td>${s.category}</td>
            <td>${s.price}</td>
            <td>${s.quantity}</td>
          </tr>`;
      });
    });
}

function logout() {
  localStorage.removeItem("token");
  location.reload();
}

function goToUserSweets() {
  window.location.href = "../dashboard.html";
}

