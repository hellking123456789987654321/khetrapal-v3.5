// ==================== Configuration ====================
const API_BASE_URL = 'http://localhost:8000/api/v1';
let refreshInterval = null;

// ==================== Utility Functions ====================
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function showLoading(show = true) {
    const loading = document.getElementById('loading');
    loading.classList.toggle('show', show);
}

function formatDate(timestamp) {
    const date = new Date(timestamp * 1000);
    return date.toLocaleString();
}

function formatRelativeTime(timestamp) {
    const now = Date.now();
    const diff = now - (timestamp * 1000);
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);

    if (days > 0) return `${days}d ago`;
    if (hours > 0) return `${hours}h ago`;
    if (minutes > 0) return `${minutes}m ago`;
    return 'Just now';
}

// ==================== API Functions ====================
async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        showToast(`Error: ${error.message}`, 'error');
        return null;
    }
}

// ==================== Navigation ====================
function setupNavigation() {
    const navButtons = document.querySelectorAll('.nav-btn');
    
    navButtons.forEach(button => {
        button.addEventListener('click', () => {
            const viewName = button.dataset.view;
            switchView(viewName);
            
            // Update active button
            navButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');
        });
    });
}

function switchView(viewName) {
    // Hide all views
    document.querySelectorAll('.view').forEach(view => {
        view.classList.remove('active');
    });
    
    // Show selected view
    const selectedView = document.getElementById(viewName);
    if (selectedView) {
        selectedView.classList.add('active');
        
        // Load data for the view
        loadViewData(viewName);
    }
}

function loadViewData(viewName) {
    switch(viewName) {
        case 'dashboard':
            refreshDashboard();
            break;
        case 'events':
            loadEvents();
            break;
        case 'alerts':
            loadAlerts();
            break;
        case 'incidents':
            loadIncidents();
            break;
        case 'threats':
            loadThreats();
            break;
        case 'ai':
            loadAIDecisions();
            break;
    }
}

// ==================== Dashboard Functions ====================
async function refreshDashboard() {
    showLoading(true);
    
    try {
        // Load stats
        await Promise.all([
            loadDashboardStats(),
            loadRecentEvents(),
            loadRecentAlerts()
        ]);
        
        // Update last refresh time
        const now = new Date();
        document.getElementById('last-update').textContent = 
            `Last updated: ${now.toLocaleTimeString()}`;
        
        showToast('Dashboard refreshed', 'success');
    } catch (error) {
        showToast('Failed to refresh dashboard', 'error');
    } finally {
        showLoading(false);
    }
}

async function loadDashboardStats() {
    // Load events count
    const events = await apiCall('/events?limit=100');
    if (events) {
        document.getElementById('stats-events').textContent = events.total || 0;
    }
    
    // Load alerts count
    const alerts = await apiCall('/alerts?limit=100');
    if (alerts) {
        document.getElementById('stats-alerts').textContent = alerts.total || 0;
    }
    
    // Load incidents count
    const incidents = await apiCall('/incidents?limit=100');
    if (incidents) {
        document.getElementById('stats-incidents').textContent = incidents.total || 0;
    }
    
    // Load threats count
    const threats = await apiCall('/threat-intel/iocs?limit=100');
    if (threats) {
        document.getElementById('stats-threats').textContent = threats.total || 0;
    }
}

