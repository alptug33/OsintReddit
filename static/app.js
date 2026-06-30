// Global variables for Chart instances
let entitiesChart = null;
let sentimentChart = null;
let userActivityChart = null;

// Page Load
document.addEventListener("DOMContentLoaded", () => {
    // Load initial stats and data
    refreshDashboard();
    
    // Auto-refresh stats every 30 seconds
    setInterval(() => {
        if (document.getElementById("view-dashboard").classList.contains("active")) {
            refreshDashboard();
        }
    }, 30000);
});

// View Switcher
function switchView(viewName) {
    // Hide all views
    document.querySelectorAll(".content-view").forEach(view => {
        view.classList.remove("active");
    });
    
    // Deactivate all menu items
    document.querySelectorAll(".menu-item").forEach(item => {
        item.classList.remove("active");
    });
    
    // Show target view
    document.getElementById(`view-${viewName}`).classList.add("active");
    
    // Activate clicked menu item
    document.getElementById(`menu-btn-${viewName}`).classList.add("active");
    
    // Customize header title/subtitle
    const title = document.getElementById("page-title");
    const subtitle = document.getElementById("page-subtitle");
    
    if (viewName === 'dashboard') {
        title.innerText = "Intelligence Dashboard";
        subtitle.innerText = "Overview of retrieved social media data and threat indicators.";
        refreshDashboard();
    } else if (viewName === 'scraper') {
        title.innerText = "Scraper Console";
        subtitle.innerText = "Control room for scraping and indexing OSINT targets.";
    } else if (viewName === 'explorer') {
        title.innerText = "Database Explorer";
        subtitle.innerText = "Search, filter, and inspect the raw harvested threat database.";
        loadExplorerData();
    } else if (viewName === 'analyst') {
        title.innerText = "Target Profiler";
        subtitle.innerText = "Analyze user timeline activity patterns and metadata correlation.";
        loadAnalystTargets();
    }
}

// Scraper Form Tabs
function switchScrapeTab(tabName) {
    document.querySelectorAll(".scrape-form").forEach(form => {
        form.classList.remove("active");
    });
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.classList.remove("active");
    });
    
    document.getElementById(`form-${tabName}`).classList.add("active");
    document.getElementById(`tab-btn-${tabName}`).classList.add("active");
}

// Explorer Data Tabs
let currentExplorerTab = 'posts';
function switchExplorerTab(tabName) {
    currentExplorerTab = tabName;
    document.querySelectorAll(".filter-tab").forEach(btn => {
        btn.classList.remove("active");
    });
    document.querySelectorAll(".data-table").forEach(table => {
        table.classList.remove("active-table");
    });
    
    document.getElementById(`filter-btn-${tabName}`).classList.add("active");
    document.getElementById(`table-explorer-${tabName}`).classList.add("active-table");
    
    loadExplorerData();
}

// Console Functions
function logToConsole(text, type = "info") {
    const consoleBox = document.getElementById("console-output");
    const line = document.createElement("span");
    const timestamp = new Date().toLocaleTimeString();
    
    line.className = `console-line ${type}`;
    line.innerText = `[${timestamp}] ${text}`;
    consoleBox.appendChild(line);
    consoleBox.scrollTop = consoleBox.scrollHeight;
}

function clearConsole() {
    const consoleBox = document.getElementById("console-output");
    consoleBox.innerHTML = '<span class="console-line system">[SYSTEM] Console cleared. Scraper idle...</span>';
}

