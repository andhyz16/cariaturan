// Kitab Air & Regulasi - FastAPI Client Application (Optimized & Mobile-First)

const SVG = {
    bookOpen: '<svg class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>',
    fileText: '<svg class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    copy: '<svg class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>',
    eye: '<svg class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>',
    trash: '<svg class="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>',
    search: '<svg class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>',
    loader: '<svg class="w-5 h-5 text-sky-600 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 12a9 9 0 1 1-6.219-8.56"/></svg>',
    checkCircle: '<svg class="w-5 h-5 text-emerald-600" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    alertTriangle: '<svg class="w-5 h-5 text-red-600" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'
};

const PAGE_SIZE = 30;
let currentQuery = "";
let currentDocType = "Semua";
let currentDocId = "";
let currentOffset = 0;
let currentTotal = 0;
let debounceTimer = null;
let toastTimer = null;
let searchAbortController = null;
let currentModalArticle = null;

// DOM Elements
const searchInput = document.getElementById("searchInput");
const btnClearSearch = document.getElementById("btnClearSearch");
const searchSpinner = document.getElementById("searchSpinner");
const resultsContainer = document.getElementById("resultsContainer");
const loadMoreWrapper = document.getElementById("loadMoreWrapper");
const btnLoadMore = document.getElementById("btnLoadMore");
const loadMoreRemaining = document.getElementById("loadMoreRemaining");
const emptyState = document.getElementById("emptyState");
const resultsCount = document.getElementById("resultsCount");
const filterPills = document.querySelectorAll(".filter-pill");
const filterDocSelect = document.getElementById("filterDocSelect");
const statDocCount = document.getElementById("statDocCount");
const statArticleCount = document.getElementById("statArticleCount");
const statDocCountMobile = document.getElementById("statDocCountMobile");
const statArticleCountMobile = document.getElementById("statArticleCountMobile");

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

function openModal(modalEl) {
    modalEl.classList.remove("hidden");
    document.body.classList.add("overflow-hidden");
}
function closeModal(modalEl) {
    modalEl.classList.add("hidden");
    const anyOpen = [docsModal, articleModal].some(m => !m.classList.contains("hidden"));
    if (!anyOpen) document.body.classList.remove("overflow-hidden");
}

// Initialize application
document.addEventListener("DOMContentLoaded", () => {
    lucide.createIcons();
    fetchStats();
    fetchDocumentsList();
    showInitialState();

    searchInput.addEventListener("input", onSearchInput);
    searchInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            clearTimeout(debounceTimer);
            performSearch(false);
            searchInput.blur();
        }
    });
    btnClearSearch.addEventListener("click", clearSearch);
    btnLoadMore.addEventListener("click", () => performSearch(true));

    filterPills.forEach(pill => {
        pill.addEventListener("click", () => {
            filterPills.forEach(p => {
                p.classList.remove("active", "bg-sky-600", "text-white", "shadow-xs");
                p.classList.add("bg-white", "text-slate-700", "hover:bg-slate-100", "border", "border-slate-200");
            });
            pill.classList.add("active", "bg-sky-600", "text-white", "shadow-xs");
            pill.classList.remove("bg-white", "text-slate-700", "hover:bg-slate-100", "border", "border-slate-200");

            currentDocType = pill.getAttribute("data-type");
            performSearch(false);
        });
    });

    filterDocSelect.addEventListener("change", (e) => {
        currentDocId = e.target.value;
        performSearch(false);
    });

    document.querySelectorAll(".quick-tag").forEach(tag => {
        tag.addEventListener("click", () => {
            searchInput.value = tag.textContent.trim();
            btnClearSearch.classList.remove("hidden");
            clearTimeout(debounceTimer);
            performSearch(false);
        });
    });

    btnOpenDocs.addEventListener("click", openDocsModal);
    btnEmptyUpload.addEventListener("click", openDocsModal);
    btnCloseDocsModal.addEventListener("click", () => closeModal(docsModal));
    btnCloseDocsModal2.addEventListener("click", () => closeModal(docsModal));

    btnCloseArticleModal.addEventListener("click", () => closeModal(articleModal));
    btnCopyModalPasal.addEventListener("click", copyModalPasalText);

    document.querySelectorAll(".modal-backdrop").forEach(backdrop => {
        backdrop.addEventListener("click", (e) => {
            if (e.target === backdrop) closeModal(backdrop);
        });
    });
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            if (!articleModal.classList.contains("hidden")) closeModal(articleModal);
            else if (!docsModal.classList.contains("hidden")) closeModal(docsModal);
        }
    });

    pdfFileInput.addEventListener("change", handleFileUpload);
});

