// ============================================
// PERFORMANCE ANALYSIS PAGE JAVASCRIPT
// Handles graph rendering and data visualization
// ============================================

let processingTimeChart = null;
let waitingTimeChart = null;
let refreshInterval = null;
let lastDataHash = null; // Track data changes to avoid unnecessary re-renders

// Navigate back to home page
function navigateToHome() {
    window.location.href = '/';
}

// Fetch and render performance data
async function fetchPerformanceData() {
    try {
        const res = await fetch('http://127.0.0.1:8000/api/performance');
        const data = await res.json();

        // Debug: Log the received data
        console.log('Performance Data Received:', data);
        console.log('Graph1 Data:', data.graph1);
        console.log('Graph2 Data:', data.graph2);
        if (data.debug) {
            console.log('Debug Info:', data.debug);
        }

        // Create hash of data to detect changes
        const dataHash = JSON.stringify(data);

        // Only update if data actually changed
        if (dataHash !== lastDataHash) {
            lastDataHash = dataHash;

            // Update summary
            document.getElementById('test-queries').textContent = data.summary.total_test_queries;
            document.getElementById('user-queries').textContent = data.summary.user_queries;
            document.getElementById('total-analyzed').textContent = data.summary.total_queries;

            // Render graphs
            renderProcessingTimeChart(data.graph1);
            renderWaitingTimeChart(data.graph2);
        }

    } catch (err) {
        console.error('Error fetching performance data:', err);
    }
}

// Render Graph 1: Processing Time Comparison
function renderProcessingTimeChart(graphData) {
    const ctx = document.getElementById('processingTimeChart').getContext('2d');

    console.log('Rendering Processing Time Chart with data:', graphData);

    // Destroy existing chart if it exists
    if (processingTimeChart) {
        processingTimeChart.destroy();
    }

    processingTimeChart = new Chart(ctx, {
        type: 'line',
        data: graphData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        color: '#ffffff',
                        font: {
                            size: 14,
                            family: 'Inter'
                        },
                        padding: 15,
                        usePointStyle: true
                    }
                },
                title: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: 'rgba(255, 255, 255, 0.2)',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: true,
                    callbacks: {
                        label: function (context) {
                            return context.dataset.label + ': ' + context.parsed.y.toFixed(2) + ' ms';
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Number of Queries',
                        color: '#a0a0b0',
                        font: {
                            size: 13,
                            family: 'Inter'
                        }
                    },
                    ticks: {
                        color: '#a0a0b0',
                        font: {
                            size: 12
                        }
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)',
                        drawBorder: false
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Processing Time (ms)',
                        color: '#a0a0b0',
                        font: {
                            size: 13,
                            family: 'Inter'
                        }
                    },
                    ticks: {
                        color: '#a0a0b0',
                        font: {
                            size: 12
                        },
                        callback: function (value) {
                            return value.toFixed(1) + ' ms';
                        }
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)',
                        drawBorder: false
                    },
                    beginAtZero: true
                }
            },
            interaction: {
                mode: 'index',
                intersect: false
            },
            elements: {
                line: {
                    tension: 0.4,
                    fill: true
                },
                point: {
                    radius: 6,
                    hoverRadius: 8
                }
            }
        }
    });

    console.log('Processing Time Chart created successfully');
}

// Render Graph 2: Waiting Time by Urgency
function renderWaitingTimeChart(graphData) {
    const ctx = document.getElementById('waitingTimeChart').getContext('2d');

    console.log('Rendering Waiting Time Chart with data:', graphData);

    // Destroy existing chart if it exists
    if (waitingTimeChart) {
        waitingTimeChart.destroy();
    }

    waitingTimeChart = new Chart(ctx, {
        type: 'bar',
        data: graphData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        color: '#ffffff',
                        font: {
                            size: 14,
                            family: 'Inter'
                        },
                        padding: 15,
                        usePointStyle: true
                    }
                },
                title: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: 'rgba(255, 255, 255, 0.2)',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: true,
                    callbacks: {
                        label: function (context) {
                            return context.dataset.label + ': ' + context.parsed.y.toFixed(4) + ' s';
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Urgency Level',
                        color: '#a0a0b0',
                        font: {
                            size: 13,
                            family: 'Inter'
                        }
                    },
                    ticks: {
                        color: '#a0a0b0',
                        font: {
                            size: 12
                        }
                    },
                    grid: {
                        display: false,
                        drawBorder: false
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Average Waiting Time (seconds)',
                        color: '#a0a0b0',
                        font: {
                            size: 13,
                            family: 'Inter'
                        }
                    },
                    ticks: {
                        color: '#a0a0b0',
                        font: {
                            size: 12
                        },
                        callback: function (value) {
                            return value.toFixed(4) + ' s';
                        }
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)',
                        drawBorder: false
                    },
                    beginAtZero: true
                }
            },
            elements: {
                bar: {
                    borderWidth: 2,
                    borderRadius: 8,
                    borderSkipped: false
                }
            }
        }
    });

    console.log('Waiting Time Chart created successfully');
}

// Initialize: Fetch data on page load
document.addEventListener('DOMContentLoaded', () => {
    console.log('Analysis page loaded, fetching performance data...');
    fetchPerformanceData();

    // Auto-refresh every 3 seconds
    refreshInterval = setInterval(fetchPerformanceData, 3000);
});

// Cleanup: Stop auto-refresh when leaving page
window.addEventListener('beforeunload', () => {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
    if (processingTimeChart) {
        processingTimeChart.destroy();
    }
    if (waitingTimeChart) {
        waitingTimeChart.destroy();
    }
});
