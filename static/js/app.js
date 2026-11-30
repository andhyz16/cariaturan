// Kitab Air & Regulasi - Client Application

let currentQuery = "";
let currentDocType = "Semua";
let currentDocId = "";
let debounceTimer = null;
let currentModalArticle = null;

// DOM Elements
const searchInput = document.getElementById("searchInput");
const btnClearSearch = document.getElementById("btnClearSearch");
const searchSpinner = document.getElementById("searchSpinner");
const resultsContainer = document.getElementById("resultsContainer");
const emptyState = document.getElementById("emptyState");
const resultsCount = document.getElementById("resultsCount");
const filterPills = document.querySelectorAll(".filter-pill");
const filterDocSelect = document.getElementById("filterDocSelect");
const statsSummary = document.getElementById("statsSummary");
const statDocCount = document.getElementById("statDocCount");
const statArticleCount = document.getElementById("statArticleCount");

// Modals
const docsModal = document.getElementById("docsModal");
const btnOpenDocs = document.getElementById("btnOpenDocs");
const btnCloseDocsModal = document.getElementById("btnCloseDocsModal");
const btnCloseDocsModal2 = document.getElementById("btnCloseDocsModal2");
const btnEmptyUpload = document.getElementById("btnEmptyUpload");
const docsTableBody = document.getElementById("docsTableBody");
const pdfFileInput = document.getElementById("pdfFileInput");
const uploadStatusBox = document.getElementById("uploadStatusBox");
const uploadStatusText = document.getElementById("uploadStatusText");
const uploadStatusIcon = document.getElementById("uploadStatusIcon");

const articleModal = document.getElementById("articleModal");
const btnCloseArticleModal = document.getElementById("btnCloseArticleModal");
const modalDocBadge = document.getElementById("modalDocBadge");
const modalPasalTitle = document.getElementById("modalPasalTitle");
const modalDocTitle = document.getElementById("modalDocTitle");
const modalBabTitle = document.getElementById("modalBabTitle");
const modalContent = document.getElementById("modalContent");
const modalPageInfo = document.getElementById("modalPageInfo");
const modalPdfLink = document.getElementById("modalPdfLink");
const btnCopyModalPasal = document.getElementById("btnCopyModalPasal");
const toast = document.getElementById("toast");
const toastMsg = document.getElementById("toastMsg");

// Initialize application
document.addEventListener("DOMContentLoaded", () => {
    lucide.createIcons();
    fetchStats();
    fetchDocumentsList();
    performSearch(); // initial load

    // Listeners
    searchInput.addEventListener("input", onSearchInput);
    btnClearSearch.addEventListener("click", clearSearch);

    // Filter pills
    filterPills.forEach(pill => {
        pill.addEventListener("click", () => {
            filterPills.forEach(p => {
                p.classList.remove("active", "bg-sky-600", "text-white");
                p.classList.add("bg-white", "text-slate-700", "hover:bg-slate-100");
            });
            pill.classList.add("active", "bg-sky-600", "text-white");
            pill.classList.remove("bg-white", "text-slate-700", "hover:bg-slate-100");

            currentDocType = pill.getAttribute("data-type");
            performSearch();
        });
    });

    // Document select filter
    filterDocSelect.addEventListener("change", (e) => {
        currentDocId = e.target.value;
        performSearch();
    });

    // Quick tag pills
    document.querySelectorAll(".quick-tag").forEach(tag => {
        tag.addEventListener("click", () => {
            searchInput.value = tag.textContent.trim();
            btnClearSearch.classList.remove("hidden");
            performSearch();
            searchInput.focus();
        });
    });

    // Modal docs controls
    btnOpenDocs.addEventListener("click", openDocsModal);
    btnEmptyUpload.addEventListener("click", openDocsModal);
    btnCloseDocsModal.addEventListener("click", closeDocsModal);
    btnCloseDocsModal2.addEventListener("click", closeDocsModal);

    // Modal article controls
    btnCloseArticleModal.addEventListener("click", closeArticleModal);
    btnCopyModalPasal.addEventListener("click", copyModalPasalText);

    // File upload
    pdfFileInput.addEventListener("change", handleFileUpload);
});

// Search input debounce handler
function onSearchInput(e) {
    const val = e.target.value.trim();
    if (val.length > 0) {
        btnClearSearch.classList.remove("hidden");
    } else {
        btnClearSearch.classList.add("hidden");
    }

    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
        performSearch();
    }, 120);
}