function onSearchInput(e) {
    const val = e.target.value.trim();
    if (val.length > 0) {
        btnClearSearch.classList.remove("hidden");
    } else {
        btnClearSearch.classList.add("hidden");
        clearTimeout(debounceTimer);
        if (searchAbortController) searchAbortController.abort();
        showInitialState();
        return;
    }

    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
        performSearch(false);
    }, 180);
}

function clearSearch() {
    searchInput.value = "";
    btnClearSearch.classList.add("hidden");
    clearTimeout(debounceTimer);
    if (searchAbortController) searchAbortController.abort();
    showInitialState();
    searchInput.focus();
}

function showInitialState() {
    currentOffset = 0;
    currentTotal = 0;
    loadMoreWrapper.classList.add("hidden");
    emptyState.classList.add("hidden");
    searchSpinner.classList.add("hidden");

    resultsCount.textContent = "Ketik kata kunci untuk mencari aturan";
    resultsContainer.innerHTML = `
        <div class="text-center py-12 sm:py-16 px-4 bg-white rounded-2xl border border-slate-200 shadow-2xs">
            <div class="w-14 h-14 rounded-full bg-sky-50 text-sky-600 flex items-center justify-center mx-auto mb-3 border border-sky-100">
                ${SVG.search}
            </div>
            <h3 class="text-sm sm:text-base font-bold text-slate-800 mb-1">Mulai Pencarian Aturan</h3>
            <p class="text-xs text-slate-500 max-w-md mx-auto leading-relaxed">
                Ketik kata kunci, masalah, atau nomor pasal di kolom pencarian di atas untuk langsung menampilkan aturan dan pasal terkait.
            </p>
        </div>
    `;
}

// Perform search request with AbortController (prevents race condition / lag)
async function performSearch(append = false) {
    currentQuery = searchInput.value.trim();

    if (!currentQuery) {
        showInitialState();
        return;
    }

    if (!append) {
        currentOffset = 0;
    }

    // Cancel any previous in-flight search request
    if (searchAbortController) {
        searchAbortController.abort();
    }
    searchAbortController = new AbortController();

    searchSpinner.classList.remove("hidden");

    let url = `/api/search?q=${encodeURIComponent(currentQuery)}&limit=${PAGE_SIZE}&offset=${currentOffset}`;
    if (currentDocType && currentDocType !== "Semua") {
        url += `&doc_type=${encodeURIComponent(currentDocType)}`;
    }
    if (currentDocId) {
        url += `&doc_id=${encodeURIComponent(currentDocId)}`;
    }

    try {
        const res = await fetch(url, { signal: searchAbortController.signal });
        const data = await res.json();
        renderResults(data, append);
    } catch (err) {
        if (err.name !== "AbortError") {
            console.error("Gagal melakukan pencarian:", err);
        }
    } finally {
        searchSpinner.classList.add("hidden");
    }
}

