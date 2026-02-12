// ============================================
// MAIN PAGE JAVASCRIPT
// Handles query submission and statistics updates
// ============================================

let statsInterval = null;
let lastQueryCount = 0; // Track when new queries are added
let previousExecutedQueries = []; // Track previous queries to detect changes

// Toggle query section visibility
function toggleQuerySection() {
  const section = document.getElementById('query-section');
  section.classList.toggle('hidden');
}

// Navigate to performance analysis page
function navigateToAnalysis() {
  window.location.href = '/analysis';
}

// Send query to backend
async function sendQuery() {
  const queryInput = document.getElementById('query');
  const query = queryInput.value.trim();

  if (!query) {
    alert('Please enter a query.');
    return;
  }

  try {
    // Show loading state
    const submitBtn = document.querySelector('.btn-submit');
    const originalText = submitBtn.innerHTML;
    submitBtn.innerHTML = '<span class="loading"></span> Processing...';
    submitBtn.disabled = true;

    const res = await fetch('http://127.0.0.1:8000/api/process', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query })
    });

    const data = await res.json();

    // Restore button
    submitBtn.innerHTML = originalText;
    submitBtn.disabled = false;

    // Show response card
    const responseCard = document.getElementById('response-card');
    responseCard.classList.remove('hidden');

    // Update domain
    document.getElementById('domain').textContent = `Domain: ${data.domain}`;

    // Update urgency badge
    const urgencyEl = document.getElementById('urgency');
    urgencyEl.textContent = `Urgency: ${data.urgency}`;
    urgencyEl.className = `badge ${data.urgency}`;

    // Update answer text
    document.getElementById('answer').textContent = data.response;

    // Clear input
    queryInput.value = '';

    // Immediately fetch updated statistics
    fetchStatistics();

  } catch (err) {
    console.error('Error:', err);
    alert('Something went wrong. Please check the console and ensure the server is running.');

    // Restore button
    const submitBtn = document.querySelector('.btn-submit');
    submitBtn.innerHTML = '<span class="btn-icon">🚀</span> Process Query';
    submitBtn.disabled = false;
  }
}

// Fetch and update statistics
async function fetchStatistics() {
  try {
    const res = await fetch('http://127.0.0.1:8000/api/statistics');
    const stats = await res.json();

    // Check if new query was added
    const hasNewQuery = stats.total_queries > lastQueryCount;
    lastQueryCount = stats.total_queries;

    // Update total queries with animation
    updateCounterWithAnimation('total-queries', stats.total_queries, hasNewQuery);

    // Update urgency counts with animation
    updateCounterWithAnimation('high-count', stats.queries_by_urgency.high, hasNewQuery);
    updateCounterWithAnimation('medium-count', stats.queries_by_urgency.medium, hasNewQuery);
    updateCounterWithAnimation('low-count', stats.queries_by_urgency.low, hasNewQuery);

    // Update average waiting times
    document.getElementById('high-wait').textContent =
      (stats.avg_waiting_times.high * 1000000).toFixed(3) + ' µs';
    document.getElementById('medium-wait').textContent =
      (stats.avg_waiting_times.medium * 1000000).toFixed(3) + ' µs';
    document.getElementById('low-wait').textContent =
      (stats.avg_waiting_times.low * 1000000).toFixed(3) + ' µs';

    // Update recent queries with animation ONLY if new query was added
    updateRecentQueries(stats.last_executed, hasNewQuery);

  } catch (err) {
    console.error('Error fetching statistics:', err);
  }
}

// Update counter with smooth animation (only when value changes)
function updateCounterWithAnimation(elementId, newValue, forceAnimation = false) {
  const element = document.getElementById(elementId);
  const currentValue = parseInt(element.textContent) || 0;

  if (currentValue !== newValue) {
    element.textContent = newValue;

    // Only animate if forced (new query) or value changed
    if (forceAnimation) {
      // Add pulse animation
      element.style.transform = 'scale(1.2)';
      element.style.color = '#4facfe';

      setTimeout(() => {
        element.style.transform = 'scale(1)';
        element.style.color = '';
      }, 200);
    }
  }
}

// Update recent queries list with conditional animation
function updateRecentQueries(queries, hasNewQuery = false) {
  const recentList = document.getElementById('recent-list');

  if (!queries || queries.length === 0) {
    recentList.innerHTML = '<p class="empty-state">No queries executed yet</p>';
    previousExecutedQueries = [];
    return;
  }

  // Reverse to show most recent first
  const sortedQueries = [...queries].reverse();

  // Check if the first query is actually new (different from previous first query)
  const isActuallyNewQuery = hasNewQuery && (
    previousExecutedQueries.length === 0 ||
    previousExecutedQueries[0]?.query !== sortedQueries[0]?.query ||
    previousExecutedQueries[0]?.executed_at !== sortedQueries[0]?.executed_at
  );

  // Update previous queries tracker
  previousExecutedQueries = sortedQueries;

  // Generate HTML for queries
  const queriesHTML = sortedQueries.map((q, index) => `
    <div class="recent-item ${q.urgency} ${isActuallyNewQuery && index === 0 ? 'new-item' : ''}" 
         data-query-id="${q.executed_at}">
      <div class="recent-item-header">
        <span class="recent-item-query">${truncateText(q.query, 60)}</span>
        <div class="recent-item-meta">
          <span class="recent-item-badge" style="background: ${getUrgencyColor(q.urgency)}">
            ${q.urgency.toUpperCase()}
          </span>
        </div>
      </div>
      <div style="font-size: 0.85rem; color: var(--color-text-secondary); margin-top: 0.5rem;">
        Domain: ${q.domain} | Wait: ${q.waiting_time.toFixed(3)}s
      </div>
    </div>
  `).join('');

  recentList.innerHTML = queriesHTML;

  // If actually new query, trigger animation on the first item
  if (isActuallyNewQuery) {
    const firstItem = recentList.querySelector('.new-item');
    if (firstItem) {
      // Force reflow to restart animation
      firstItem.style.animation = 'none';
      firstItem.offsetHeight; // Trigger reflow
      firstItem.style.animation = '';
    }
  }
}

// Helper: Truncate text
function truncateText(text, maxLength) {
  if (text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
}

// Helper: Get urgency color
function getUrgencyColor(urgency) {
  const colors = {
    high: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
    medium: 'linear-gradient(135deg, #ffa502 0%, #ffd32a 100%)',
    low: 'linear-gradient(135deg, #26de81 0%, #20bf6b 100%)'
  };
  return colors[urgency] || colors.low;
}

// Initialize: Fetch statistics on page load
document.addEventListener('DOMContentLoaded', () => {
  fetchStatistics();

  // Auto-refresh statistics every 2 seconds (increased from 1s to reduce flicker)
  statsInterval = setInterval(fetchStatistics, 2000);
});

// Cleanup: Stop auto-refresh when leaving page
window.addEventListener('beforeunload', () => {
  if (statsInterval) {
    clearInterval(statsInterval);
  }
});

// Allow Enter key to submit (with Shift+Enter for new line)
document.addEventListener('DOMContentLoaded', () => {
  const textarea = document.getElementById('query');
  if (textarea) {
    textarea.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendQuery();
      }
    });
  }
});
