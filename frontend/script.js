const API_BASE = 'http://localhost:8000/api/v1';

const uploadZone = document.getElementById('upload-zone');
const fileInput = document.getElementById('file-input');
const loadingState = document.getElementById('loading-state');
const resultsSection = document.getElementById('results-section');
const previewImage = document.getElementById('preview-image');
const resultContent = document.getElementById('result-content');
const matchBadge = document.getElementById('match-badge');
const uploadNewBtn = document.getElementById('upload-new-btn');
const viewJsonBtn = document.getElementById('view-json-btn');
const jsonModal = document.getElementById('json-modal');
const closeModal = document.getElementById('close-modal');
const jsonContent = document.getElementById('json-content');

const tabButtons = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

let currentResult = null;

tabButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        const tabId = btn.dataset.tab;

        tabButtons.forEach(b => b.classList.remove('active'));
        tabContents.forEach(c => c.classList.remove('active'));

        btn.classList.add('active');
        document.getElementById(`tab-${tabId}`).classList.add('active');

        if (tabId === 'templates') loadTemplates();
        if (tabId === 'history') loadHistory();
    });
});

uploadZone.addEventListener('click', () => fileInput.click());

uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('dragover');
});

uploadZone.addEventListener('dragleave', () => {
    uploadZone.classList.remove('dragover');
});

uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
});

fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) handleFile(file);
});

uploadNewBtn.addEventListener('click', resetUpload);

viewJsonBtn.addEventListener('click', () => {
    if (currentResult) {
        jsonContent.textContent = JSON.stringify(currentResult, null, 2);
        jsonModal.classList.remove('hidden');
    }
});

closeModal.addEventListener('click', () => {
    jsonModal.classList.add('hidden');
});

jsonModal.addEventListener('click', (e) => {
    if (e.target === jsonModal) {
        jsonModal.classList.add('hidden');
    }
});

async function handleFile(file) {
    console.log('handleFile called with:', file.name, file.type);

    if (!file.type.startsWith('image/')) {
        alert('Please upload an image file.');
        return;
    }

    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        console.log('Preview image loaded');
    };
    reader.readAsDataURL(file);

    console.log('Setting UI to loading state');
    uploadZone.classList.add('hidden');
    loadingState.classList.remove('hidden');
    resultsSection.classList.add('hidden');

    const formData = new FormData();
    formData.append('file', file);

    try {
        console.log('Sending request to API...');
        const response = await fetch(`${API_BASE}/process`, {
            method: 'POST',
            body: formData
        });

        console.log('Response status:', response.status);

        if (!response.ok) {
            const errorText = await response.text();
            console.error('API Error:', errorText);
            throw new Error('Analysis failed: ' + errorText);
        }

        const data = await response.json();
        console.log('API Response:', data);

        currentResult = data;
        displayResults(data);
        console.log('Results displayed successfully');
    } catch (error) {
        console.error('Error in handleFile:', error);
        alert('Error processing screenshot: ' + error.message);
        resetUpload();
    } finally {
        loadingState.classList.add('hidden');
        console.log('Loading state hidden');
    }
}

