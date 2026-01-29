// Global variables
let registerStream = null;
let attendanceStream = null;
let attendanceAction = 'punch_in';
let allUsers = [];

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadStats();
    loadAllUsers();
    
    // Refresh stats every 30 seconds
    setInterval(loadStats, 30000);
});

// Tab Navigation
function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName + 'Tab').classList.add('active');
    
    // Add active class to clicked button
    event.target.closest('.tab-btn').classList.add('active');
    
    // Stop cameras when switching tabs
    if (tabName !== 'register') {
        stopCamera('register');
    }
    if (tabName !== 'attendance') {
        stopCamera('attendance');
    }
    
    // Load users when showing records tab
    if (tabName === 'records') {
        loadAllUsers();
    }
}

// Load System Stats
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('totalUsers').textContent = data.total_users;
            document.getElementById('todayAttendance').textContent = data.today_attendance;
            document.getElementById('systemStatus').textContent = 'Online';
            document.getElementById('systemStatus').className = 'stat-value status-online';
        }
    } catch (error) {
        console.error('Error loading stats:', error);
        document.getElementById('systemStatus').textContent = 'Offline';
        document.getElementById('systemStatus').className = 'stat-value';
    }
}

// Camera Functions
async function startCamera(type) {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: { ideal: 1280 },
                height: { ideal: 720 }
            } 
        });
        
        const video = document.getElementById(type + 'Video');
        video.srcObject = stream;
        
        if (type === 'register') {
            registerStream = stream;
            document.getElementById('captureRegisterBtn').disabled = false;
        } else {
            attendanceStream = stream;
            document.getElementById('captureAttendanceBtn').disabled = false;
        }
        
        showToast('Camera started successfully', 'success');
    } catch (error) {
        console.error('Error accessing camera:', error);
        showToast('Failed to access camera. Please check permissions.', 'error');
    }
}

function stopCamera(type) {
    let stream = type === 'register' ? registerStream : attendanceStream;
    
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        
        const video = document.getElementById(type + 'Video');
        video.srcObject = null;
        
        if (type === 'register') {
            registerStream = null;
            document.getElementById('captureRegisterBtn').disabled = true;
        } else {
            attendanceStream = null;
            document.getElementById('captureAttendanceBtn').disabled = true;
        }
        
        showToast('Camera stopped', 'info');
    }
}

function captureImage(videoId, canvasId) {
    const video = document.getElementById(videoId);
    const canvas = document.getElementById(canvasId);
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);
    
    return canvas.toDataURL('image/jpeg', 0.95);
}

// Registration Functions
async function captureAndRegister() {
    const name = document.getElementById('name').value.trim();
    
    if (!name) {
        showMessage('registerMessage', 'Please enter a name', 'error');
        return;
    }
    
    const userId = document.getElementById('userId').value.trim();
    const email = document.getElementById('email').value.trim();
    const department = document.getElementById('department').value.trim();
    
    const imageData = captureImage('registerVideo', 'registerCanvas');
    
    showMessage('registerMessage', 'Processing registration...', 'info');
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name: name,
                user_id: userId,
                email: email,
                department: department,
                image: imageData
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showMessage('registerMessage', data.message, 'success');
            showToast(`User registered: ${data.name}`, 'success');
            
            // Reset form
            document.getElementById('registerForm').reset();
            stopCamera('register');
            
            // Reload stats
            loadStats();
        } else {
            showMessage('registerMessage', 'Error: ' + data.error, 'error');
        }
    } catch (error) {
        console.error('Registration error:', error);
        showMessage('registerMessage', 'Network error. Please try again.', 'error');
    }
}