function clearSearch() {
    searchInput.value = "";
    btnClearSearch.classList.add("hidden");
    performSearch();
    searchInput.focus();
}

// Perform search request
async function performSearch() {
    currentQuery = searchInput.value.trim();

    // Jika belum ada ketikan pencarian, kosongkan hasil
    if (!currentQuery) {
        resultsContainer.innerHTML = `
            <div class="text-center py-16 px-4 bg-white rounded-2xl border border-slate-200 shadow-2xs">
                <div class="w-16 h-16 rounded-full bg-sky-50 text-sky-600 flex items-center justify-center mx-auto mb-4 border border-sky-100">
                    <i data-lucide="search" class="w-8 h-8"></i>
                </div>
                <h3 class="text-base font-bold text-slate-800 mb-1">Mulai Pencarian Aturan</h3>
                <p class="text-xs text-slate-500 max-w-md mx-auto">
                    Ketik kata kunci, masalah, atau nomor pasal di kolom pencarian di atas untuk langsung menampilkan aturan dan pasal terkait.
                </p>
            </div>
        `;
        resultsCount.textContent = "Ketik kata kunci untuk mencari aturan";
        emptyState.classList.add("hidden");
        searchSpinner.classList.add("hidden");
        lucide.createIcons();
        return;
    }

    searchSpinner.classList.remove("hidden");

    let url = `/api/search?q=${encodeURIComponent(currentQuery)}`;
    if (currentDocType && currentDocType !== "Semua") {
        url += `&doc_type=${encodeURIComponent(currentDocType)}`;
    }
    if (currentDocId) {
        url += `&doc_id=${encodeURIComponent(currentDocId)}`;
    }

    try {
        const res = await fetch(url);
        const data = await res.json();
        renderResults(data);
    } catch (err) {
        console.error("Gagal melakukan pencarian:", err);
    } finally {
        searchSpinner.classList.add("hidden");
    }
}

// Render search results
function renderResults(data) {
    const { total, results, query } = data;
    resultsContainer.innerHTML = "";

    if (total === 0) {
        resultsCount.textContent = "0 hasil ditemukan";
        emptyState.classList.remove("hidden");
        return;
    }

    emptyState.classList.add("hidden");
    resultsCount.innerHTML = `Ditemukan <strong>${total}</strong> pasal / aturan terkait${query ? ` untuk "<em>${escapeHtml(query)}</em>"` : ""}`;

    results.forEach(item => {
        const card = document.createElement("div");
        card.className = "result-card bg-white rounded-xl border border-slate-200 p-5 shadow-xs hover:border-sky-300";

        let badgeColor = "bg-sky-100 text-sky-800 border-sky-200";
        if (item.doc_type === "PP") badgeColor = "bg-emerald-100 text-emerald-800 border-emerald-200";
        else if (item.doc_type === "Perpres") badgeColor = "bg-purple-100 text-purple-800 border-purple-200";
        else if (item.doc_type === "Permen") badgeColor = "bg-amber-100 text-amber-800 border-amber-200";

        const pageNum = item.page_start || 1;
        const pdfUrl = item.filename ? `/uploads/${encodeURIComponent(item.filename)}#page=${pageNum}` : null;

        card.innerHTML = `
            <div class="flex flex-col sm:flex-row sm:items-start justify-between gap-3 mb-3">
                <div>
                    <div class="flex flex-wrap items-center gap-2 mb-1">
                        <span class="text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${badgeColor}">
                            ${item.doc_type}
                        </span>
                        <span class="text-xs font-semibold text-slate-800">
                            ${escapeHtml(item.short_title || item.doc_title)}
                        </span>
                        <span class="text-xs text-slate-400">•</span>
                        <span class="text-xs text-slate-500 font-medium">
                            ${escapeHtml(item.bab || "")}
                        </span>
                    </div>
                    <h3 class="text-base font-bold text-slate-900 flex items-center gap-2">
                        <span class="text-sky-700">${escapeHtml(item.pasal_number)}</span>
                    </h3>
                </div>

                <div class="flex items-center gap-2 self-start">
                    <span class="inline-flex items-center gap-1.5 text-xs font-bold text-sky-700 bg-sky-50 px-3 py-1 rounded-lg border border-sky-200 shadow-2xs">
                        <i data-lucide="book-open" class="w-3.5 h-3.5"></i>
                        <span>Halaman ${pageNum}</span>
                    </span>
                </div>
            </div>

            <!-- Snippet Text -->
            <div class="text-sm text-slate-700 leading-relaxed mb-4 pl-3 border-l-2 border-sky-400 bg-slate-50/50 py-1.5 rounded-r">
                ${item.snippet}
            </div>

            <!-- Card Actions -->
            <div class="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-100 text-xs">
                <p class="text-slate-400 truncate max-w-sm" title="${escapeHtml(item.doc_title)}">
                    ${escapeHtml(item.doc_title)}
                </p>

                <div class="flex items-center gap-2">
                    ${pdfUrl ? `
                        <a href="${pdfUrl}" target="_blank" class="inline-flex items-center gap-1.5 bg-emerald-600 hover:bg-emerald-700 text-white font-medium px-3 py-1.5 rounded-lg transition shadow-2xs" title="Buka PDF langsung di Halaman ${pageNum}">
                            <i data-lucide="file-text" class="w-3.5 h-3.5"></i>
                            <span>Buka PDF (Hal. ${pageNum})</span>
                        </a>
                    ` : ''}
                    <button class="btn-copy inline-flex items-center gap-1.5 text-slate-600 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 font-medium px-2.5 py-1.5 rounded-lg transition" title="Salin teks pasal">
                        <i data-lucide="copy" class="w-3.5 h-3.5"></i>
                        <span>Salin</span>
                    </button>
                    <button class="btn-view inline-flex items-center gap-1.5 bg-sky-600 hover:bg-sky-700 text-white font-medium px-3 py-1.5 rounded-lg transition shadow-2xs">
                        <i data-lucide="eye" class="w-3.5 h-3.5"></i>
                        <span>Lihat Lengkap</span>
                    </button>
                </div>
            </div>
        `;

        card.querySelector(".btn-view").addEventListener("click", () => openArticleModal(item));
        card.querySelector(".btn-copy").addEventListener("click", () => copyCitation(item));

        resultsContainer.appendChild(card);
    });

    lucide.createIcons();
}