function renderResults(data, append = false) {
    const { total, results, query } = data;
    currentTotal = total;

    if (!append) {
        resultsContainer.innerHTML = "";
    }

    if (total === 0) {
        resultsCount.textContent = `0 hasil untuk "${query}"`;
        emptyState.classList.remove("hidden");
        loadMoreWrapper.classList.add("hidden");
        return;
    }

    emptyState.classList.add("hidden");
    resultsCount.innerHTML = `Ditemukan <strong class="text-slate-800">${total.toLocaleString("id-ID")}</strong> pasal untuk "<em>${escapeHtml(query)}</em>"`;

    const frag = document.createDocumentFragment();

    results.forEach(item => {
        const card = document.createElement("article");
        card.className = "result-card bg-white rounded-xl border border-slate-200 p-3.5 sm:p-5 shadow-2xs hover:border-sky-300";

        let badgeColor = "bg-sky-100 text-sky-800 border-sky-200";
        if (item.doc_type === "PP") badgeColor = "bg-emerald-100 text-emerald-800 border-emerald-200";
        else if (item.doc_type === "Perpres") badgeColor = "bg-purple-100 text-purple-800 border-purple-200";
        else if (item.doc_type === "Permen") badgeColor = "bg-amber-100 text-amber-800 border-amber-200";

        const pageNum = item.page_start || 1;
        const pdfUrl = item.filename ? `/uploads/${encodeURIComponent(item.filename)}#page=${pageNum}` : null;

        card.innerHTML = `
            <div class="flex items-start justify-between gap-2 mb-2">
                <div class="min-w-0">
                    <div class="flex flex-wrap items-center gap-1.5 mb-1">
                        <span class="text-[10px] sm:text-[11px] font-bold px-2 py-0.5 rounded-full border ${badgeColor}">
                            ${escapeHtml(item.doc_type)}
                        </span>
                        <span class="text-xs font-semibold text-slate-800 break-words">
                            ${escapeHtml(item.short_title || item.doc_title)}
                        </span>
                    </div>
                    <h3 class="text-sm sm:text-base font-bold text-sky-700 leading-snug">
                        ${escapeHtml(item.pasal_number)}
                    </h3>
                    ${item.bab ? `<p class="text-[11px] text-slate-500 font-medium mt-0.5 break-words">${escapeHtml(item.bab)}</p>` : ""}
                </div>

                <span class="shrink-0 inline-flex items-center gap-1 text-[11px] sm:text-xs font-bold text-sky-700 bg-sky-50 px-2.5 py-1 rounded-lg border border-sky-200">
                    ${SVG.bookOpen}
                    <span>Hal. ${pageNum}</span>
                </span>
            </div>

            <div class="text-[13px] sm:text-sm text-slate-700 leading-relaxed mb-3 pl-3 border-l-2 border-sky-400 bg-slate-50/70 py-1.5 pr-2 rounded-r break-words">
                ${item.snippet}
            </div>

            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 pt-2.5 border-t border-slate-100 text-xs">
                <p class="text-[11px] sm:text-xs text-slate-400 truncate min-w-0 flex-1" title="${escapeHtml(item.doc_title)}">
                    ${escapeHtml(item.doc_title)}
                </p>

                <div class="grid ${pdfUrl ? 'grid-cols-3' : 'grid-cols-2'} sm:flex items-center gap-1.5 sm:gap-2 shrink-0">
                    ${pdfUrl ? `
                        <a href="${pdfUrl}" target="_blank" class="inline-flex items-center justify-center gap-1 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold px-2.5 py-2 sm:py-1.5 rounded-lg transition shadow-2xs" title="Buka PDF Halaman ${pageNum}">
                            ${SVG.fileText}
                            <span>PDF</span>
                        </a>
                    ` : ''}
                    <button type="button" class="btn-copy inline-flex items-center justify-center gap-1 text-slate-700 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 font-semibold px-2.5 py-2 sm:py-1.5 rounded-lg transition">
                        ${SVG.copy}
                        <span>Salin</span>
                    </button>
                    <button type="button" class="btn-view inline-flex items-center justify-center gap-1 bg-sky-600 hover:bg-sky-700 text-white font-semibold px-2.5 py-2 sm:py-1.5 rounded-lg transition shadow-2xs">
                        ${SVG.eye}
                        <span>Detail</span>
                    </button>
                </div>
            </div>
        `;

        card.querySelector(".btn-view").addEventListener("click", () => openArticleModal(item));
        card.querySelector(".btn-copy").addEventListener("click", () => copyCitation(item));

        frag.appendChild(card);
    });

    resultsContainer.appendChild(frag);
    currentOffset += results.length;

    const remaining = currentTotal - currentOffset;
    if (remaining > 0) {
        loadMoreRemaining.textContent = `(${remaining.toLocaleString("id-ID")} lagi)`;
        loadMoreWrapper.classList.remove("hidden");
    } else {
        loadMoreWrapper.classList.add("hidden");
    }
}

function openArticleModal(item) {
    currentModalArticle = item;
    const pageNum = item.page_start || 1;

    modalDocBadge.textContent = item.doc_type;
    modalPasalTitle.textContent = item.pasal_number;
    modalDocTitle.textContent = item.doc_title;
    modalBabTitle.textContent = item.bab || "";
    modalContent.innerHTML = item.highlighted_content || escapeHtml(item.full_content);
    modalPageInfo.innerHTML = `<strong class="text-slate-800">Halaman ${pageNum}</strong> • ${escapeHtml(item.short_title || item.filename)}`;

    if (item.filename) {
        modalPdfLink.href = `/uploads/${encodeURIComponent(item.filename)}#page=${pageNum}`;
        modalPdfLink.classList.remove("hidden");
    } else {
        modalPdfLink.classList.add("hidden");
    }

    openModal(articleModal);
}

function copyModalPasalText() {
    if (!currentModalArticle) return;
    copyCitation(currentModalArticle);
}

function copyCitation(item) {
    const pageNum = item.page_start || 1;
    const textToCopy = `[${item.pasal_number} - ${item.doc_title} (Halaman ${pageNum})]\n\n"${item.full_content}"`;
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(textToCopy).then(() => {
            showToast(`${item.pasal_number} (Hal. ${pageNum}) berhasil disalin!`);
        });
    } else {
        const ta = document.createElement("textarea");
        ta.value = textToCopy;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try {
            document.execCommand("copy");
            showToast(`${item.pasal_number} (Hal. ${pageNum}) berhasil disalin!`);
        } catch (_) {}
        document.body.removeChild(ta);
    }
}

function showToast(msg) {
    toastMsg.textContent = msg;
    toast.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
        toast.classList.add("hidden");
    }, 2400);
}

