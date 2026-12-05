/* VHNSNC Complaint Portal - Core Single Page Application JS */

let currentUser = null;
let staffWorkloadChart = null;
let statusBreakdownChart = null;
let selectedStarRating = 5;

document.addEventListener('DOMContentLoaded', () => {
    checkAuthState();
});

// Toast notification helper
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerText = message;
    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 4500);
}

// Modal Toggle Helpers
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.add('active');
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.remove('active');
}

// Check Session State
async function checkAuthState() {
    try {
        const res = await fetch('/api/auth/me');
        const data = await res.json();

        if (data.authenticated && data.user) {
            currentUser = data.user;
            renderNavState();
            if (currentUser.role === 'Admin') {
                showAdminDashboard();
            } else {
                showUserDashboard();
            }
        } else {
            currentUser = null;
            renderNavState();
            showHeroSection();
        }
    } catch (e) {
        console.error("Auth check failed", e);
    }
}

// Render Nav Bar Greeting - Display ONLY User Name (No role in brackets)
function renderNavState() {
    const authActions = document.getElementById('nav-auth-actions');
    if (!authActions) return;

    if (currentUser) {
        authActions.innerHTML = `
            <span style="color: #a78bfa; font-weight: 700; font-size: 0.95rem;">👋 ${currentUser.name}</span>
            <button class="btn btn-secondary" style="padding: 6px 14px; font-size: 0.85rem;" onclick="handleLogout()" data-i18n="logoutBtn">Logout</button>
        `;
    } else {
        authActions.innerHTML = `
            <button class="btn btn-secondary" onclick="openModal('login-modal')" data-i18n="loginBtn">Login</button>
            <button class="btn btn-primary" onclick="openModal('register-modal')" data-i18n="registerBtn">Register</button>
        `;
    }
    applyLanguage(currentLang);
}

function handleUserTypeChange() {
    const utype = document.getElementById('reg-user-type').value;
    const studentFields = document.getElementById('student-extra-fields');
    const staffFields = document.getElementById('staff-extra-fields');

    if (utype === 'Student') {
        studentFields.style.display = 'block';
        staffFields.style.display = 'none';
    } else {
        studentFields.style.display = 'none';
        staffFields.style.display = 'block';
    }
}

// Unified Login Handler
async function handleLoginSubmit(e) {
    e.preventDefault();
    const email = document.getElementById('login-email').value.trim();
    const password = document.getElementById('login-password').value;

    try {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();

        if (data.success) {
            closeModal('login-modal');
            showToast(data.message, 'success');
            checkAuthState();
        } else {
            showToast(data.error || 'Login failed', 'danger');
        }
    } catch (err) {
        showToast('Server connection error.', 'danger');
    }
}

async function handleRegisterSubmit(e) {
    e.preventDefault();
    const payload = {
        name: document.getElementById('reg-name').value.trim(),
        email: document.getElementById('reg-email').value.trim(),
        password: document.getElementById('reg-password').value,
        user_type: document.getElementById('reg-user-type').value,
        roll_number: document.getElementById('reg-roll').value.trim(),
        class_name: document.getElementById('reg-class').value.trim(),
        department: document.getElementById('reg-dept').value.trim(),
        designation: document.getElementById('reg-desig').value.trim(),
        contact: document.getElementById('reg-contact').value.trim()
    };

    try {
        const res = await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();

        if (data.success) {
            closeModal('register-modal');
            showToast(data.message, 'success');
            checkAuthState();
        } else {
            showToast(data.error || 'Registration failed', 'danger');
        }
    } catch (err) {
        showToast('Server connection error.', 'danger');
    }
}

async function handleLogout() {
    await fetch('/api/auth/logout', { method: 'POST' });
    showToast('Logged out successfully.', 'info');
    checkAuthState();
}

// View Switching
function showHeroSection() {
    document.getElementById('hero-section').style.display = 'block';
    document.getElementById('features-section').style.display = 'block';
    document.getElementById('user-dashboard-view').style.display = 'none';
    document.getElementById('admin-dashboard-view').style.display = 'none';
}

function showUserDashboard() {
    document.getElementById('hero-section').style.display = 'none';
    document.getElementById('features-section').style.display = 'none';
    document.getElementById('user-dashboard-view').style.display = 'block';
    document.getElementById('admin-dashboard-view').style.display = 'none';
    loadUserComplaints();
}