// Modal Article detail
function openArticleModal(item) {
    currentModalArticle = item;
    const pageNum = item.page_start || 1;

    modalDocBadge.textContent = item.doc_type;
    modalPasalTitle.textContent = item.pasal_number;
    modalDocTitle.textContent = item.doc_title;
    modalBabTitle.textContent = item.bab || "";
    modalContent.innerHTML = item.highlighted_content || escapeHtml(item.full_content);
    modalPageInfo.innerHTML = `<strong>📖 Halaman ${pageNum}</strong> • Berkas: <em>${escapeHtml(item.filename)}</em>`;

    if (item.filename) {
        modalPdfLink.href = `/uploads/${encodeURIComponent(item.filename)}#page=${pageNum}`;
        modalPdfLink.innerHTML = `<i data-lucide="external-link" class="w-4 h-4"></i> Buka PDF Langsung di Halaman ${pageNum}`;
        modalPdfLink.classList.remove("hidden");
    } else {
        modalPdfLink.classList.add("hidden");
    }

    articleModal.classList.remove("hidden");
    lucide.createIcons();
}

function closeArticleModal() {
    articleModal.classList.add("hidden");
}

function copyModalPasalText() {
    if (!currentModalArticle) return;
    copyCitation(currentModalArticle);
}

function copyCitation(item) {
    const pageNum = item.page_start || 1;
    const textToCopy = `[${item.pasal_number} - ${item.doc_title} (Halaman ${pageNum})]\n\n"${item.full_content}"`;
    navigator.clipboard.writeText(textToCopy).then(() => {
        showToast(`Bunyi ${item.pasal_number} berhasil disalin!`);
    });
}

function showToast(msg) {
    toastMsg.textContent = msg;
    toast.classList.remove("hidden");
    setTimeout(() => {
        toast.classList.add("hidden");
    }, 2500);
}

// Stats & Document list
async function fetchStats() {
    try {
        const res = await fetch("/api/stats");
        const data = await res.json();
        statDocCount.textContent = data.total_documents;
        statArticleCount.textContent = data.total_articles;
    } catch (e) {
        console.error(e);
    }
}