async function fetchStats() {
    try {
        const res = await fetch("/api/stats");
        const data = await res.json();
        const artFmt = data.total_articles.toLocaleString("id-ID");
        if (statDocCount) statDocCount.textContent = data.total_documents;
        if (statArticleCount) statArticleCount.textContent = artFmt;
        if (statDocCountMobile) statDocCountMobile.textContent = data.total_documents;
        if (statArticleCountMobile) statArticleCountMobile.textContent = artFmt;
    } catch (e) {
        console.error(e);
    }
}

async function fetchDocumentsList() {
    try {
        const res = await fetch("/api/documents");
        const data = await res.json();
        const docs = data.documents;

        filterDocSelect.innerHTML = `<option value="">Semua Dokumen (${docs.length})</option>`;
        docs.forEach(doc => {
            const opt = document.createElement("option");
            opt.value = doc.id;
            opt.textContent = `${doc.short_title || doc.title} (${doc.pasal_count} pasal)`;
            filterDocSelect.appendChild(opt);
        });

        docsTableBody.innerHTML = "";
        if (docs.length === 0) {
            docsTableBody.innerHTML = `<div class="p-6 text-center text-xs text-slate-400">Belum ada dokumen yang diunggah.</div>`;
            return;
        }

        const frag = document.createDocumentFragment();
        docs.forEach(doc => {
            const row = document.createElement("div");
            row.className = "p-3.5 hover:bg-slate-50 transition flex items-center justify-between gap-3";
            row.innerHTML = `
                <div class="min-w-0 flex-1">
                    <div class="flex flex-wrap items-center gap-1.5 mb-0.5">
                        <span class="px-2 py-0.5 rounded font-semibold text-[10px] bg-slate-100 text-slate-700">${escapeHtml(doc.doc_type)}</span>
                        <span class="text-[11px] font-semibold text-sky-700">${doc.pasal_count} Pasal</span>
                        <span class="text-[11px] text-slate-400">• ${doc.page_count} Hal</span>
                    </div>
                    <div class="font-semibold text-slate-900 text-xs sm:text-sm leading-snug break-words">${escapeHtml(doc.title)}</div>
                    <div class="text-[11px] text-slate-400 truncate">${escapeHtml(doc.filename)}</div>
                </div>
                <button type="button" class="btn-del-doc shrink-0 text-red-600 hover:text-red-800 p-2 rounded-lg hover:bg-red-50 transition" title="Hapus Dokumen" data-id="${doc.id}">
                    ${SVG.trash}
                </button>
            `;

            row.querySelector(".btn-del-doc").addEventListener("click", () => deleteDocument(doc.id, doc.title));
            frag.appendChild(row);
        });

        docsTableBody.appendChild(frag);
    } catch (e) {
        console.error("Gagal memuat dokumen:", e);
    }
}

async function handleFileUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        alert("File harus berformat PDF.");
        return;
    }

    uploadStatusBox.className = "p-3.5 rounded-xl text-xs flex items-center gap-3 bg-sky-50 border border-sky-200 text-sky-900";
    uploadStatusBox.classList.remove("hidden");
    uploadStatusIcon.innerHTML = SVG.loader;
    uploadStatusText.textContent = `Sedang mengekstrak dan mengindeks seluruh pasal dari "${file.name}"...`;

    const formData = new FormData();
    formData.append("file", file);

    try {
        const res = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });

        const result = await res.json();
        if (res.ok) {
            uploadStatusBox.className = "p-3.5 rounded-xl text-xs flex items-center gap-3 bg-emerald-50 border border-emerald-200 text-emerald-900";
            uploadStatusIcon.innerHTML = SVG.checkCircle;
            uploadStatusText.textContent = `Sukses! ${result.message} Dokumen siap dicari.`;

            pdfFileInput.value = "";
            fetchStats();
            fetchDocumentsList();
            performSearch(false);
        } else {
            uploadStatusBox.className = "p-3.5 rounded-xl text-xs flex items-center gap-3 bg-red-50 border border-red-200 text-red-900";
            uploadStatusIcon.innerHTML = SVG.alertTriangle;
            uploadStatusText.textContent = `Gagal: ${result.detail || "Terjadi kesalahan"}`;
        }
    } catch (err) {
        uploadStatusBox.className = "p-3.5 rounded-xl text-xs flex items-center gap-3 bg-red-50 border border-red-200 text-red-900";
        uploadStatusIcon.innerHTML = SVG.alertTriangle;
        uploadStatusText.textContent = `Gagal upload: ${err.message}`;
    }
}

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
            performSearch(false);
        } else {
            alert("Gagal menghapus dokumen.");
        }
    } catch (e) {
        console.error(e);
    }
}

function openDocsModal() {
    openModal(docsModal);
    uploadStatusBox.classList.add("hidden");
    fetchDocumentsList();
}

function escapeHtml(text) {
    if (!text) return "";
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