function showAdminDashboard() {
    document.getElementById('hero-section').style.display = 'none';
    document.getElementById('features-section').style.display = 'none';
    document.getElementById('user-dashboard-view').style.display = 'none';
    document.getElementById('admin-dashboard-view').style.display = 'block';
    loadAdminMetrics();
    loadAdminComplaints();
    loadStaffList();
}

// Custom Styled File Input Helper
function updateFileNamePreview(input) {
    const preview = document.getElementById('file-name-preview');
    if (preview && input.files && input.files.length > 0) {
        preview.innerText = `📷 ${input.files[0].name}`;
    }
}

// Real-Time AI Prediction Preview in Complaint Form
let predictDebounceTimer;
function triggerAIPredictPreview() {
    clearTimeout(predictDebounceTimer);
    predictDebounceTimer = setTimeout(async () => {
        const title = document.getElementById('complaint-title').value.trim();
        const description = document.getElementById('complaint-desc').value.trim();
        const location = document.getElementById('complaint-location').value.trim();

        if (!title || !description) return;

        try {
            const res = await fetch('/api/complaints/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title, description, location })
            });
            const data = await res.json();

            if (data.success) {
                const card = document.getElementById('ai-preview-card');
                card.style.display = 'block';

                document.getElementById('ai-pred-category').innerText = data.prediction.predicted_category;
                document.getElementById('ai-pred-priority').innerText = data.prediction.predicted_priority;
                document.getElementById('ai-pred-action').innerText = data.prediction.suggested_action;
                document.getElementById('ai-pred-assignment').innerText = data.recommendation_reason || 'Auto-assignment pending';

                const dupDiv = document.getElementById('ai-pred-duplicates');
                if (data.duplicates && data.duplicates.length > 0) {
                    dupDiv.innerHTML = `<span style="color: #f59e0b; font-size: 0.82rem;">⚠️ Notice: ${data.duplicates.length} similar open complaint(s) detected near this location.</span>`;
                } else {
                    dupDiv.innerHTML = '';
                }
            }
        } catch (e) {
            console.error("AI preview error", e);
        }
    }, 600);
}