// Attendance Functions
function setAttendanceAction(action) {
    attendanceAction = action;
    
    // Update button states
    document.querySelectorAll('.action-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    event.target.closest('.action-btn').classList.add('active');
    
    showToast(`${action === 'punch_in' ? 'Punch In' : 'Punch Out'} selected`, 'info');
}

async function captureAndAuthenticate() {
    const imageData = captureImage('attendanceVideo', 'attendanceCanvas');
    
    showMessage('attendanceMessage', 'Authenticating...', 'info');
    
    try {
        const response = await fetch('/api/authenticate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                image: imageData,
                action: attendanceAction
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            const message = `
                <strong>${data.name}</strong> (${data.user_id})<br>
                Action: ${data.action}<br>
                Confidence: ${data.confidence}<br>
                Time: ${data.timestamp}
            `;
            showMessage('attendanceMessage', message, 'success');
            showToast(`${data.action} successful for ${data.name}`, 'success');
            
            // Reload stats
            loadStats();
        } else {
            showMessage('attendanceMessage', 'Error: ' + data.error, 'error');
        }
    } catch (error) {
        console.error('Authentication error:', error);
        showMessage('attendanceMessage', 'Network error. Please try again.', 'error');
    }
}

// Records Functions
async function loadAllUsers() {
    const usersList = document.getElementById('usersList');
    usersList.innerHTML = '<div class="loading">Loading users...</div>';
    
    try {
        const response = await fetch('/api/attendance');
        const data = await response.json();
        
        if (data.success) {
            allUsers = data.users;
            displayUsers(allUsers);
        } else {
            usersList.innerHTML = '<div class="loading">Error loading users</div>';
        }
    } catch (error) {
        console.error('Error loading users:', error);
        usersList.innerHTML = '<div class="loading">Network error</div>';
    }
}

function displayUsers(users) {
    const usersList = document.getElementById('usersList');
    
    if (users.length === 0) {
        usersList.innerHTML = '<div class="loading">No users registered yet</div>';
        return;
    }
    
    let html = '';
    users.forEach(user => {
        html += `
            <div class="user-card" onclick="loadUserDetails('${user.user_id}')">
                <div class="user-info">
                    <h3>${user.name}</h3>
                    <p>ID: ${user.user_id}</p>
                    ${user.department ? `<p>Department: ${user.department}</p>` : ''}
                </div>
                <div class="user-badge">
                    ${user.total_days} days
                </div>
            </div>
        `;
    });
    
    usersList.innerHTML = html;
}

function filterUsers() {
    const searchTerm = document.getElementById('searchUser').value.toLowerCase();
    
    if (!searchTerm) {
        displayUsers(allUsers);
        return;
    }
    
    const filtered = allUsers.filter(user => 
        user.name.toLowerCase().includes(searchTerm) ||
        user.user_id.toLowerCase().includes(searchTerm) ||
        (user.department && user.department.toLowerCase().includes(searchTerm))
    );
    
    displayUsers(filtered);
}

async function loadUserDetails(userId) {
    try {
        const response = await fetch(`/api/attendance?user_id=${userId}`);
        const data = await response.json();
        
        if (data.success) {
            const user = data.user;
            const records = data.records || [];
            
            let html = `
                <div style="margin: 20px 0;">
                    <h3>${user.name}</h3>
                    <p><strong>User ID:</strong> ${user.user_id}</p>
                    ${user.email ? `<p><strong>Email:</strong> ${user.email}</p>` : ''}
                    ${user.department ? `<p><strong>Department:</strong> ${user.department}</p>` : ''}
                    <p><strong>Total Days:</strong> ${user.total_days}</p>
                    <p><strong>Registered:</strong> ${user.registered_at}</p>
                </div>
                
                <h3>Attendance History</h3>
            `;
            
            if (records.length > 0) {
                html += `
                    <table class="attendance-table">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Punch In</th>
                                <th>Punch Out</th>
                                <th>Duration</th>
                            </tr>
                        </thead>
                        <tbody>
                `;
                
                records.forEach(record => {
                    html += `
                        <tr>
                            <td>${record.date || 'N/A'}</td>
                            <td>${record.punch_in || 'N/A'}</td>
                            <td>${record.punch_out || 'Not punched out'}</td>
                            <td>${record.duration || 'In progress'}</td>
                        </tr>
                    `;
                });
                
                html += `
                        </tbody>
                    </table>
                `;
            } else {
                html += '<p>No attendance records found.</p>';
            }
            
            document.getElementById('userDetailsContent').innerHTML = html;
            document.getElementById('usersList').style.display = 'none';
            document.getElementById('userDetails').style.display = 'block';
        }
    } catch (error) {
        console.error('Error loading user details:', error);
        showToast('Failed to load user details', 'error');
    }
}

function closeUserDetails() {
    document.getElementById('usersList').style.display = 'block';
    document.getElementById('userDetails').style.display = 'none';
}

// UI Helper Functions
function showMessage(elementId, message, type) {
    const messageEl = document.getElementById(elementId);
    messageEl.innerHTML = message;
    messageEl.className = `message ${type}`;
    messageEl.style.display = 'block';
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        messageEl.style.display = 'none';
    }, 5000);
}

function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}