// Dashboard Refresh
async function refreshDashboard() {
    try {
        const response = await fetch("/api/dashboard/stats");
        if (!response.ok) throw new Error("API error");
        const stats = await response.json();
        
        // Update stats cards
        document.getElementById("stat-posts-count").innerText = stats.total_posts;
        document.getElementById("stat-users-count").innerText = stats.total_users;
        document.getElementById("stat-entities-count").innerText = stats.total_entities;
        
        // Status indicator
        const statusText = document.getElementById("scraper-status-text");
        statusText.innerText = stats.scraper_mode === "REAL_API" ? "REDDIT API LIVE" : "MOCK DATABASE CONNECTED";
        
        // Threat level determination
        const threatLevel = document.getElementById("stat-threat-level");
        const totalEnt = stats.total_entities;
        if (totalEnt > 50) {
            threatLevel.innerText = "CRITICAL";
            threatLevel.style.color = "var(--accent-red)";
        } else if (totalEnt > 20) {
            threatLevel.innerText = "HIGH";
            threatLevel.style.color = "var(--accent-yellow)";
        } else {
            threatLevel.innerText = "MEDIUM";
            threatLevel.style.color = "var(--accent-blue)";
        }

        // Render Dashboard Charts
        renderEntitiesChart(stats.entities_breakdown);
        renderSentimentChart(stats.sentiment_distribution);
        
        // Load recent entities
        loadRecentEntities();
    } catch (e) {
        console.error(e);
        logToConsole("Failed to retrieve dashboard metrics from server.", "error");
    }
}

// Render entities breakdown bar chart
function renderEntitiesChart(breakdown) {
    const ctx = document.getElementById('chart-entities').getContext('2d');
    if (entitiesChart) {
        entitiesChart.destroy();
    }
    
    const labels = ['Emails', 'Phone Numbers', 'IP Addresses', 'BTC Addresses', 'ETH Addresses'];
    const data = [
        breakdown.email,
        breakdown.phone,
        breakdown.ip_address,
        breakdown.crypto_btc,
        breakdown.crypto_eth
    ];

    entitiesChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Count',
                data: data,
                backgroundColor: [
                    'rgba(0, 210, 255, 0.45)',
                    'rgba(255, 183, 3, 0.45)',
                    'rgba(157, 78, 221, 0.45)',
                    'rgba(57, 255, 20, 0.45)',
                    'rgba(0, 200, 80, 0.45)'
                ],
                borderColor: [
                    'rgba(0, 210, 255, 1)',
                    'rgba(255, 183, 3, 1)',
                    'rgba(157, 78, 221, 1)',
                    'rgba(57, 255, 20, 1)',
                    'rgba(0, 200, 80, 1)'
                ],
                borderWidth: 1.5,
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8b949e', font: { family: 'Inter' } }
                },
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8b949e', font: { family: 'Inter' }, stepSize: 1 }
                }
            }
        }
    });
}

// Render sentiment distribution doughnut chart
function renderSentimentChart(sentimentDist) {
    const ctx = document.getElementById('chart-sentiment').getContext('2d');
    if (sentimentChart) {
        sentimentChart.destroy();
    }

    sentimentChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Positive', 'Neutral', 'Negative'],
            datasets: [{
                data: [sentimentDist.POSITIVE, sentimentDist.NEUTRAL, sentimentDist.NEGATIVE],
                backgroundColor: [
                    'rgba(57, 255, 20, 0.4)',
                    'rgba(255, 255, 255, 0.08)',
                    'rgba(255, 56, 56, 0.4)'
                ],
                borderColor: [
                    'rgba(57, 255, 20, 1)',
                    'rgba(255, 255, 255, 0.2)',
                    'rgba(255, 56, 56, 1)'
                ],
                borderWidth: 1.5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: { color: '#f0f6fc', font: { family: 'Inter', size: 11 } }
                }
            },
            cutout: '65%'
        }
    });
}

// Recent entities loader
async function loadRecentEntities() {
    try {
        const response = await fetch("/api/results/entities");
        if (!response.ok) throw new Error("API error");
        const entities = await response.json();
        
        const tbody = document.querySelector("#dashboard-recent-entities-table tbody");
        tbody.innerHTML = "";
        
        // Show up to 5 items
        entities.slice(0, 5).forEach(ent => {
            const tr = document.createElement("tr");
            
            // Format type badge
            let typeBadge = `<span class="badge badge-email">EMAIL</span>`;
            if (ent.entity_type === "phone") typeBadge = `<span class="badge badge-phone">PHONE</span>`;
            if (ent.entity_type === "ip_address") typeBadge = `<span class="badge badge-ip">IP</span>`;
            if (ent.entity_type.startsWith("crypto")) typeBadge = `<span class="badge badge-crypto">${ent.entity_type.substring(7).toUpperCase()}</span>`;
            
            // Context with highlighted entity
            const regex = new RegExp(`(${ent.entity_value})`, "gi");
            const highlightedContext = ent.context.replace(regex, `<span class="highlight-val">$1</span>`);
            
            const dateStr = new Date(ent.extracted_at).toLocaleDateString();
            
            tr.innerHTML = `
                <td>${typeBadge}</td>
                <td><code style="color:var(--accent-blue)">${ent.entity_value}</code></td>
                <td>${highlightedContext}</td>
                <td><code style="color:var(--text-secondary)">${ent.source_id}</code></td>
                <td>${dateStr}</td>
            `;
            tbody.appendChild(tr);
        });
        
        if (entities.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--text-secondary)">No threat intelligence entities indexed yet. Run the scraper.</td></tr>`;
        }
    } catch (e) {
        console.error(e);
    }
}