function displayResults(data) {
    resultsSection.classList.remove('hidden');

    if (data.matched_template_id) {
        matchBadge.classList.remove('hidden');
        matchBadge.textContent = `✓ Match Found (${Math.round(data.similarity_score * 100)}%)`;
        matchBadge.style.background = 'rgba(16, 185, 129, 0.2)';
        matchBadge.style.color = '#10b981';
    } else {
        matchBadge.classList.remove('hidden');
        matchBadge.textContent = '⚡ AI Generated';
        matchBadge.style.background = 'rgba(245, 158, 11, 0.2)';
        matchBadge.style.color = '#f59e0b';
    }

    const desc = data.generated_description || {};

    let html = `
        <div class="info-group">
            <div class="info-label">Module</div>
            <div class="info-value">${desc.module || 'Unknown'}</div>
        </div>
        <div class="info-group">
            <div class="info-label">Page Name</div>
            <div class="info-value">${desc.page_name || 'Unknown'}</div>
        </div>
    `;

    if (desc.purpose) {
        html += `
            <div class="info-group">
                <div class="info-label">Purpose</div>
                <div class="info-value" style="font-size: 0.95rem; line-height: 1.5;">${desc.purpose}</div>
            </div>
        `;
    }

    if (desc.business_context) {
        html += `
            <div class="info-group">
                <div class="info-label">Business Context</div>
                <div class="info-value" style="font-size: 0.95rem; line-height: 1.5;">${desc.business_context}</div>
            </div>
        `;
    }

    if (desc.key_elements && desc.key_elements.length) {
        html += `
            <div class="info-group">
                <div class="info-label">Key Elements</div>
                <ul style="padding-left: 1.2rem; color: #cbd5e1; font-size: 0.9rem;">
                    ${desc.key_elements.map(el => `<li>${el}</li>`).join('')}
                </ul>
            </div>
        `;
    }

    if (desc.user_actions && desc.user_actions.length) {
        html += `
            <div class="info-group">
                <div class="info-label">User Actions</div>
                <ul style="padding-left: 1.2rem; color: #cbd5e1; font-size: 0.9rem;">
                    ${desc.user_actions.map(a => `<li>${a}</li>`).join('')}
                </ul>
            </div>
        `;
    }

    if (desc.error) {
        html += `
            <div class="info-group" style="background: rgba(239, 68, 68, 0.1); padding: 1rem; border-radius: 0.5rem;">
                <div class="info-label" style="color: #ef4444;">Error</div>
                <div class="info-value" style="font-size: 0.85rem; color: #fca5a5;">${desc.error}</div>
            </div>
        `;
    }

    resultContent.innerHTML = html;
}

function resetUpload() {
    uploadZone.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    loadingState.classList.add('hidden');
    fileInput.value = '';
    currentResult = null;
}

