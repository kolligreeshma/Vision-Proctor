// Vision Proctor - Dashboard JavaScript

// Initialize Socket.IO connection
const socket = io();

// State
let startTime = Date.now();
let students = {};
let violations = [];
let isMonitoring = false;

// Connect to Socket.IO
socket.on('connect', () => {
    console.log('Connected to server');
});

// Update statistics
socket.on('stats_update', (data) => {
    document.getElementById('totalStudents').textContent = data.total_students || 0;
    document.getElementById('attendanceCount').textContent = data.attendance_marked || 0;
    document.getElementById('violationsCount').textContent = data.total_violations || 0;
    document.getElementById('phonesCount').textContent = data.phones_detected || 0;
    document.getElementById('facesCount').textContent = data.faces_detected || 0;
});

// Update students
socket.on('students_update', (data) => {
    students = data.students || {};
    renderStudents();
});

// New violation
socket.on('new_violation', (data) => {
    violations.unshift(data);
    if (violations.length > 50) {
        violations = violations.slice(0, 50);
    }
    renderViolations();

    // Show alert for critical violations
    if (data.severity === 'CRITICAL') {
        showAlert(data.type, data.student, 'danger');
    }
});

// Render students grid
function renderStudents() {
    const grid = document.getElementById('studentsGrid');
    grid.innerHTML = '';

    for (const [name, data] of Object.entries(students)) {
        const card = createStudentCard(name, data);
        grid.appendChild(card);
    }
}

// Create student card
function createStudentCard(name, data) {
    const card = document.createElement('div');
    card.className = 'student-card';

    const initial = name.charAt(0).toUpperCase();
    const suspicionScore = data.suspicion_score || 0;
    const isPresent = data.is_present || false;

    let suspicionClass = 'low';
    if (suspicionScore >= 70) suspicionClass = 'high';
    else if (suspicionScore >= 40) suspicionClass = 'medium';

    card.innerHTML = `
        <div class="student-header">
            <div class="student-info">
                <div class="student-avatar">${initial}</div>
                <div>
                    <div class="student-name">${name}</div>
                    <span class="student-status ${isPresent ? 'present' : 'absent'}">
                        ${isPresent ? 'Present' : 'Absent'}
                    </span>
                </div>
            </div>
        </div>
        <div class="suspicion-meter">
            <div class="suspicion-label">
                <span>Suspicion Score</span>
                <span><strong>${Math.round(suspicionScore)}</strong>/100</span>
            </div>
            <div class="suspicion-bar">
                <div class="suspicion-fill ${suspicionClass}" style="width: ${suspicionScore}%"></div>
            </div>
        </div>
    `;

    return card;
}

// Render violations
function renderViolations() {
    const list = document.getElementById('violationsList');

    if (violations.length === 0) {
        list.innerHTML = '<p style="text-align: center; color: #64748b; padding: 2rem;">No violations detected yet</p>';
        return;
    }

    list.innerHTML = violations.map(v => createViolationItem(v)).join('');
}

// Create violation item
function createViolationItem(violation) {
    const time = new Date(violation.timestamp * 1000).toLocaleTimeString();
    const severityClass = violation.severity.toLowerCase();

    let typeDisplay = violation.type.replace(/_/g, ' ');
    typeDisplay = typeDisplay.charAt(0).toUpperCase() + typeDisplay.slice(1);

    return `
        <div class="violation-item ${severityClass}">
            <div class="violation-header">
                <span class="violation-student">${violation.student}</span>
                <span class="violation-time">${time}</span>
            </div>
            <div class="violation-type">${typeDisplay}</div>
            ${violation.details ? `<div class="violation-type" style="font-size: 0.75rem; opacity: 0.7;">${violation.details}</div>` : ''}
            <span class="violation-severity ${severityClass}">${violation.severity}</span>
        </div>
    `;
}

// Show alert
function showAlert(type, student, level) {
    const container = document.getElementById('alertContainer');

    const alert = document.createElement('div');
    alert.className = `alert ${level}`;

    let icon = '⚠️';
    let message = `${student}: ${type.replace(/_/g, ' ')}`;

    if (type === 'mobile_detected') {
        icon = '📱';
        message = `${student}: Mobile Phone Detected!`;
    }

    alert.innerHTML = `
        <span class="alert-icon">${icon}</span>
        <span>${message}</span>
    `;

    container.appendChild(alert);

    // Remove after 5 seconds
    setTimeout(() => {
        alert.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => alert.remove(), 300);
    }, 5000);
}

// Update duration
function updateDuration() {
    if (!isMonitoring) return;

    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    const minutes = Math.floor(elapsed / 60);
    const seconds = elapsed % 60;
    document.getElementById('duration').textContent =
        `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}

setInterval(updateDuration, 1000);

// Button handlers
document.getElementById('generateReport').addEventListener('click', () => {
    fetch('/generate_report', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showAlert('Report Generated', 'System', 'success');
                // Open report in new tab
                window.open('/report', '_blank');
            }
        });
});

document.getElementById('startStopBtn').addEventListener('click', async () => {
    const btn = document.getElementById('startStopBtn');

    if (!isMonitoring) {
        // Start monitoring
        btn.disabled = true;
        btn.textContent = 'Starting...';

        try {
            const response = await fetch('/start_monitoring', { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                isMonitoring = true;
                startTime = Date.now();
                btn.className = 'btn btn-danger';
                btn.textContent = '⏹️ Stop Monitoring';

                // Update status badge
                const statusBadge = document.querySelector('.status-badge');
                statusBadge.classList.add('active');
                statusBadge.innerHTML = '<span class="status-dot"></span>Monitoring Active';

                showAlert('Monitoring Started', 'System', 'success');
            } else {
                showAlert(data.error || 'Failed to start', 'Error', 'danger');
            }
        } catch (err) {
            showAlert('Error: ' + err.message, 'Error', 'danger');
        }

        btn.disabled = false;
    } else {
        // Stop monitoring
        if (confirm('Are you sure you want to stop monitoring?')) {
            btn.disabled = true;
            btn.textContent = 'Stopping...';

            try {
                const response = await fetch('/stop_monitoring', { method: 'POST' });
                const data = await response.json();

                if (data.success) {
                    isMonitoring = false;
                    btn.className = 'btn btn-success';
                    btn.textContent = '▶️ Start Monitoring';

                    // Update status badge
                    const statusBadge = document.querySelector('.status-badge');
                    statusBadge.classList.remove('active');
                    statusBadge.innerHTML = '<span class="status-dot"></span>Monitoring Stopped';

                    showAlert('Monitoring Stopped', 'System', 'success');

                    // Redirect to report after 2 seconds
                    setTimeout(() => {
                        window.location.href = '/report';
                    }, 2000);
                } else {
                    showAlert(data.error || 'Failed to stop', 'Error', 'danger');
                }
            } catch (err) {
                showAlert('Error: ' + err.message, 'Error', 'danger');
            }

            btn.disabled = false;
        }
    }
});

// Initialize
renderStudents();
renderViolations();