// Scraper Trigger: Subreddit
async function triggerSubredditScrape() {
    const input = document.getElementById("input-subreddit");
    const limit = document.getElementById("range-limit").value;
    const btn = document.getElementById("btn-trigger-subreddit");
    const sub = input.value.trim().toLowerCase();
    
    if (!sub) return;
    
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Processing Crawl...`;
    logToConsole(`Crawling r/${sub} (limit: ${limit}). Establishing connection...`, "info");
    
    try {
        const response = await fetch(`/api/scrape/subreddit?subreddit=${sub}&limit=${limit}`, {
            method: "POST"
        });
        const result = await response.json();
        
        if (response.ok) {
            logToConsole(`Scrape successful! Method: ${result.mode}`, "success");
            logToConsole(`Retrieved & analyzed ${result.new_posts_saved} new posts. Extracted ${result.osint_entities_extracted} OSINT entities.`, "success");
            // Clear input
            input.value = "";
        } else {
            logToConsole(`Crawl failure: ${result.detail}`, "error");
        }
    } catch (e) {
        logToConsole(`Connection error while crawling: ${e.message}`, "error");
    } finally {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-circle-play"></i> Trigger Crawl & Extract`;
        refreshDashboard();
    }
}

// Scraper Trigger: User
async function triggerUserScrape() {
    const input = document.getElementById("input-username");
    const btn = document.getElementById("btn-trigger-user");
    const user = input.value.trim();
    
    if (!user) return;
    
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Retrieving...`;
    logToConsole(`Starting intelligence harvesting on target u/${user}...`, "info");
    
    try {
        const response = await fetch(`/api/scrape/user?username=${user}`, {
            method: "POST"
        });
        const result = await response.json();
        
        if (response.ok) {
            logToConsole(`User u/${user} profiled successfully. Created at: ${new Date(result.user.created_utc * 1000).toLocaleDateString()}`, "success");
            logToConsole(`Link Karma: ${result.user.link_karma} | Comment Karma: ${result.user.comment_karma}`, "success");
            input.value = "";
        } else {
            logToConsole(`Profiling failed: ${result.detail}`, "error");
        }
    } catch (e) {
        logToConsole(`Connection error while profiling target: ${e.message}`, "error");
    } finally {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-magnifying-glass"></i> Gather Profile Intelligence`;
        refreshDashboard();
    }
}

// Explorer Data Load
let explorerData = { posts: [], entities: [], users: [] };