async function fetchDocumentsList() {
    try {
        const res = await fetch("/api/documents");
        const data = await res.json();
        const docs = data.documents;

        filterDocSelect.innerHTML = `<option value="">Semua Dokumen</option>`;
        docs.forEach(doc => {
            const opt = document.createElement("option");
            opt.value = doc.id;
            opt.textContent = `${doc.short_title || doc.title} (${doc.pasal_count} pasal)`;
            filterDocSelect.appendChild(opt);
        });

        docsTableBody.innerHTML = "";
        if (docs.length === 0) {
            docsTableBody.innerHTML = `<tr><td colspan="5" class="p-4 text-center text-slate-400">Belum ada dokumen yang diunggah.</td></tr>`;
            return;
        }

        docs.forEach(doc => {
            const tr = document.createElement("tr");
            tr.className = "hover:bg-slate-50 transition";
            tr.innerHTML = `
                <td class="p-3">
                    <div class="font-semibold text-slate-900">${escapeHtml(doc.title)}</div>
                    <div class="text-[11px] text-slate-400">${escapeHtml(doc.filename)}</div>
                </td>
                <td class="p-3">
                    <span class="px-2 py-0.5 rounded font-semibold text-[11px] bg-slate-100 text-slate-700">
                        ${doc.doc_type}
                    </span>
                </td>
                <td class="p-3 font-semibold text-sky-700">${doc.pasal_count} Pasal</td>
                <td class="p-3 font-medium">${doc.page_count} Hal</td>
                <td class="p-3 text-right">
                    <button class="btn-del-doc text-red-600 hover:text-red-800 p-1 rounded hover:bg-red-50 transition" title="Hapus Dokumen" data-id="${doc.id}">
                        <i data-lucide="trash-2" class="w-4 h-4"></i>
                    </button>
                </td>
            `;

            tr.querySelector(".btn-del-doc").addEventListener("click", () => deleteDocument(doc.id, doc.title));
            docsTableBody.appendChild(tr);
        });

        lucide.createIcons();
    } catch (e) {
        console.error("Gagal memuat dokumen:", e);
    }
}

// Upload PDF
async function handleFileUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        alert("File harus berformat PDF.");
        return;
    }

    uploadStatusBox.className = "p-4 rounded-xl text-xs flex items-center gap-3 bg-sky-50 border border-sky-200 text-sky-900";
    uploadStatusBox.classList.remove("hidden");
    uploadStatusIcon.innerHTML = `<i data-lucide="loader-2" class="w-5 h-5 text-sky-600 animate-spin"></i>`;
    uploadStatusText.textContent = `Sedang mengekstrak dan mengindeks seluruh pasal dari "${file.name}"...`;
    lucide.createIcons();

    const formData = new FormData();
    formData.append("file", file);

    try {
        const res = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });

        const result = await res.json();
        if (res.ok) {
            uploadStatusBox.className = "p-4 rounded-xl text-xs flex items-center gap-3 bg-emerald-50 border border-emerald-200 text-emerald-900";
            uploadStatusIcon.innerHTML = `<i data-lucide="check-circle" class="w-5 h-5 text-emerald-600"></i>`;
            uploadStatusText.textContent = `Sukses! ${result.message} Dokumen siap dicari.`;

            pdfFileInput.value = "";
            fetchStats();
            fetchDocumentsList();
            performSearch();
        } else {
            uploadStatusBox.className = "p-4 rounded-xl text-xs flex items-center gap-3 bg-red-50 border border-red-200 text-red-900";
            uploadStatusIcon.innerHTML = `<i data-lucide="alert-triangle" class="w-5 h-5 text-red-600"></i>`;
            uploadStatusText.textContent = `Gagal: ${result.detail || "Terjadi kesalahan"}`;
        }
    } catch (err) {
        uploadStatusBox.className = "p-4 rounded-xl text-xs flex items-center gap-3 bg-red-50 border border-red-200 text-red-900";
        uploadStatusIcon.innerHTML = `<i data-lucide="alert-triangle" class="w-5 h-5 text-red-600"></i>`;
        uploadStatusText.textContent = `Gagal upload: ${err.message}`;
    } finally {
        lucide.createIcons();
    }
}

// Delete document
async function deleteDocument(docId, title) {
    if (!confirm(`Apakah Anda yakin ingin menghapus dokumen "${title}" beserta seluruh pasalnya?`)) {
        return;
    }

    try {
        const res = await fetch(`/api/documents/${docId}`, { method: "DELETE" });
        if (res.ok) {
            showToast("Dokumen berhasil dihapus!");
            fetchStats();
            fetchDocumentsList();
            performSearch();
        } else {
            alert("Gagal menghapus dokumen.");
        }
    } catch (e) {
        console.error(e);
    }
}

function openDocsModal() {
    docsModal.classList.remove("hidden");
    uploadStatusBox.classList.add("hidden");
    fetchDocumentsList();
}

function closeDocsModal() {
    docsModal.classList.add("hidden");
}

function escapeHtml(text) {
    if (!text) return "";
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