// Submit Complaint Handler
async function handleComplaintSubmit(e) {
    e.preventDefault();
    if (!currentUser) {
        openModal('login-modal');
        return;
    }

    const form = document.getElementById('complaint-form');
    const formData = new FormData(form);

    try {
        const res = await fetch('/api/complaints', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();

        if (data.success) {
            closeModal('complaint-modal');
            form.reset();
            document.getElementById('file-name-preview').innerText = "📷 Choose Photo File...";
            document.getElementById('ai-preview-card').style.display = 'none';
            showToast(`Complaint #${data.complaint_id} submitted successfully! Assigned to ${data.assigned_staff}`, 'success');
            loadUserComplaints();
        } else {
            showToast(data.error || 'Failed to submit complaint', 'danger');
        }
    } catch (err) {
        showToast('Server error while submitting complaint.', 'danger');
    }
}

// Load User Complaints (Clean Table without SLA Timer column)
async function loadUserComplaints() {
    try {
        const res = await fetch('/api/complaints?user_only=true');
        const data = await res.json();
        const tbody = document.getElementById('user-complaints-tbody');

        if (!tbody) return;
        tbody.innerHTML = '';

        if (!data.complaints || data.complaints.length === 0) {
            tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:#94a3b8; padding:30px;">No complaints registered yet. Click "Register New Complaint" to report an issue.</td></tr>`;
            return;
        }

        data.complaints.forEach(c => {
            const tr = document.createElement('tr');
            
            let actionBtn = `<button class="btn btn-secondary" style="padding:4px 10px; font-size:0.8rem;" onclick="viewComplaintDetail(${c.id})">Details</button>`;
            
            if (c.status === 'Waiting for Confirmation') {
                actionBtn = `<button class="btn btn-primary" style="padding:4px 10px; font-size:0.8rem; background:#10b981;" onclick="openConfirmationModal(${c.id}, '${escapeHtml(c.title)}')">Confirm & Rate</button> ` + actionBtn;
            }

            tr.innerHTML = `
                <td><strong>#${c.id}</strong></td>
                <td><strong>${c.title}</strong></td>
                <td>${c.category}</td>
                <td><span class="badge badge-${c.priority.toLowerCase()}">${c.priority}</span></td>
                <td>${c.location}</td>
                <td><span class="badge badge-${c.status.toLowerCase().replace(/ /g, '-').replace(/&/g, '')}">${c.status}</span></td>
                <td>${c.staff_name || 'Unassigned'}</td>
                <td>${actionBtn}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (e) {
        console.error("Error loading user complaints", e);
    }
}

// Open User Confirmation & Rating Feedback Modal
function openConfirmationModal(cid, title) {
    document.getElementById('confirm-ticket-id').value = cid;
    document.getElementById('confirm-ticket-title').innerText = `Ticket #${cid}: ${title}`;
    setStarRating(5);
    document.getElementById('confirm-feedback-text').value = '';
    openModal('confirm-resolution-modal');
}

function setStarRating(rating) {
    selectedStarRating = rating;
    const stars = document.querySelectorAll('#star-rating-selector span');
    stars.forEach((s, idx) => {
        if (idx < rating) s.classList.add('active');
        else s.classList.remove('active');
    });
}

async function handleConfirmSubmit(e) {
    e.preventDefault();
    const cid = document.getElementById('confirm-ticket-id').value;
    const feedback = document.getElementById('confirm-feedback-text').value.trim();

    try {
        const res = await fetch(`/api/complaints/${cid}/confirm`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ rating: selectedStarRating, feedback: feedback })
        });
        const data = await res.json();

        if (data.success) {
            closeModal('confirm-resolution-modal');
            showToast(data.message, 'success');
            loadUserComplaints();
        } else {
            showToast(data.error || 'Failed to confirm resolution', 'danger');
        }
    } catch (err) {
        showToast('Server error.', 'danger');
    }
}

// View Complaint Details Modal
async function viewComplaintDetail(cid) {
    try {
        const res = await fetch(`/api/complaints/${cid}`);
        const data = await res.json();

        if (data.success) {
            const c = data.complaint;
            document.getElementById('detail-modal-title').innerText = `Ticket #${c.id} Details`;
            
            let html = `
                <div style="font-size:0.95rem; line-height:1.6;">
                    <div style="margin-bottom:12px;"><strong style="color:#a78bfa; font-size:1.1rem;">${c.title}</strong></div>
                    <div style="background:#171324; padding:12px; border-radius:8px; margin-bottom:15px;">
                        <span style="color:#94a3b8; font-size:0.8rem; text-transform:uppercase;">Description</span>
                        <div style="color:#f8fafc; margin-top:4px;">${c.description}</div>
                    </div>
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:15px;">
                        <div><strong>Category:</strong> ${c.category}</div>
                        <div><strong>Priority:</strong> <span class="badge badge-${c.priority.toLowerCase()}">${c.priority}</span></div>
                        <div><strong>Location:</strong> ${c.location}</div>
                        <div><strong>Status:</strong> <span class="badge badge-${c.status.toLowerCase().replace(/ /g, '-').replace(/&/g, '')}">${c.status}</span></div>
                        <div><strong>Reporter:</strong> ${c.reporter_name} (${c.user_type})</div>
                        <div><strong>Assigned Staff:</strong> ${c.staff_name || 'Unassigned'}</div>
                    </div>
            `;

            if (c.assignment_reason) {
                html += `<div style="background:rgba(139,92,246,0.1); border-left:4px solid #8b5cf6; padding:10px; margin-bottom:15px; font-size:0.88rem;"><strong>Assignment Rationale:</strong> ${c.assignment_reason}</div>`;
            }

            if (c.user_rating) {
                const starsStr = '★'.repeat(c.user_rating) + '☆'.repeat(5 - c.user_rating);
                html += `
                    <div style="background:rgba(16,185,129,0.1); border-left:4px solid #10b981; padding:12px; margin-bottom:15px; border-radius:6px;">
                        <div style="color:#10b981; font-weight:bold;">User Resolution Feedback</div>
                        <div style="color:#f59e0b; font-size:1.2rem; margin:4px 0;">${starsStr} (${c.user_rating}/5)</div>
                        <div style="color:#e2e8f0; font-size:0.9rem;">"${c.user_feedback || 'No comment provided'}"</div>
                    </div>
                `;
            }

            if (data.status_history && data.status_history.length > 0) {
                html += `<div style="margin-top:15px;"><strong style="color:#a78bfa;">Status Change History Timeline:</strong><ul style="margin-top:8px; padding-left:20px; color:#cbd5e1; font-size:0.85rem;">`;
                data.status_history.forEach(h => {
                    html += `<li style="margin-bottom:4px;"><strong>${h.changed_at}:</strong> Status changed from <em>${h.old_status}</em> to <strong>${h.new_status}</strong> by ${h.changed_by}</li>`;
                });
                html += `</ul></div>`;
            }

            html += `</div>`;
            document.getElementById('detail-modal-body').innerHTML = html;
            openModal('detail-modal');
        }
    } catch (e) {
        showToast('Failed to load complaint details.', 'danger');
    }
}

// Load Admin Metrics, Staff Workload, and Charts
async function loadAdminMetrics() {
    try {
        const res = await fetch('/api/admin/dashboard');
        const data = await res.json();

        if (data.success) {
            const m = data.metrics;
            document.getElementById('metric-total').innerText = m.total;
            document.getElementById('metric-new').innerText = m.new;
            document.getElementById('metric-assigned').innerText = m.assigned;
            document.getElementById('metric-in-progress').innerText = m.in_progress;
            document.getElementById('metric-waiting').innerText = m.waiting;
            document.getElementById('metric-resolved').innerText = m.resolved;
            document.getElementById('metric-overdue').innerText = m.overdue;
            document.getElementById('metric-critical').innerText = m.critical;

            const tbody = document.getElementById('staff-workload-tbody');
            if (tbody && data.staff_workload) {
                tbody.innerHTML = '';
                data.staff_workload.forEach(s => {
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td><strong>${s.name}</strong><br><small style="color:#94a3b8;">${s.email || ''}</small></td>
                        <td>${s.category}</td>
                        <td><span style="color:#a78bfa; font-weight:700;">${s.current_workload} active</span></td>
                        <td>${s.location}</td>
                        <td><span class="badge ${s.availability ? 'badge-resolved' : 'badge-overdue'}">${s.availability ? 'Available' : 'Busy'}</span></td>
                        <td><button class="btn btn-secondary" style="padding:3px 8px; font-size:0.8rem;" onclick="openEditStaffModal(${s.id}, '${escapeHtml(s.name)}', '${escapeHtml(s.email || '')}', '${escapeHtml(s.category)}', '${escapeHtml(s.location)}', ${s.availability})">Edit</button></td>
                    `;
                    tbody.appendChild(tr);
                });
            }

            renderAdminCharts(m, data.staff_workload, data.category_counts);
        }
    } catch (e) {
        console.error("Error loading admin metrics", e);
    }
}

// Render Pie Charts using Chart.js
function renderAdminCharts(metrics, staffWorkload, categoryCounts) {
    if (typeof Chart === 'undefined') return;

    const ctx1 = document.getElementById('chart-staff-workload');
    if (ctx1) {
        const staffNames = staffWorkload.map(s => s.name);
        const workloads = staffWorkload.map(s => s.current_workload);

        if (staffWorkloadChart) staffWorkloadChart.destroy();
        staffWorkloadChart = new Chart(ctx1, {
            type: 'pie',
            data: {
                labels: staffNames,
                datasets: [{
                    data: workloads,
                    backgroundColor: ['#8b5cf6', '#7c3aed', '#a78bfa', '#3b82f6', '#10b981', '#f59e0b', '#ef4444']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { color: '#f8fafc', font: { size: 11 } } }
                }
            }
        });
    }

    const ctx2 = document.getElementById('chart-status-breakdown');
    if (ctx2) {
        const statusLabels = ['Resolved & Confirmed', 'Pending Confirmation', 'In-Progress', 'Assigned', 'New', 'Overdue'];
        const statusData = [metrics.resolved, metrics.waiting, metrics.in_progress, metrics.assigned, metrics.new, metrics.overdue];

        if (statusBreakdownChart) statusBreakdownChart.destroy();
        statusBreakdownChart = new Chart(ctx2, {
            type: 'pie',
            data: {
                labels: statusLabels,
                datasets: [{
                    data: statusData,
                    backgroundColor: ['#10b981', '#f59e0b', '#3b82f6', '#8b5cf6', '#64748b', '#ef4444']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { color: '#f8fafc', font: { size: 11 } } }
                }
            }
        });
    }
}

let activeStaffList = [];
async function loadStaffList() {
    try {
        const res = await fetch('/api/admin/staff');
        const data = await res.json();
        if (data.success) {
            activeStaffList = data.staff;
        }
    } catch(e){}
}

// Load Admin Complaints Table (Clean Table without SLA Timer column)
async function loadAdminComplaints() {
    const statusFilter = document.getElementById('filter-status') ? document.getElementById('filter-status').value : '';
    const catFilter = document.getElementById('filter-category') ? document.getElementById('filter-category').value : '';

    try {
        let url = '/api/complaints?';
        if (statusFilter) url += `status=${statusFilter}&`;
        if (catFilter) url += `category=${catFilter}&`;

        const res = await fetch(url);
        const data = await res.json();
        const tbody = document.getElementById('admin-complaints-tbody');

        if (!tbody) return;
        tbody.innerHTML = '';

        if (!data.complaints || data.complaints.length === 0) {
            tbody.innerHTML = `<tr><td colspan="9" style="text-align:center; color:#94a3b8; padding:30px;">No complaints match the filter.</td></tr>`;
            return;
        }

        data.complaints.forEach(c => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><strong>#${c.id}</strong></td>
                <td><strong>${c.title}</strong><br><small style="color:#94a3b8;">by ${c.reporter_name} (${c.user_type})</small></td>
                <td>${c.category}</td>
                <td><span class="badge badge-${c.priority.toLowerCase()}">${c.priority}</span></td>
                <td>${c.location}</td>
                <td><span class="badge badge-${c.status.toLowerCase().replace(/ /g, '-').replace(/&/g, '')}">${c.status}</span></td>
                <td>
                    ${c.staff_name || 'Unassigned'}<br>
                    <button class="btn btn-secondary" style="padding:2px 6px; font-size:0.75rem; margin-top:2px;" onclick="openReassignModal(${c.id})">Edit Staff</button>
                </td>
                <td>
                    <div style="display:flex; gap:4px; align-items:center;">
                        <select id="status-select-${c.id}" style="background:#1b162b; color:#fff; border:1px solid #2b2046; border-radius:4px; padding:4px 6px; font-size:0.8rem;">
                            <option value="New" ${c.status === 'New' ? 'selected' : ''}>New</option>
                            <option value="Assigned" ${c.status === 'Assigned' ? 'selected' : ''}>Assigned</option>
                            <option value="In-Progress" ${c.status === 'In-Progress' ? 'selected' : ''}>In-Progress</option>
                            <option value="Resolved" ${c.status === 'Resolved' || c.status === 'Waiting for Confirmation' ? 'selected' : ''}>Resolved (Mark Done)</option>
                            <option value="Overdue" ${c.status === 'Overdue' ? 'selected' : ''}>Overdue</option>
                        </select>
                        <button class="btn btn-primary" style="padding:4px 8px; font-size:0.78rem;" onclick="submitStatusUpdate(${c.id})">Update</button>
                    </div>
                </td>
                <td><button class="btn btn-secondary" style="padding:4px 8px; font-size:0.78rem;" onclick="viewComplaintDetail(${c.id})">Details</button></td>
            `;
            tbody.appendChild(tr);
        });
    } catch (e) {
        console.error("Error loading admin complaints", e);
    }
}

// Submit Status Update
async function submitStatusUpdate(cid) {
    const sel = document.getElementById(`status-select-${cid}`);
    if (!sel) return;
    const newStatus = sel.value;

    try {
        const res = await fetch(`/api/complaints/${cid}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: newStatus })
        });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, 'success');
            loadAdminMetrics();
            loadAdminComplaints();
        } else {
            showToast(data.error || 'Failed to update status', 'danger');
        }
    } catch (e) {
        showToast('Server error.', 'danger');
    }
}

// Reassign Staff
function openReassignModal(cid) {
    document.getElementById('reassign-ticket-id').value = cid;
    const sel = document.getElementById('reassign-staff-select');
    sel.innerHTML = '';
    activeStaffList.forEach(s => {
        sel.innerHTML += `<option value="${s.id}">${s.name} (${s.category} - Workload: ${s.current_workload})</option>`;
    });
    openModal('reassign-modal');
}

async function handleReassignSubmit(e) {
    e.preventDefault();
    const cid = document.getElementById('reassign-ticket-id').value;
    const staffId = document.getElementById('reassign-staff-select').value;
    const reason = document.getElementById('reassign-reason-text').value.trim();

    try {
        const res = await fetch(`/api/complaints/${cid}/assign`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ staff_id: staffId, reason: reason })
        });
        const data = await res.json();
        if (data.success) {
            closeModal('reassign-modal');
            showToast(data.message, 'success');
            loadAdminMetrics();
            loadAdminComplaints();
        } else {
            showToast(data.error || 'Reassignment failed', 'danger');
        }
    } catch (err) {
        showToast('Server error.', 'danger');
    }
}

// Add & Edit Staff
function openAddStaffModal() {
    document.getElementById('add-staff-form').reset();
    openModal('add-staff-modal');
}

async function handleAddStaffSubmit(e) {
    e.preventDefault();
    const payload = {
        name: document.getElementById('add-staff-name').value.trim(),
        email: document.getElementById('add-staff-email').value.trim(),
        category: document.getElementById('add-staff-cat').value,
        location: document.getElementById('add-staff-loc').value.trim()
    };

    try {
        const res = await fetch('/api/admin/staff', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.success) {
            closeModal('add-staff-modal');
            showToast(data.message, 'success');
            loadAdminMetrics();
            loadStaffList();
        } else {
            showToast(data.error || 'Failed to add staff', 'danger');
        }
    } catch (err) {
        showToast('Server error.', 'danger');
    }
}

function openEditStaffModal(sid, name, email, cat, loc, avail) {
    document.getElementById('edit-staff-id').value = sid;
    document.getElementById('edit-staff-name').value = name;
    document.getElementById('edit-staff-email').value = email;
    document.getElementById('edit-staff-cat').value = cat;
    document.getElementById('edit-staff-loc').value = loc;
    document.getElementById('edit-staff-avail').value = avail ? 1 : 0;
    openModal('edit-staff-modal');
}

async function handleEditStaffSubmit(e) {
    e.preventDefault();
    const sid = document.getElementById('edit-staff-id').value;
    const payload = {
        name: document.getElementById('edit-staff-name').value.trim(),
        email: document.getElementById('edit-staff-email').value.trim(),
        category: document.getElementById('edit-staff-cat').value,
        location: document.getElementById('edit-staff-loc').value.trim(),
        availability: document.getElementById('edit-staff-avail').value
    };

    try {
        const res = await fetch(`/api/admin/staff/${sid}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.success) {
            closeModal('edit-staff-modal');
            showToast(data.message, 'success');
            loadAdminMetrics();
            loadStaffList();
        } else {
            showToast(data.error || 'Failed to update staff', 'danger');
        }
    } catch (err) {
        showToast('Server error.', 'danger');
    }
}

// Time-Filtered CSV Report Download & Forward Email
function downloadCSVReport() {
    const filter = document.getElementById('report-time-filter') ? document.getElementById('report-time-filter').value : 'all';
    window.location.href = `/api/reports/download?filter=${filter}`;
}

function openForwardReportModal() {
    openModal('forward-report-modal');
}

async function handleForwardReportSubmit(e) {
    e.preventDefault();
    const email = document.getElementById('forward-email-input').value.trim();
    const filter = document.getElementById('report-time-filter') ? document.getElementById('report-time-filter').value : 'all';

    try {
        const res = await fetch('/api/reports/forward', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email: email, filter: filter })
        });
        const data = await res.json();
        if (data.success) {
            closeModal('forward-report-modal');
            showToast(data.message, 'success');
        } else {
            showToast(data.error || 'Failed to forward report', 'danger');
        }
    } catch (err) {
        showToast('Server error.', 'danger');
    }
}

// Admin AI Assistant Search
async function handleAdminAIQuery(e) {
    e.preventDefault();
    const input = document.getElementById('admin-ai-input');
    const query = input.value.trim();
    if (!query) return;

    const replyBox = document.getElementById('admin-ai-reply');
    replyBox.style.display = 'block';
    replyBox.innerHTML = '<span style="color:#a78bfa;">Querying live database context via Gemini AI...</span>';

    try {
        const res = await fetch('/api/admin/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query, lang: currentLang })
        });
        const data = await res.json();

        if (data.success) {
            replyBox.innerHTML = `<strong>AI Insight:</strong><br>${data.reply.replace(/\n/g, '<br>')}`;
        } else {
            replyBox.innerHTML = `<span style="color:#ef4444;">Error: ${data.error}</span>`;
        }
    } catch (err) {
        replyBox.innerHTML = '<span style="color:#ef4444;">Server query error.</span>';
    }
}

function escapeHtml(str) {
    return str.replace(/'/g, "\\'").replace(/"/g, '&quot;');
}
