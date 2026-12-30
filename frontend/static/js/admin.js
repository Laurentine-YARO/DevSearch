
const API_BASE = "";

const loginSection = document.getElementById("login-section");
const dashboardSection = document.getElementById("dashboard-section");
const loginForm = document.getElementById("login-form");

let accessToken = sessionStorage.getItem("devsearch_token");

function afficherTableauDeBord() {
    loginSection.classList.add("hidden");
    dashboardSection.classList.remove("hidden");
    chargerStatistiques();
}

function afficherConnexion() {
    dashboardSection.classList.add("hidden");
    loginSection.classList.remove("hidden");
}

async function connexion(event) {
    event.preventDefault();

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;
    const message = document.getElementById("login-message");
    const button = document.getElementById("login-button");

    message.textContent = "";
    button.disabled = true;
    button.textContent = "Connexion...";

    const formData = new URLSearchParams();
    formData.append("username", username);
    formData.append("password", password);

    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded"
            },
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Identifiants incorrects.");
        }

        accessToken = data.access_token;
        sessionStorage.setItem("devsearch_token", accessToken);

        afficherTableauDeBord();

    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Se connecter";
    }
}

async function requeteAdmin(url, options = {}) {
    const response = await fetch(`${API_BASE}${url}`, {
        ...options,
        headers: {
            ...(options.headers || {}),
            "Authorization": `Bearer ${accessToken}`
        }
    });

    if (response.status === 401) {
        deconnexion();
        throw new Error("Session expirée. Veuillez vous reconnecter.");
    }

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Une erreur est survenue.");
    }

    return data;
}

async function chargerStatistiques() {
    const message = document.getElementById("admin-message");

    try {
        const stats = await requeteAdmin("/admin/stats");

        document.getElementById("stat-documents").textContent =
            stats.documents ?? 0;

        document.getElementById("stat-pdf").textContent =
            stats.pdf ?? 0;

        document.getElementById("stat-html").textContent =
            stats.html ?? 0;

        document.getElementById("stat-sources").textContent =
            stats.sources_actives ?? 0;

        document.getElementById("stat-categories").textContent =
            stats.categories ?? 0;

        document.getElementById("stat-technologies").textContent =
            stats.technologies ?? 0;

        message.textContent = "";

    } catch (error) {
        message.textContent = error.message;
    }
}

async function lancerAction(url, buttonId, texteInitial) {
    const button = document.getElementById(buttonId);
    const message = document.getElementById("admin-message");

    button.disabled = true;
    button.textContent = "Opération en cours...";
    message.textContent = "";

    try {
        const result = await requeteAdmin(url, {
            method: "POST"
        });

        message.textContent = result.message || "Opération lancée.";
    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = texteInitial;
    }
}

function deconnexion() {
    sessionStorage.removeItem("devsearch_token");
    accessToken = null;
    afficherConnexion();
}

loginForm.addEventListener("submit", connexion);

document.getElementById("logout-button").addEventListener(
    "click",
    deconnexion
);

document.getElementById("reindex-button").addEventListener(
    "click",
    () => lancerAction(
        "/admin/reindex",
        "reindex-button",
        "Reconstruire l'index"
    )
);

document.getElementById("crawl-button").addEventListener(
    "click",
    () => lancerAction(
        "/admin/crawl",
        "crawl-button",
        "Lancer la collecte"
    )
);

// Vérifier la session déjà ouverte
if (accessToken) {
    afficherTableauDeBord();
} else {
    afficherConnexion();
}