async function loadExplorerData() {
    const tablePosts = document.querySelector("#table-explorer-posts tbody");
    const tableEntities = document.querySelector("#table-explorer-entities tbody");
    const tableUsers = document.querySelector("#table-explorer-users tbody");
    
    try {
        if (currentExplorerTab === 'posts') {
            tablePosts.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--text-secondary)">Loading posts...</td></tr>`;
            const response = await fetch("/api/results/posts");
            explorerData.posts = await response.json();
            
            tablePosts.innerHTML = "";
            explorerData.posts.forEach(post => {
                const tr = document.createElement("tr");
                const dateStr = new Date(post.created_utc * 1000).toLocaleDateString();
                
                let sentBadge = `<span class="badge badge-neu">NEUTRAL (${post.sentiment_score})</span>`;
                if (post.sentiment_label === "POSITIVE") sentBadge = `<span class="badge badge-pos">POS (+${post.sentiment_score})</span>`;
                if (post.sentiment_label === "NEGATIVE") sentBadge = `<span class="badge badge-neg">NEG (${post.sentiment_score})</span>`;
                
                tr.innerHTML = `
                    <td><span style="color:var(--accent-blue);font-weight:600">r/${post.subreddit}</span></td>
                    <td>u/${post.author}</td>
                    <td><strong style="color:#fff">${post.title}</strong></td>
                    <td>${sentBadge}</td>
                    <td>${post.score}</td>
                    <td>${dateStr}</td>
                    <td><button class="btn btn-secondary" style="padding:0.3rem 0.6rem;font-size:0.75rem" onclick="viewPostComments('${post.id}')">Details</button></td>
                `;
                tablePosts.appendChild(tr);
            });
            
            if (explorerData.posts.length === 0) {
                tablePosts.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--text-secondary)">No posts scraped yet.</td></tr>`;
            }
        } 
        else if (currentExplorerTab === 'entities') {
            tableEntities.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-secondary)">Loading threat indicators...</td></tr>`;
            const response = await fetch("/api/results/entities");
            explorerData.entities = await response.json();
            
            tableEntities.innerHTML = "";
            explorerData.entities.forEach(ent => {
                const tr = document.createElement("tr");
                
                let typeBadge = `<span class="badge badge-email">EMAIL</span>`;
                if (ent.entity_type === "phone") typeBadge = `<span class="badge badge-phone">PHONE</span>`;
                if (ent.entity_type === "ip_address") typeBadge = `<span class="badge badge-ip">IP</span>`;
                if (ent.entity_type.startsWith("crypto")) typeBadge = `<span class="badge badge-crypto">${ent.entity_type.substring(7).toUpperCase()}</span>`;
                
                const regex = new RegExp(`(${ent.entity_value})`, "gi");
                const highlightedContext = ent.context.replace(regex, `<span class="highlight-val">$1</span>`);
                
                const dateStr = new Date(ent.extracted_at).toLocaleDateString();
                
                tr.innerHTML = `
                    <td>${typeBadge}</td>
                    <td><code style="color:var(--accent-blue);font-size:0.9rem">${ent.entity_value}</code></td>
                    <td>${highlightedContext}</td>
                    <td><code>${ent.source_id}</code></td>
                    <td><span style="text-transform:uppercase;font-weight:600">${ent.source_type}</span></td>
                    <td>${dateStr}</td>
                `;
                tableEntities.appendChild(tr);
            });
            
            if (explorerData.entities.length === 0) {
                tableEntities.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-secondary)">No OSINT targets indexed.</td></tr>`;
            }
        } 
        else if (currentExplorerTab === 'users') {
            tableUsers.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-secondary)">Loading user profiles...</td></tr>`;
            const response = await fetch("/api/results/users");
            explorerData.users = await response.json();
            
            tableUsers.innerHTML = "";
            explorerData.users.forEach(user => {
                const tr = document.createElement("tr");
                const createdStr = new Date(user.created_utc * 1000).toLocaleDateString();
                const fetchedStr = new Date(user.fetched_at).toLocaleDateString();
                
                tr.innerHTML = `
                    <td><strong style="color:var(--accent-purple)">u/${user.username}</strong></td>
                    <td>${user.link_karma}</td>
                    <td>${user.comment_karma}</td>
                    <td>${createdStr}</td>
                    <td>${user.is_gold ? 'YES' : 'NO'}</td>
                    <td>${fetchedStr}</td>
                `;
                tableUsers.appendChild(tr);
            });
            
            if (explorerData.users.length === 0) {
                tableUsers.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-secondary)">No users profiled.</td></tr>`;
            }
        }
    } catch (e) {
        console.error(e);
        logToConsole("Failed loading database information.", "error");
    }
}

// In-Browser Database Filter
function filterExplorerData() {
    const searchVal = document.getElementById("explorer-search").value.toLowerCase();
    const rows = document.querySelectorAll(`.active-table tbody tr`);
    
    rows.forEach(row => {
        const text = row.innerText.toLowerCase();
        if (text.includes(searchVal)) {
            row.style.display = "";
        } else {
            row.style.display = "none";
        }
    });
}

// Dummy Action: Details View
function viewPostComments(postId) {
    switchView('scraper');
    logToConsole(`Analyzing structure details for object record [${postId}]...`, "info");
}