async function loadRecentEvents() {
    const data = await apiCall('/events?limit=5');
    const container = document.getElementById('recent-events');
    
    if (!data || !data.events || data.events.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>No recent events</p>
                <p style="font-size: 0.9rem; margin-top: 0.5rem;">Events will appear here as they are detected</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = data.events.map(event => `
        <div class="data-item">
            <div class="data-item-header">
                <div class="data-item-title">${event.event_type || 'Security Event'}</div>
                <span class="badge ${event.severity || 'info'}">${event.severity || 'info'}</span>
            </div>
            <div class="data-item-meta">
                <span>Source: ${event.source_ip || 'N/A'}</span>
                <span>${formatRelativeTime(event.timestamp || Date.now() / 1000)}</span>
            </div>
        </div>
    `).join('');
}

async function loadRecentAlerts() {
    const data = await apiCall('/alerts?limit=5');
    const container = document.getElementById('recent-alerts');
    
    if (!data || !data.alerts || data.alerts.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>No active alerts</p>
                <p style="font-size: 0.9rem; margin-top: 0.5rem;">System is monitoring for security threats</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = data.alerts.map(alert => `
        <div class="data-item">
            <div class="data-item-header">
                <div class="data-item-title">${alert.title || 'Security Alert'}</div>
                <span class="badge ${alert.severity || 'medium'}">${alert.severity || 'medium'}</span>
            </div>
            <div class="data-item-meta">
                <span>Rule: ${alert.rule_id || 'N/A'}</span>
                <span>${formatRelativeTime(alert.created_at || Date.now() / 1000)}</span>
            </div>
        </div>
    `).join('');
}

// ==================== Events Functions ====================
async function loadEvents() {
    showLoading(true);
    const data = await apiCall('/events?limit=50');
    const container = document.getElementById('events-list');
    
    if (!data || !data.events || data.events.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <h3>No Events Found</h3>
                <p>Security events will appear here as they are detected by the platform</p>
            </div>
        `;
        showLoading(false);
        return;
    }
    
    container.innerHTML = data.events.map(event => `
        <div class="data-item">
            <div class="data-item-header">
                <div>
                    <div class="data-item-title">${event.event_type || 'Security Event'}</div>
                    <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.25rem;">
                        ${event.description || 'No description available'}
                    </div>
                </div>
                <span class="badge ${event.severity || 'info'}">${event.severity || 'info'}</span>
            </div>
            <div class="data-item-meta">
                <span>📍 Source: ${event.source_ip || 'N/A'}</span>
                <span>🎯 Target: ${event.destination_ip || 'N/A'}</span>
                <span>⏰ ${formatDate(event.timestamp || Date.now() / 1000)}</span>
            </div>
        </div>
    `).join('');
    
    showLoading(false);
}

// ==================== Alerts Functions ====================
async function loadAlerts() {
    showLoading(true);
    const severity = document.getElementById('alerts-severity')?.value || '';
    const params = severity ? `?severity=${severity}&limit=50` : '?limit=50';
    const data = await apiCall(`/alerts${params}`);
    const container = document.getElementById('alerts-list');
    
    if (!data || !data.alerts || data.alerts.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <h3>No Alerts Found</h3>
                <p>Security alerts will appear here when threats are detected</p>
            </div>
        `;
        showLoading(false);
        return;
    }
    
    container.innerHTML = data.alerts.map(alert => `
        <div class="data-item">
            <div class="data-item-header">
                <div>
                    <div class="data-item-title">${alert.title || 'Security Alert'}</div>
                    <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.25rem;">
                        ${alert.description || 'Alert triggered by security rule'}
                    </div>
                </div>
                <span class="badge ${alert.severity || 'medium'}">${alert.severity || 'medium'}</span>
            </div>
            <div class="data-item-meta">
                <span>📋 Rule: ${alert.rule_id || 'N/A'}</span>
                <span>🔢 Events: ${alert.event_count || 1}</span>
                <span>⏰ ${formatDate(alert.created_at || Date.now() / 1000)}</span>
            </div>
        </div>
    `).join('');
    
    showLoading(false);
}

// ==================== Incidents Functions ====================
async function loadIncidents() {
    showLoading(true);
    const status = document.getElementById('incidents-status')?.value || '';
    const params = status ? `?status=${status}&limit=50` : '?limit=50';
    const data = await apiCall(`/incidents${params}`);
    const container = document.getElementById('incidents-list');
    
    if (!data || !data.incidents || data.incidents.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <h3>No Incidents Found</h3>
                <p>Security incidents will appear here when critical threats require investigation</p>
            </div>
        `;
        showLoading(false);
        return;
    }
    
    container.innerHTML = data.incidents.map(incident => `
        <div class="data-item">
            <div class="data-item-header">
                <div>
                    <div class="data-item-title">${incident.title || 'Security Incident'}</div>
                    <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.25rem;">
                        ${incident.description || 'Incident under investigation'}
                    </div>
                </div>
                <div style="display: flex; gap: 0.5rem;">
                    <span class="badge ${incident.severity || 'high'}">${incident.severity || 'high'}</span>
                    <span class="badge info">${incident.status || 'open'}</span>
                </div>
            </div>
            <div class="data-item-meta">
                <span>👤 Assigned: ${incident.assigned_to || 'Unassigned'}</span>
                <span>📊 Alerts: ${incident.alert_count || 0}</span>
                <span>⏰ ${formatDate(incident.created_at || Date.now() / 1000)}</span>
            </div>
        </div>
    `).join('');
    
    showLoading(false);
}

// ==================== Threats Functions ====================
async function loadThreats() {
    showLoading(true);
    const type = document.getElementById('threats-type')?.value || '';
    const params = type ? `?ioc_type=${type}&limit=50` : '?limit=50';
    const data = await apiCall(`/threat-intel/iocs${params}`);
    const container = document.getElementById('threats-list');
    
    if (!data || !data.iocs || data.iocs.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <h3>No Threat Indicators Found</h3>
                <p>Threat intelligence indicators (IOCs) will appear here when identified</p>
            </div>
        `;
        showLoading(false);
        return;
    }
    
    container.innerHTML = data.iocs.map(ioc => `
        <div class="data-item">
            <div class="data-item-header">
                <div>
                    <div class="data-item-title">${ioc.value || 'IOC'}</div>
                    <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.25rem;">
                        ${ioc.description || 'Threat intelligence indicator'}
                    </div>
                </div>
                <span class="badge ${ioc.confidence > 0.7 ? 'high' : 'medium'}">
                    ${ioc.ioc_type || 'unknown'}
                </span>
            </div>
            <div class="data-item-meta">
                <span>🎯 Confidence: ${Math.round((ioc.confidence || 0) * 100)}%</span>
                <span>📊 Tags: ${ioc.tags?.join(', ') || 'None'}</span>
                <span>⏰ ${formatDate(ioc.first_seen || Date.now() / 1000)}</span>
            </div>
        </div>
    `).join('');
    
    showLoading(false);
}

// ==================== AI Functions ====================
async function submitAIQuery() {
    const input = document.getElementById('ai-query-input');
    const query = input.value.trim();
    
    if (!query) {
        showToast('Please enter a query', 'warning');
        return;
    }
    
    showLoading(true);
    
    const data = await apiCall('/ai/query', {
        method: 'POST',
        body: JSON.stringify({ question: query, context: {} })
    });
    
    showLoading(false);
    
    if (data) {
        displayAIResponse(query, data);
        input.value = '';
    }
}

function quickAIQuery(query) {
    document.getElementById('ai-query-input').value = query;
    submitAIQuery();
}

function displayAIResponse(query, response) {
    const container = document.getElementById('ai-response');
    container.className = 'ai-response show';
    
    container.innerHTML = `
        <div class="ai-response-header">
            <h3>🤖 AI Agent Response</h3>
            <span class="badge info">Confidence: ${Math.round((response.confidence || 0.9) * 100)}%</span>
        </div>
        <div style="margin-bottom: 1rem;">
            <strong style="color: var(--primary);">Query:</strong>
            <p style="margin-top: 0.5rem; color: var(--text-secondary);">${query}</p>
        </div>
        <div class="ai-response-content">
            <strong style="color: var(--primary);">Answer:</strong>
            <p style="margin-top: 0.5rem;">${response.answer || 'Processing your query...'}</p>
        </div>
        ${response.sources && response.sources.length > 0 ? `
            <div style="margin-top: 1.5rem; padding-top: 1.5rem; border-top: 1px solid rgba(0, 242, 255, 0.2);">
                <strong style="color: var(--primary);">Sources:</strong>
                <ul style="margin-top: 0.5rem; padding-left: 1.5rem; color: var(--text-secondary);">
                    ${response.sources.map(source => `<li>${source}</li>`).join('')}
                </ul>
            </div>
        ` : ''}
    `;
    
    showToast('AI query completed', 'success');
}

async function loadAIDecisions() {
    const data = await apiCall('/ai/decisions?limit=20');
    const container = document.getElementById('ai-decisions');
    
    if (!data || !data.decisions || data.decisions.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <h3>No AI Decisions</h3>
                <p>Autonomous AI decisions will appear here when the system takes action</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = data.decisions.map(decision => `
        <div class="data-item">
            <div class="data-item-header">
                <div>
                    <div class="data-item-title">${decision.decision_type || 'AI Decision'}</div>
                    <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.25rem;">
                        ${decision.reasoning || 'Automated decision by AI agent'}
                    </div>
                </div>
                <span class="badge ${decision.approved ? 'success' : 'warning'}">
                    ${decision.status || 'pending'}
                </span>
            </div>
            <div class="data-item-meta">
                <span>🤖 Agent: ${decision.agent || 'Orchestrator'}</span>
                <span>🎯 Confidence: ${Math.round((decision.confidence || 0) * 100)}%</span>
                <span>⏰ ${formatDate(decision.created_at || Date.now() / 1000)}</span>
            </div>
        </div>
    `).join('');
}

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Super SOC Platform Frontend Initialized');
    
    // Setup navigation
    setupNavigation();
    
    // Load initial dashboard
    refreshDashboard();
    
    // Setup auto-refresh (every 30 seconds)
    refreshInterval = setInterval(() => {
        const activeView = document.querySelector('.view.active');
        if (activeView && activeView.id === 'dashboard') {
            refreshDashboard();
        }
    }, 30000);
    
    // AI query on Enter key
    const aiInput = document.getElementById('ai-query-input');
    if (aiInput) {
        aiInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.ctrlKey) {
                submitAIQuery();
            }
        });
    }
    
    console.log('📡 Connected to API:', API_BASE_URL);
    showToast('Super SOC Platform Ready', 'success');
});

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
});
