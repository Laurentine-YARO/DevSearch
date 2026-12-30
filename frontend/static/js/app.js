
const searchForm = document.getElementById("searchForm");
const queryInput = document.getElementById("query");
const languageSelect = document.getElementById("language");
const typeSelect = document.getElementById("documentType");
const sortSelect = document.getElementById("sortBy");

const categorySelect = document.getElementById("category");
const technologySelect = document.getElementById("technology");

const resultsContainer = document.getElementById("results");
const resultCount = document.getElementById("resultCount");
const pagination = document.getElementById("pagination");
const resultsSection = document.getElementById("resultsSection");

const pageSize = 10;

let currentPage = 1;
let currentQuery = "";
let searchController = null;

// ========================================
// 1. CHARGEMENT DES FILTRES
// ========================================

async function loadFilters() {
    try {
        const [categoriesResponse, technologiesResponse] =
            await Promise.all([
                fetch("/filters/categories"),
                fetch("/filters/technologies")
            ]);

        if (!categoriesResponse.ok || !technologiesResponse.ok) {
            throw new Error("Impossible de charger les filtres.");
        }

        const categories = await categoriesResponse.json();
        const technologies = await technologiesResponse.json();

        categorySelect.replaceChildren();
        technologySelect.replaceChildren();

        const categoryDefault = document.createElement("option");
        categoryDefault.value = "";
        categoryDefault.textContent = "Toutes les catégories";
        categorySelect.appendChild(categoryDefault);

        const technologyDefault = document.createElement("option");
        technologyDefault.value = "";
        technologyDefault.textContent = "Toutes les technologies";
        technologySelect.appendChild(technologyDefault);

        categories.forEach(category => {
            const option = document.createElement("option");
            option.value = category.id;
            option.textContent = category.name;
            categorySelect.appendChild(option);
        });

        technologies.forEach(technology => {
            const option = document.createElement("option");
            option.value = technology.id;
            option.textContent = technology.name;
            technologySelect.appendChild(option);
        });

        console.log("Filtres chargés avec succès.");

    } catch (error) {
        console.error("Erreur de chargement des filtres :", error);
    }
}

// ========================================
// 2. RECHERCHE DES DOCUMENTS
// ========================================

async function searchDocuments(page = 1) {
    currentQuery = queryInput.value.trim();

    if (!currentQuery) {
        resultsContainer.replaceChildren();
        pagination.replaceChildren();
        resultCount.textContent =
            "Saisissez un mot-clé pour commencer.";
        queryInput.focus();
        return;
    }

    currentPage = page;

    if (searchController) {
        searchController.abort();
    }

    searchController = new AbortController();

    const params = new URLSearchParams({
        q: currentQuery,
        page: currentPage,
        limit: pageSize,
        sort_by: sortSelect.value
    });

    if (languageSelect.value) {
        params.set("language", languageSelect.value);
    }

    if (typeSelect.value) {
        params.set("document_type", typeSelect.value);
    }

    if (categorySelect.value) {
        params.set("category_id", categorySelect.value);
    }

    if (technologySelect.value) {
        params.set("technology_id", technologySelect.value);
    }

    resultsContainer.replaceChildren();
    pagination.replaceChildren();

    const loading = document.createElement("p");
    loading.className = "empty-state";
    loading.textContent = "Recherche en cours...";
    resultsContainer.appendChild(loading);

    resultCount.textContent = "Chargement des résultats...";

    try {
        const response = await fetch(
            `/search/?${params.toString()}`,
            { signal: searchController.signal }
        );

        if (!response.ok) {
            throw new Error(`Erreur API : ${response.status}`);
        }

        const data = await response.json();

        if (!Array.isArray(data.results)) {
            throw new Error("Réponse de recherche invalide.");
        }

        displayResults(data);
        displayPagination(data.total || 0);

    } catch (error) {
        if (error.name === "AbortError") return;

        console.error("Erreur de recherche :", error);

        resultsContainer.replaceChildren();

        const message = document.createElement("p");
        message.className = "empty-state";
        message.textContent =
            "Une erreur est survenue pendant la recherche.";

        resultsContainer.appendChild(message);
        resultCount.textContent = "Recherche impossible.";
        pagination.replaceChildren();
    }
}

// ========================================
// 3. AFFICHAGE DES RÉSULTATS
// ========================================