async function loadTemplates() {
    const templateList = document.getElementById('template-list');
    const templateStats = document.getElementById('template-stats');

    templateList.innerHTML = '<div class="loading-state"><div class="spinner"></div><p>Loading templates...</p></div>';

    try {
        const [templatesRes, modulesRes] = await Promise.all([
            fetch(`${API_BASE}/templates`),
            fetch(`${API_BASE}/templates/modules/list`)
        ]);

        const templates = await templatesRes.json();
        const modulesData = await modulesRes.json();

        templateStats.innerHTML = `
            <span class="stat-badge"><strong>${templates.length}</strong> Templates</span>
            <span class="stat-badge"><strong>${modulesData.modules?.length || 0}</strong> Modules</span>
        `;

        if (templates.length === 0) {
            templateList.innerHTML = `
                <div class="empty-state">
                    <div class="icon">📚</div>
                    <h3>No templates yet</h3>
                    <p>Add your first template above to start matching screenshots.</p>
                </div>
            `;
            return;
        }

        templateList.innerHTML = templates.map(t => `
            <div class="template-card">
                <span class="module-badge ${(t.module || 'other').toLowerCase()}">${t.module || 'Unknown'}</span>
                <h4>${t.page_name || 'Unnamed'}</h4>
                <p>${t.description_json?.purpose || t.description_json?.business_context || 'No description'}</p>
                <div class="card-actions">
                    <button class="btn btn-secondary" onclick="viewTemplate(${t.id})">View</button>
                    <button class="btn btn-danger" onclick="deleteTemplate(${t.id})">Delete</button>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error(error);
        templateList.innerHTML = '<div class="empty-state"><p>Error loading templates</p></div>';
    }
}

document.getElementById('add-template-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const formData = new FormData();
    formData.append('file', document.getElementById('template-file').files[0]);
    formData.append('module', document.getElementById('template-module').value);
    formData.append('page_name', document.getElementById('template-page-name').value);
    formData.append('purpose', document.getElementById('template-purpose').value);

    try {
        const response = await fetch(`${API_BASE}/templates`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error('Failed to add template');

        alert('Template added successfully!');
        e.target.reset();
        loadTemplates();
    } catch (error) {
        console.error(error);
        alert('Error adding template. Please try again.');
    }
});

async function viewTemplate(id) {
    try {
        const response = await fetch(`${API_BASE}/templates/${id}`);
        const template = await response.json();

        jsonContent.textContent = JSON.stringify(template, null, 2);
        jsonModal.classList.remove('hidden');
    } catch (error) {
        alert('Error loading template details');
    }
}

async function deleteTemplate(id) {
    if (!confirm('Are you sure you want to delete this template?')) return;

    try {
        const response = await fetch(`${API_BASE}/templates/${id}`, {
            method: 'DELETE'
        });

        if (!response.ok) throw new Error('Delete failed');

        loadTemplates();
    } catch (error) {
        alert('Error deleting template');
    }
}

async function loadHistory() {
    const historyList = document.getElementById('history-list');
    const historyStats = document.getElementById('history-stats');

    historyList.innerHTML = '<div class="loading-state"><div class="spinner"></div><p>Loading history...</p></div>';

    try {
        const [historyRes, statsRes] = await Promise.all([
            fetch(`${API_BASE}/history?limit=20`),
            fetch(`${API_BASE}/stats/summary`)
        ]);

        const history = await historyRes.json();
        const stats = await statsRes.json();

        historyStats.innerHTML = `
            <span class="stat-badge"><strong>${stats.total_processed}</strong> Processed</span>
            <span class="stat-badge"><strong>${stats.matched}</strong> Matched</span>
            <span class="stat-badge"><strong>${stats.match_rate}</strong> Match Rate</span>
        `;

        if (history.length === 0) {
            historyList.innerHTML = `
                <div class="empty-state">
                    <div class="icon">📊</div>
                    <h3>No processing history</h3>
                    <p>Upload a screenshot to see results here.</p>
                </div>
            `;
            return;
        }

        historyList.innerHTML = history.map(h => {
            const desc = h.generated_description || {};
            const scoreClass = h.similarity_score >= 0.8 ? 'high' : h.similarity_score >= 0.5 ? 'medium' : 'low';
            const isMatched = h.matched_template_id !== null;

            return `
                <div class="history-card">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                        <span class="score-badge ${scoreClass}">
                            ${isMatched ? '✓ Matched' : '⚡ Generated'} 
                            ${h.similarity_score > 0 ? `(${Math.round(h.similarity_score * 100)}%)` : ''}
                        </span>
                        <small style="color: var(--text-muted);">ID: ${h.id}</small>
                    </div>
                    <h4>${desc.page_name || 'Unknown Page'}</h4>
                    <p style="color: var(--text-muted); font-size: 0.875rem;">${desc.module || 'Unknown Module'}</p>
                    <div class="card-actions" style="margin-top: 1rem;">
                        <button class="btn btn-secondary" onclick="viewHistoryItem(${h.id})">View</button>
                        <button class="btn btn-danger" onclick="deleteHistoryItem(${h.id})">Delete</button>
                    </div>
                </div>
            `;
        }).join('');

    } catch (error) {
        console.error(error);
        historyList.innerHTML = '<div class="empty-state"><p>Error loading history</p></div>';
    }
}

async function viewHistoryItem(id) {
    try {
        const response = await fetch(`${API_BASE}/history/${id}`);
        const item = await response.json();

        jsonContent.textContent = JSON.stringify(item, null, 2);
        jsonModal.classList.remove('hidden');
    } catch (error) {
        alert('Error loading history details');
    }
}

async function deleteHistoryItem(id) {
    if (!confirm('Are you sure you want to delete this history item?')) return;

    try {
        const response = await fetch(`${API_BASE}/history/${id}`, {
            method: 'DELETE'
        });

        if (!response.ok) throw new Error('Delete failed');

        loadHistory();
    } catch (error) {
        alert('Error deleting history item');
    }
}