// Analyst Target Report loading
async function loadAnalystTargets() {
    const select = document.getElementById("analyst-target-select");
    
    try {
        const response = await fetch("/api/results/users");
        const users = await response.json();
        
        select.innerHTML = '<option value="">-- Select an indexed target --</option>';
        users.forEach(user => {
            const opt = document.createElement("option");
            opt.value = user.username;
            opt.innerText = `u/${user.username}`;
            select.appendChild(opt);
        });
    } catch (e) {
        console.error(e);
    }
}

async function loadTargetReport() {
    const select = document.getElementById("analyst-target-select");
    const username = select.value;
    const reportGrid = document.getElementById("analyst-report-container");
    
    if (!username) {
        reportGrid.classList.remove("active");
        return;
    }
    
    try {
        // Get user general info
        const userRes = await fetch("/api/results/users");
        const users = await userRes.json();
        const userDetails = users.find(u => u.username === username);
        
        // Get user statistics
        const statsRes = await fetch(`/api/user-stats/${username}`);
        const stats = await statsRes.json();
        
        // Show report
        reportGrid.classList.add("active");
        
        document.getElementById("report-username").innerText = `u/${username}`;
        document.getElementById("report-karma").innerText = `Comment Karma: ${userDetails.comment_karma} | Link Karma: ${userDetails.link_karma} | Account Created: ${new Date(userDetails.created_utc * 1000).toLocaleDateString()}`;
        
        // Badge threat label
        const badge = document.getElementById("report-badge");
        if (stats.sentiment_average < -0.2) {
            badge.innerText = "THREAT SUSPECT";
            badge.style.background = "rgba(255, 56, 56, 0.15)";
            badge.style.color = "var(--accent-red)";
            badge.style.borderColor = "var(--accent-red)";
        } else {
            badge.innerText = "MONITORED TARGET";
            badge.style.background = "rgba(0, 210, 255, 0.15)";
            badge.style.color = "var(--accent-blue)";
            badge.style.borderColor = "var(--accent-blue)";
        }
        
        // Sentiment alignment
        const scoreCircle = document.getElementById("report-sentiment-score");
        scoreCircle.innerText = (stats.sentiment_average > 0 ? "+" : "") + stats.sentiment_average;
        scoreCircle.className = "sentiment-score-circle";
        
        const label = document.getElementById("report-sentiment-label");
        if (stats.sentiment_average > 0.15) {
            scoreCircle.classList.add("positive");
            label.innerText = "POSITIVE ACCENT";
            label.style.color = "var(--accent-green)";
        } else if (stats.sentiment_average < -0.15) {
            scoreCircle.classList.add("negative");
            label.innerText = "NEGATIVE / HACK BIAS";
            label.style.color = "var(--accent-red)";
        } else {
            scoreCircle.classList.add("neutral");
            label.innerText = "NEUTRAL SPEECH";
            label.style.color = "var(--text-secondary)";
        }
        
        // Render Hourly distribution chart
        renderUserActivityChart(stats.hourly_distribution);
    } catch (e) {
        console.error(e);
    }
}

function renderUserActivityChart(hourlyDist) {
    const ctx = document.getElementById('chart-user-activity').getContext('2d');
    if (userActivityChart) {
        userActivityChart.destroy();
    }
    
    const labels = Array.from({length: 24}, (_, i) => `${i.toString().padStart(2, '0')}:00`);
    const data = Object.values(hourlyDist);

    // Create gradient
    const gradient = ctx.createLinearGradient(0, 0, 0, 300);
    gradient.addColorStop(0, 'rgba(157, 78, 221, 0.6)');
    gradient.addColorStop(1, 'rgba(0, 210, 255, 0.1)');

    userActivityChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Submissions Count',
                data: data,
                fill: true,
                backgroundColor: gradient,
                borderColor: 'rgba(157, 78, 221, 1)',
                borderWidth: 2,
                pointBackgroundColor: 'rgba(0, 210, 255, 1)',
                pointBorderColor: '#fff',
                pointRadius: 4,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8b949e', font: { family: 'Inter', size: 10 } }
                },
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8b949e', font: { family: 'Inter' }, stepSize: 1 }
                }
            }
        }
    });
}