function displayResults(data) {
    resultsContainer.replaceChildren();

    const total = data.total || 0;

    resultCount.textContent =
        `${total} résultat(s) trouvé(s) pour « ${data.query || currentQuery} »`;

    if (data.results.length === 0) {
        const empty = document.createElement("div");
        empty.className = "empty-state";

        const title = document.createElement("h3");
        title.textContent = "Aucun résultat trouvé";

        const description = document.createElement("p");
        description.textContent =
            "Essayez d'autres mots-clés ou retirez certains filtres.";

        empty.append(title, description);
        resultsContainer.appendChild(empty);
        return;
    }

    data.results.forEach(doc => {
        const card = document.createElement("article");
        card.className = "result-card";

        const title = document.createElement("h3");
        title.textContent = doc.title || "Document sans titre";

        const url = document.createElement("div");
        url.className = "result-url";
        url.textContent = doc.url || "Adresse non disponible";

        const excerpt = document.createElement("p");
        excerpt.className = "result-excerpt";

        // Affichage sécurisé du texte de l'extrait.
        const cleanExcerpt = document.createElement("div");
        cleanExcerpt.innerHTML = doc.excerpt || "";
        excerpt.textContent =
            cleanExcerpt.textContent || "Aucun extrait disponible.";

        const metadata = document.createElement("div");
        metadata.className = "result-meta";

        const language = document.createElement("span");
        language.textContent =
            doc.language === "fr" ? "Français" :
            doc.language === "en" ? "Anglais" :
            doc.language || "Langue inconnue";

        const type = document.createElement("span");
        type.textContent =
            (doc.document_type || "Document").toUpperCase();

        metadata.append(language, type);

        if (doc.score !== undefined && doc.score !== null) {
            const score = document.createElement("span");
            score.textContent =
                `Pertinence : ${Number(doc.score).toFixed(2)}`;
            metadata.appendChild(score);
        }

        const link = document.createElement("a");
        link.className = "result-link";
        link.textContent = "Consulter la ressource";

        try {
            const target = new URL(doc.url);

            if (["http:", "https:"].includes(target.protocol)) {
                link.href = target.href;
                link.target = "_blank";
                link.rel = "noopener noreferrer";
            } else {
                link.textContent = "Lien non disponible";
            }
        } catch {
            link.textContent = "Lien non disponible";
        }

        card.append(title, url, excerpt, metadata, link);
        resultsContainer.appendChild(card);
    });
}

// ========================================
// 4. PAGINATION
// ========================================

function displayPagination(total) {
    pagination.replaceChildren();

    const totalPages = Math.ceil(total / pageSize);

    if (totalPages <= 1) return;

    const previous = document.createElement("button");
    previous.textContent = "Précédent";
    previous.disabled = currentPage === 1;

    previous.addEventListener("click", () => {
        searchDocuments(currentPage - 1);
    });

    pagination.appendChild(previous);

    for (
        let page = Math.max(1, currentPage - 2);
        page <= Math.min(totalPages, currentPage + 2);
        page++
    ) {
        const button = document.createElement("button");
        button.textContent = page;

        if (page === currentPage) {
            button.classList.add("active");
        }

        button.addEventListener("click", () => {
            searchDocuments(page);
        });

        pagination.appendChild(button);
    }

    const next = document.createElement("button");
    next.textContent = "Suivant";
    next.disabled = currentPage === totalPages;

    next.addEventListener("click", () => {
        searchDocuments(currentPage + 1);
    });

    pagination.appendChild(next);
}

// ========================================
// 5. ÉVÉNEMENTS
// ========================================

searchForm.addEventListener("submit", event => {
    event.preventDefault();
    searchDocuments(1);

    resultsSection.scrollIntoView({
        behavior: "smooth"
    });
});

// Actualisation automatique des quatre filtres.
[
    languageSelect,
    typeSelect,
    categorySelect,
    technologySelect,
    sortSelect
].forEach(select => {
    select.addEventListener("change", () => {
        if (queryInput.value.trim()) {
            searchDocuments(1);
        }
    });
});

// Suggestions de recherche.
document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", () => {
        queryInput.value = button.textContent.trim();
        searchDocuments(1);

        resultsSection.scrollIntoView({
            behavior: "smooth"
        });
    });
});

// ========================================
// 6. INITIALISATION
// ========================================

document.addEventListener("DOMContentLoaded", loadFilters);
