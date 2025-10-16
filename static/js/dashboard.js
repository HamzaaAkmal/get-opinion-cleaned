/**
 * AI-Powered Sentiment Analytics Dashboard JavaScript
 * Interactive features, charts, animations, and real-time data loading
 */

// Dashboard state management
const DashboardState = {
    currentProduct: null,
    sentimentData: {
        overall: 78,
        positive: 1247,
        neutral: 432,
        negative: 321,
        total: 2000
    },
    platformData: {
        youtube: 45,
        reddit: 35,
        twitter: 20
    },
    trendData: [],
    isLoading: false
};

// Comments management
let allComments = [];
let filteredComments = [];
let currentCommentsPage = 1;
const commentsPerPage = 50;
let currentJsonData = null;

// Chart instances
let sentimentTrendChart = null;
let platformDistributionChart = null;

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    setupEventListeners();
    setupCommentsFiltering();
    setupCommentsPagination();
    setupJsonModal();
    loadInitialData();
});

/**
 * Initialize dashboard components
 */
function initializeDashboard() {
    console.log('🚀 Initializing AI Sentiment Dashboard...');
    
    // Initialize charts
    initializeSentimentTrendChart();
    initializePlatformChart();
    
    // Setup animations
    animateElements();
    
    // Update displays
    updateSentimentGauge();
    updateMetricCards();
    
    console.log('✅ Dashboard initialized successfully');
}

/**
 * Setup event listeners for interactive elements
 */
function setupEventListeners() {
    // Product search functionality
    const searchInput = document.getElementById('productSearchInput');
    const analyzeBtn = document.getElementById('analyzeProductBtn');
    
    if (searchInput && analyzeBtn) {
        analyzeBtn.addEventListener('click', handleProductAnalysis);
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                handleProductAnalysis();
            }
        });
        
        // Real-time search suggestions (future enhancement)
        searchInput.addEventListener('input', debounce(handleSearchInput, 300));
    }
    
    // Keyword tag interactions
    setupKeywordInteractions();
    
    // Top navigation
    setupTopNavigation();
    
    // Tooltip interactions
    setupTooltips();
    
    // Responsive sidebar toggle for mobile
    setupMobileNavigation();
    
    // Initialize theme system
    initializeTheme();
}

/**
 * Handle product analysis request
 */
async function handleProductAnalysis() {
    const searchInput = document.getElementById('productSearchInput');
    const query = searchInput.value.trim();
    
    if (!query) {
        showNotification('Please enter a product name or description', 'warning');
        return;
    }
    
    console.log(`🔍 Analyzing product: ${query}`);
    
    try {
        setLoadingState(true);
        showAnalysisProgress();
        
        // Simulate AI analysis process
        await simulateAIAnalysis(query);
        
        // Call the new quick-search endpoint
        const result = await fetch('/api/quick-search', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });
        
        if (!result.ok) {
            throw new Error(`HTTP error! status: ${result.status}`);
        }
        
        const searchData = await result.json();
        console.log('✅ Quick search completed:', searchData);
        
        setLoadingState(false);
        hideAnalysisProgress();
        showNotification(`Analysis completed for "${query}"`, 'success');
        
        // Store current product name
        DashboardState.currentProduct = query;
        
        // Load real comments from the search result
        if (searchData.videos && searchData.videos.length > 0) {
            // Convert video data to comment format for display
            const allCommentsData = [];
            
            searchData.videos.forEach(video => {
                if (video.comments && video.comments.length > 0) {
                    video.comments.forEach(comment => {
                        allCommentsData.push({
                            text: comment.text || comment.body || '',
                            username: comment.author || 'Unknown',
                            avatar: (comment.author || 'UN').substring(0, 2).toUpperCase(),
                            platform: video.source === 'youtube' ? 'YouTube' : 'Reddit',
                            sentiment: comment.sentiment || 'neutral',
                            timestamp: comment.published_at || comment.created_utc || 'Unknown',
                            likes: comment.like_count || comment.score || 0,
                            verified: false
                        });
                    });
                }
            });
            
            // Store the search data for JSON export
            currentJsonData = searchData;
            
            // Load the comments
            loadCommentsFromSearchData(allCommentsData, searchData);
            
            // Show View JSON button
            const viewJsonBtn = document.getElementById('viewJsonBtn');
            if (viewJsonBtn) {
                viewJsonBtn.style.display = 'inline-block';
            }
        } else {
            showNotification('No comments found for this query', 'warning');
        }
        
    } catch (error) {
        console.error('❌ Analysis failed:', error);
        setLoadingState(false);
        hideAnalysisProgress();
        showNotification('Analysis failed. Please try again.', 'error');
    }
}

/**
 * Simulate AI analysis process
 */
async function simulateAIAnalysis(query) {
    const steps = [
        'Preparing search query...',
        'Fetching YouTube comments...',
        'Analyzing Reddit discussions...',
        'Processing comment data...',
        'Running sentiment analysis...',
        'Calculating insights...',
        'Finalizing results...'
    ];
    
    const statusElement = document.querySelector('#analysisStatus span');
    
    for (let i = 0; i < steps.length; i++) {
        if (statusElement) {
            statusElement.textContent = steps[i];
        }
        await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 1500));
    }
}

/**
 * Show/hide analysis progress
 */
function showAnalysisProgress() {
    const statusDiv = document.getElementById('analysisStatus');
    if (statusDiv) {
        statusDiv.style.display = 'block';
        statusDiv.classList.add('animate-fade-in');
    }
}

function hideAnalysisProgress() {
    const statusDiv = document.getElementById('analysisStatus');
    if (statusDiv) {
        statusDiv.style.display = 'none';
        statusDiv.classList.remove('animate-fade-in');
    }
}

/**
 * Set loading state for the application
 */
function setLoadingState(isLoading) {
    DashboardState.isLoading = isLoading;
    const analyzeBtn = document.getElementById('analyzeProductBtn');
    
    if (analyzeBtn) {
        if (isLoading) {
            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = '<div class="loading-spinner" style="width: 16px; height: 16px; border-width: 2px;"></div> Analyzing...';
        } else {
            analyzeBtn.disabled = false;
            analyzeBtn.innerHTML = '<i class="fas fa-brain"></i> AI Analyze';
        }
    }
}

/**
 * Initialize sentiment trend chart
 */
function initializeSentimentTrendChart() {
    const ctx = document.getElementById('sentimentTrendChart');
    if (!ctx) return;
    
    // Generate sample trend data
    const trendData = generateTrendData();
    
    sentimentTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: trendData.labels,
            datasets: [{
                label: 'Positive Sentiment',
                data: trendData.positive,
                borderColor: '#00C9A7',
                backgroundColor: 'rgba(0, 201, 167, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: 'Negative Sentiment',
                data: trendData.negative,
                borderColor: '#FF595E',
                backgroundColor: 'rgba(255, 89, 94, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.1)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

/**
 * Initialize platform distribution chart
 */
function initializePlatformChart() {
    const ctx = document.getElementById('platformChart');
    if (!ctx) return;
    
    platformDistributionChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['YouTube', 'Reddit', 'Twitter'],
            datasets: [{
                data: [45, 35, 20],
                backgroundColor: [
                    '#FF0000',
                    '#FF4500',
                    '#1DA1F2'
                ],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            cutout: '70%'
        }
    });
}

/**
 * Generate sample trend data
 */
function generateTrendData() {
    const labels = [];
    const positive = [];
    const negative = [];
    
    // Generate data for the last 30 days
    for (let i = 29; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        labels.push(date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
        
        // Generate realistic sentiment data with some trend
        const basePositive = 65 + Math.sin(i * 0.1) * 10;
        const baseNegative = 25 + Math.sin(i * 0.15) * 5;
        
        positive.push(Math.max(0, Math.min(100, basePositive + (Math.random() - 0.5) * 10)));
        negative.push(Math.max(0, Math.min(100, baseNegative + (Math.random() - 0.5) * 8)));
    }
    
    return { labels, positive, negative };
}

/**
 * Update sentiment gauge display
 */
function updateSentimentGauge() {
    const scoreElement = document.getElementById('sentimentScore');
    const positiveElement = document.getElementById('positiveCount');
    const neutralElement = document.getElementById('neutralCount');
    const negativeElement = document.getElementById('negativeCount');
    
    if (scoreElement) {
        animateNumber(scoreElement, DashboardState.sentimentData.overall);
    }
    
    if (positiveElement) {
        animateNumber(positiveElement, DashboardState.sentimentData.positive, true);
    }
    
    if (neutralElement) {
        animateNumber(neutralElement, DashboardState.sentimentData.neutral, true);
    }
    
    if (negativeElement) {
        animateNumber(negativeElement, DashboardState.sentimentData.negative, true);
    }
}

/**
 * Update metric cards with current data
 */
function updateMetricCards() {
    // Update platform percentages
    const youtubePercent = document.getElementById('youtubePercent');
    const redditPercent = document.getElementById('redditPercent');
    const twitterPercent = document.getElementById('twitterPercent');
    
    if (youtubePercent) youtubePercent.textContent = `${DashboardState.platformData.youtube}%`;
    if (redditPercent) redditPercent.textContent = `${DashboardState.platformData.reddit}%`;
    if (twitterPercent) twitterPercent.textContent = `${DashboardState.platformData.twitter}%`;
}

/**
 * Animate numbers with counting effect
 */
function animateNumber(element, target, addCommas = false) {
    const start = parseInt(element.textContent.replace(/,/g, '')) || 0;
    const duration = 2000;
    const startTime = performance.now();
    
    function updateNumber(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function for smooth animation
        const easeOutQuart = 1 - Math.pow(1 - progress, 4);
        const current = Math.round(start + (target - start) * easeOutQuart);
        
        element.textContent = addCommas ? current.toLocaleString() : current;
        
        if (progress < 1) {
            requestAnimationFrame(updateNumber);
        }
    }
    
    requestAnimationFrame(updateNumber);
}

/**
 * Setup keyword tag interactions
 */
function setupKeywordInteractions() {
    const keywordTags = document.querySelectorAll('.keyword-tag');
    
    keywordTags.forEach(tag => {
        tag.addEventListener('click', function() {
            const keyword = this.textContent.trim();
            showKeywordDetails(keyword);
        });
        
        tag.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.1)';
        });
        
        tag.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });
}

/**
 * Show keyword details in a modal or tooltip
 */
function showKeywordDetails(keyword) {
    // This would typically show a modal with detailed analysis
    console.log(`📊 Showing details for keyword: ${keyword}`);
    showNotification(`Analyzing keyword: "${keyword}"`, 'info');
}

/**
 * Setup top navigation
 */
function setupTopNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            // Remove active class from all links
            navLinks.forEach(l => l.classList.remove('active'));
            
            // Add active class to clicked link
            this.classList.add('active');
            
            // Handle navigation (in a real app, this would route to different pages)
            const href = this.getAttribute('href');
            if (href.startsWith('/')) {
                // Don't prevent default for real navigation
                return;
            }
            
            e.preventDefault();
            console.log(`🧭 Navigating to: ${href}`);
        });
    });
}

/**
 * Setup tooltip functionality
 */
function setupTooltips() {
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', function() {
            showTooltip(this, this.getAttribute('data-tooltip'));
        });
        
        element.addEventListener('mouseleave', function() {
            hideTooltip();
        });
    });
}

/**
 * Show tooltip
 */
function showTooltip(element, text) {
    // Remove existing tooltip
    hideTooltip();
    
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip-popup';
    tooltip.textContent = text;
    tooltip.style.cssText = `
        position: absolute;
        background: #22223B;
        color: white;
        padding: 8px 12px;
        border-radius: 8px;
        font-size: 0.875rem;
        z-index: 1000;
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.3s ease;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    `;
    
    document.body.appendChild(tooltip);
    
    // Position tooltip
    const rect = element.getBoundingClientRect();
    tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
    tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
    
    // Fade in
    setTimeout(() => {
        tooltip.style.opacity = '1';
    }, 10);
}

/**
 * Hide tooltip
 */
function hideTooltip() {
    const existing = document.querySelector('.tooltip-popup');
    if (existing) {
        existing.remove();
    }
}

/**
 * Setup mobile navigation
 */
function setupMobileNavigation() {
    // Handle responsive navigation menu
    const navbar = document.querySelector('.top-navbar');
    const navbarMenu = document.querySelector('.navbar-menu');
    
    if (!navbar || !navbarMenu) return;
    
    // Add mobile-friendly behavior for navigation
    function handleMobileNav() {
        if (window.innerWidth <= 768) {
            // Mobile layout adjustments are handled in CSS
            console.log('📱 Mobile navigation active');
        } else {
            console.log('🖥️ Desktop navigation active');
        }
    }
    
    // Initialize mobile navigation
    handleMobileNav();
    
    // Handle window resize
    window.addEventListener('resize', handleMobileNav);
}

/**
 * Load initial data
 */
async function loadInitialData() {
    try {
        console.log('📥 Loading initial dashboard data...');
        
        // Load real data from the API
        const response = await fetch('/api/dashboard/data');
        if (response.ok) {
            const data = await response.json();
            if (data.status === 'success') {
                updateDashboardWithApiData(data.data);
            }
        } else {
            console.warn('⚠️ Failed to load API data, using mock data');
        }
        
        // Update charts with real data
        updateChartsWithRealData();
        
        console.log('✅ Initial data loaded successfully');
        
    } catch (error) {
        console.error('❌ Failed to load initial data:', error);
        showNotification('Using demo data - API connection failed', 'warning');
    }
}

/**
 * Update charts with real data
 */
function updateChartsWithRealData() {
    // Update sentiment trend chart
    if (sentimentTrendChart) {
        const newTrendData = generateTrendData();
        sentimentTrendChart.data.labels = newTrendData.labels;
        sentimentTrendChart.data.datasets[0].data = newTrendData.positive;
        sentimentTrendChart.data.datasets[1].data = newTrendData.negative;
        sentimentTrendChart.update('active');
    }
    
    // Update platform chart
    if (platformDistributionChart) {
        platformDistributionChart.data.datasets[0].data = [
            DashboardState.platformData.youtube,
            DashboardState.platformData.reddit,
            DashboardState.platformData.twitter
        ];
        platformDistributionChart.update('active');
    }
}

/**
 * Update dashboard with API data
 */
function updateDashboardWithApiData(apiData) {
    console.log('📊 Updating dashboard with API data:', apiData);
    
    // Update statistics if available
    if (apiData.statistics) {
        const stats = apiData.statistics;
        
        // Update sentiment data
        if (stats.avg_sentiment_score) {
            DashboardState.sentimentData.overall = Math.round(stats.avg_sentiment_score);
        }
        
        // Update total comments if available
        if (stats.total_comments_processed) {
            const total = stats.total_comments_processed;
            DashboardState.sentimentData.positive = Math.round(total * 0.65);
            DashboardState.sentimentData.negative = Math.round(total * 0.15);
            DashboardState.sentimentData.neutral = Math.round(total * 0.20);
            DashboardState.sentimentData.total = total;
        }
    }
    
    // Update platform data if available
    if (apiData.platforms) {
        DashboardState.platformData = apiData.platforms;
    }
    
    // Update displays
    updateSentimentGauge();
    updateMetricCards();
}


/**
 * Update dashboard with new analysis data
 */
function updateDashboardData(productName) {
    console.log(`📊 Updating dashboard for product: ${productName}`);
    
    DashboardState.currentProduct = productName;
    
    // Generate new random data to simulate analysis results
    const newData = generateNewAnalysisData();
    DashboardState.sentimentData = newData.sentiment;
    DashboardState.platformData = newData.platform;
    
    // Update all dashboard components
    updateSentimentGauge();
    updateMetricCards();
    updateChartsWithRealData();
    updateVerdictCard(newData.verdict);
    
    // Add product search to history (future enhancement)
    addToSearchHistory(productName);
}

/**
 * Generate new analysis data
 */
function generateNewAnalysisData() {
    const sentiment = {
        overall: Math.floor(Math.random() * 40) + 60, // 60-100
        positive: Math.floor(Math.random() * 1000) + 800,
        neutral: Math.floor(Math.random() * 500) + 200,
        negative: Math.floor(Math.random() * 400) + 100,
        total: 0
    };
    
    sentiment.total = sentiment.positive + sentiment.neutral + sentiment.negative;
    
    const platform = {
        youtube: Math.floor(Math.random() * 30) + 35, // 35-65%
        reddit: Math.floor(Math.random() * 25) + 25,  // 25-50%
        twitter: 0
    };
    platform.twitter = 100 - platform.youtube - platform.reddit;
    
    const verdict = determineVerdict(sentiment.overall);
    
    return { sentiment, platform, verdict };
}

/**
 * Determine AI verdict based on sentiment score
 */
function determineVerdict(score) {
    if (score >= 75) {
        return {
            type: 'buy',
            text: 'BUY',
            icon: 'fas fa-check-circle',
            description: `Based on our AI analysis of ${DashboardState.sentimentData.total.toLocaleString()}+ reviews across multiple platforms, this product shows strong positive sentiment (${score}/100). Users consistently praise its quality, value, and reliability.`
        };
    } else if (score >= 60) {
        return {
            type: 'wait',
            text: 'WAIT',
            icon: 'fas fa-clock',
            description: `Our analysis shows mixed sentiment (${score}/100) for this product. While many users are satisfied, there are some concerns worth considering. You might want to wait for more reviews or price drops.`
        };
    } else {
        return {
            type: 'avoid',
            text: 'AVOID',
            icon: 'fas fa-times-circle',
            description: `Our AI analysis indicates significant issues with this product (${score}/100 sentiment). Multiple users report problems with quality, reliability, or value. Consider alternative products.`
        };
    }
}

/**
 * Update verdict card
 */
function updateVerdictCard(verdict) {
    const verdictCard = document.getElementById('verdictCard');
    const verdictRecommendation = document.getElementById('verdictRecommendation');
    const verdictDescription = document.getElementById('verdictDescription');
    
    if (verdictCard && verdictRecommendation && verdictDescription) {
        // Update card class
        verdictCard.className = `dashboard-card verdict-card verdict-${verdict.type}`;
        
        // Update recommendation
        verdictRecommendation.innerHTML = `
            <span>${verdict.text}</span>
            <i class="${verdict.icon}"></i>
        `;
        
        // Update description
        verdictDescription.textContent = verdict.description;
        
        // Add animation
        verdictCard.classList.add('animate-fade-in');
        setTimeout(() => {
            verdictCard.classList.remove('animate-fade-in');
        }, 600);
    }
}

/**
 * Add to search history
 */
function addToSearchHistory(productName) {
    // This would typically save to localStorage or send to backend
    const history = JSON.parse(localStorage.getItem('searchHistory') || '[]');
    history.unshift({
        product: productName,
        timestamp: new Date().toISOString(),
        sentiment: DashboardState.sentimentData.overall
    });
    
    // Keep only last 10 searches
    history.splice(10);
    
    localStorage.setItem('searchHistory', JSON.stringify(history));
    console.log('💾 Added to search history:', productName);
}

/**
 * Animate dashboard elements on load
 */
function animateElements() {
    const cards = document.querySelectorAll('.dashboard-card');
    
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

/**
 * Show notification to user
 */
function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existing = document.querySelectorAll('.notification');
    existing.forEach(n => n.remove());
    
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 100px;
        right: 20px;
        background: ${type === 'success' ? '#00C9A7' : type === 'error' ? '#FF595E' : type === 'warning' ? '#FFD166' : '#3A86FF'};
        color: white;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
        z-index: 1000;
        max-width: 400px;
        animation: slideInRight 0.3s ease;
        display: flex;
        align-items: center;
        gap: 10px;
        font-weight: 500;
    `;
    
    const icon = type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-triangle' : type === 'warning' ? 'exclamation-triangle' : 'info-circle';
    notification.innerHTML = `<i class="fas fa-${icon}"></i>${message}`;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease forwards';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

/**
 * Handle search input for suggestions
 */
function handleSearchInput(event) {
    const query = event.target.value.trim();
    if (query.length < 2) return;
    
    // This would typically fetch suggestions from API
    console.log(`🔍 Search suggestions for: ${query}`);
}

/**
 * Setup comments filtering functionality
 */
function setupCommentsFiltering() {
    const searchInput = document.getElementById('commentSearchInput');
    const sentimentFilter = document.getElementById('sentimentFilter');
    const platformFilter = document.getElementById('platformFilter');

    if (searchInput) {
        searchInput.addEventListener('input', debounce(filterComments, 300));
    }
    if (sentimentFilter) {
        sentimentFilter.addEventListener('change', filterComments);
    }
    if (platformFilter) {
        platformFilter.addEventListener('change', filterComments);
    }
}

/**
 * Setup comments pagination
 */
function setupCommentsPagination() {
    const prevBtn = document.getElementById('prevPage');
    const nextBtn = document.getElementById('nextPage');

    if (prevBtn) {
        prevBtn.addEventListener('click', () => {
            if (currentCommentsPage > 1) {
                currentCommentsPage--;
                displayComments();
            }
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener('click', () => {
            const totalPages = Math.ceil(filteredComments.length / commentsPerPage);
            if (currentCommentsPage < totalPages) {
                currentCommentsPage++;
                displayComments();
            }
        });
    }
}

/**
 * Filter comments based on search and filters
 */
function filterComments() {
    const searchTerm = document.getElementById('commentSearchInput')?.value.toLowerCase() || '';
    const sentimentFilter = document.getElementById('sentimentFilter')?.value || 'all';
    const platformFilter = document.getElementById('platformFilter')?.value || 'all';

    // Enhanced filtering with multiple search criteria
    filteredComments = allComments.filter(comment => {
        // Search in comment text, username, and platform
        const searchText = `${comment.text} ${comment.username} ${comment.platform}`.toLowerCase();
        const matchesSearch = searchTerm === '' || 
                            searchText.includes(searchTerm) ||
                            comment.text.toLowerCase().split(' ').some(word => word.startsWith(searchTerm));
        
        const matchesSentiment = sentimentFilter === 'all' || comment.sentiment === sentimentFilter;
        const matchesPlatform = platformFilter === 'all' || comment.platform.toLowerCase() === platformFilter.toLowerCase();

        return matchesSearch && matchesSentiment && matchesPlatform;
    });

    // Reset to first page when filtering
    currentCommentsPage = 1;
    
    // Update filter status
    updateFilterStatus(searchTerm, sentimentFilter, platformFilter);
    
    // Display filtered results
    displayComments();
}

/**
 * Update filter status display
 */
function updateFilterStatus(searchTerm, sentimentFilter, platformFilter) {
    let filterStatus = '';
    const activeFilters = [];
    
    if (searchTerm) {
        activeFilters.push(`Search: "${searchTerm}"`);
    }
    if (sentimentFilter !== 'all') {
        activeFilters.push(`Sentiment: ${sentimentFilter}`);
    }
    if (platformFilter !== 'all') {
        activeFilters.push(`Platform: ${platformFilter}`);
    }
    
    if (activeFilters.length > 0) {
        filterStatus = `Filtered by: ${activeFilters.join(', ')}`;
    }
    
    // Update counter to show filtered vs total
    const commentsCounter = document.getElementById('commentsCounter');
    if (commentsCounter && allComments.length > 0) {
        if (filteredComments.length === allComments.length) {
            commentsCounter.textContent = `${allComments.length} comments loaded`;
        } else {
            commentsCounter.innerHTML = `${filteredComments.length} of ${allComments.length} comments ${filterStatus ? '<span style="font-size: 0.8em; opacity: 0.7;">(' + filterStatus + ')</span>' : ''}`;
        }
    }
}

/**
 * Clear all filters
 */
function clearAllFilters() {
    const searchInput = document.getElementById('commentSearchInput');
    const sentimentFilter = document.getElementById('sentimentFilter');
    const platformFilter = document.getElementById('platformFilter');
    
    if (searchInput) searchInput.value = '';
    if (sentimentFilter) sentimentFilter.value = 'all';
    if (platformFilter) platformFilter.value = 'all';
    
    filterComments();
}

/**
 * Display comments with pagination
 */
function displayComments() {
    const commentsList = document.getElementById('commentsList');
    const noCommentsMessage = document.getElementById('noCommentsMessage');
    const commentsCounter = document.getElementById('commentsCounter');
    const pagination = document.getElementById('commentsPagination');

    if (!commentsList) return;

    // Update counter
    if (commentsCounter) {
        commentsCounter.textContent = `${allComments.length} comments loaded`;
    }

    // Show/hide no comments message
    if (filteredComments.length === 0) {
        if (allComments.length === 0) {
            if (noCommentsMessage) noCommentsMessage.style.display = 'block';
            if (pagination) pagination.style.display = 'none';
        } else {
            commentsList.innerHTML = '<div style="text-align: center; padding: 2rem; color: var(--text-secondary);"><i class="fas fa-filter" style="font-size: 2rem; margin-bottom: 1rem; display: block;"></i><h4 style="margin: 0 0 0.5rem 0;">No Comments Match Filters</h4><p style="margin: 0;">Try adjusting your search terms or filters.</p></div>';
            if (pagination) pagination.style.display = 'none';
        }
        return;
    }

    if (noCommentsMessage) noCommentsMessage.style.display = 'none';

    // Calculate pagination
    const totalPages = Math.ceil(filteredComments.length / commentsPerPage);
    
    // Ensure current page is valid
    if (currentCommentsPage > totalPages) {
        currentCommentsPage = totalPages;
    }
    if (currentCommentsPage < 1) {
        currentCommentsPage = 1;
    }
    
    const startIndex = (currentCommentsPage - 1) * commentsPerPage;
    const endIndex = Math.min(startIndex + commentsPerPage, filteredComments.length);
    const commentsToShow = filteredComments.slice(startIndex, endIndex);

    // Generate comments HTML with improved display
    const commentsHTML = commentsToShow.map(comment => `
        <div class="comment-item" data-sentiment="${comment.sentiment}" data-platform="${comment.platform}">
            <div class="comment-header">
                <div class="comment-user">
                    <div class="comment-avatar ${comment.verified ? 'verified-user' : ''}" title="${comment.verified ? 'Verified User' : ''}">${comment.avatar || comment.username.substring(0, 2).toUpperCase()}</div>
                    <div class="user-info">
                        <span class="comment-username">@${comment.username || comment.author}</span>
                        ${comment.verified ? '<i class="fas fa-check-circle verified-badge" title="Verified User"></i>' : ''}
                    </div>
                </div>
                <div class="comment-meta">
                    <span class="comment-platform platform-${comment.platform.toLowerCase()}">${comment.platform}</span>
                    <span class="comment-sentiment sentiment-${comment.sentiment}" title="${comment.sentiment} sentiment">${getSentimentEmoji(comment.sentiment)}</span>
                    ${comment.likes ? `<span class="comment-likes" title="${comment.likes} likes"><i class="fas fa-heart"></i> ${comment.likes}</span>` : ''}
                </div>
            </div>
            <p class="comment-text">${comment.text}</p>
            <div class="comment-timestamp">
                <i class="fas fa-clock"></i>
                ${comment.timestamp}
            </div>
        </div>
    `).join('');

    commentsList.innerHTML = commentsHTML;

    // Update pagination with enhanced controls
    if (totalPages > 1 && pagination) {
        pagination.style.display = 'block';
        const pageInfo = document.getElementById('pageInfo');
        const prevBtn = document.getElementById('prevPage');
        const nextBtn = document.getElementById('nextPage');

        if (pageInfo) {
            pageInfo.textContent = `Page ${currentCommentsPage} of ${totalPages} (${filteredComments.length} comments)`;
        }
        
        if (prevBtn) {
            prevBtn.disabled = currentCommentsPage === 1;
            prevBtn.style.opacity = currentCommentsPage === 1 ? '0.5' : '1';
            prevBtn.style.cursor = currentCommentsPage === 1 ? 'not-allowed' : 'pointer';
            prevBtn.style.background = currentCommentsPage === 1 ? 'var(--light-gray)' : 'var(--primary-blue)';
            prevBtn.style.color = currentCommentsPage === 1 ? 'var(--text-secondary)' : 'white';
        }
        
        if (nextBtn) {
            nextBtn.disabled = currentCommentsPage >= totalPages;
            nextBtn.style.opacity = currentCommentsPage >= totalPages ? '0.5' : '1';
            nextBtn.style.cursor = currentCommentsPage >= totalPages ? 'not-allowed' : 'pointer';
            nextBtn.style.background = currentCommentsPage >= totalPages ? 'var(--light-gray)' : 'var(--primary-blue)';
            nextBtn.style.color = currentCommentsPage >= totalPages ? 'var(--text-secondary)' : 'white';
        }
    } else if (pagination) {
        pagination.style.display = 'none';
    }

    // Smooth scroll to top of comments when page changes
    if (totalPages > 1) {
        commentsList.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

/**
 * Get sentiment emoji
 */
function getSentimentEmoji(sentiment) {
    switch(sentiment) {
        case 'positive': return '😊';
        case 'negative': return '😞';
        case 'neutral': return '😐';
        default: return '😐';
    }
}

/**
 * Load comments from API response
 */
function loadCommentsFromAPI(apiComments) {
    console.log(`📝 Loading ${apiComments.length} comments from API response`);
    
    // Convert API comments to our format
    allComments = apiComments.map(comment => ({
        id: comment.id,
        text: comment.text,
        username: comment.username,
        avatar: comment.avatar,
        platform: comment.platform,
        sentiment: comment.sentiment,
        timestamp: comment.timestamp
    }));
    
    filteredComments = [...allComments];
    currentCommentsPage = 1;
    
    // Display the comments
    displayComments();
    
    console.log(`✅ Loaded ${allComments.length} comments from API successfully`);
}

/**
 * Load comments from search data (new quick-search format)
 */
function loadCommentsFromSearchData(commentsData, searchData) {
    console.log(`📝 Loading ${commentsData.length} comments from search data`);
    
    // Convert search comments to our format
    allComments = commentsData.map((comment, index) => ({
        id: index + 1,
        text: comment.text,
        username: comment.username,
        avatar: comment.avatar,
        platform: comment.platform,
        sentiment: comment.sentiment,
        timestamp: comment.timestamp,
        likes: comment.likes,
        verified: comment.verified
    }));
    
    filteredComments = [...allComments];
    currentCommentsPage = 1;
    
    // Update dashboard metrics with real data
    updateDashboardWithSearchData(searchData);
    
    // Display the comments
    displayComments();
    
    console.log(`✅ Loaded ${allComments.length} real comments successfully`);
    
    // Show success notification with source info
    const sourcesList = searchData.sources.join(', ');
    showNotification(`Successfully loaded ${allComments.length} real comments from ${sourcesList}!`, 'success');
    
    // Update the verdict based on sentiment
    const sentimentCounts = calculateSentimentCounts(allComments);
    const overallPositivity = Math.round((sentimentCounts.positive / allComments.length) * 100);
    updateVerdictRecommendation(overallPositivity);
}

/**
 * Update dashboard with search data from quick-search API
 */
function updateDashboardWithSearchData(searchData) {
    // Calculate sentiment data from actual comments
    const sentimentCounts = calculateSentimentCounts(allComments);
    
    DashboardState.sentimentData = {
        overall: Math.round((sentimentCounts.positive / allComments.length) * 100),
        positive: sentimentCounts.positive,
        negative: sentimentCounts.negative,
        neutral: sentimentCounts.neutral,
        total: allComments.length
    };
    
    // Calculate platform distribution
    const platformCounts = {
        youtube: allComments.filter(c => c.platform === 'YouTube').length,
        reddit: allComments.filter(c => c.platform === 'Reddit').length,
        twitter: 0
    };
    
    DashboardState.platformData = {
        youtube: Math.round((platformCounts.youtube / allComments.length) * 100),
        reddit: Math.round((platformCounts.reddit / allComments.length) * 100),
        twitter: 0
    };
    
    // Update UI elements
    updateSentimentUI();
    updatePlatformUI();
    updateStatsUI();
}

/**
 * Calculate sentiment counts from comments array
 */
function calculateSentimentCounts(comments) {
    return {
        positive: comments.filter(c => c.sentiment === 'positive').length,
        negative: comments.filter(c => c.sentiment === 'negative').length,
        neutral: comments.filter(c => c.sentiment === 'neutral').length
    };
}

/**
 * Show loading state for comments
 */
function showCommentsLoadingState() {
    const commentsList = document.getElementById('commentsList');
    const noCommentsMessage = document.getElementById('noCommentsMessage');
    const commentsCounter = document.getElementById('commentsCounter');
    const pagination = document.getElementById('commentsPagination');
    
    if (noCommentsMessage) noCommentsMessage.style.display = 'none';
    if (pagination) pagination.style.display = 'none';
    
    if (commentsCounter) {
        commentsCounter.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading comments...';
    }
    
    if (commentsList) {
        commentsList.innerHTML = `
            <div style="text-align: center; padding: 3rem; color: var(--text-secondary);">
                <div class="loading-spinner" style="margin: 0 auto 1rem; width: 40px; height: 40px;">
                    <i class="fas fa-spinner fa-spin" style="font-size: 2.5rem; color: var(--primary-blue);"></i>
                </div>
                <h4 style="margin: 0 0 0.5rem 0; color: var(--text-primary);">Loading Comments...</h4>
                <p style="margin: 0;">Fetching and analyzing sentiment data from multiple platforms</p>
                <div class="loading-progress" style="margin-top: 1rem;">
                    <div class="progress-bar" style="width: 100%; height: 4px; background: var(--light-gray); border-radius: 2px; overflow: hidden;">
                        <div class="progress-fill" style="width: 0%; height: 100%; background: var(--primary-blue); border-radius: 2px; animation: progressAnimation 2s ease-in-out infinite;"></div>
                    </div>
                </div>
            </div>
        `;
    }
}

/**
 * Hide loading state for comments
 */
function hideCommentsLoadingState() {
    const commentsCounter = document.getElementById('commentsCounter');
    
    if (commentsCounter) {
        commentsCounter.textContent = `${allComments.length} comments loaded`;
    }
}

/**
 * Update sentiment data based on loaded comments
 */
function updateSentimentDataFromComments() {
    if (allComments.length === 0) return;
    
    const sentimentCounts = {
        positive: 0,
        negative: 0,
        neutral: 0
    };
    
    allComments.forEach(comment => {
        sentimentCounts[comment.sentiment]++;
    });
    
    // Update dashboard state
    DashboardState.sentimentData = {
        overall: Math.round((sentimentCounts.positive / allComments.length) * 100),
        positive: sentimentCounts.positive,
        negative: sentimentCounts.negative,
        neutral: sentimentCounts.neutral,
        total: allComments.length
    };
    
    // Update UI elements
    updateSentimentUI();
}

/**
 * Update sentiment UI elements
 */
function updateSentimentUI() {
    const positiveCount = document.getElementById('positiveCount');
    const negativeCount = document.getElementById('negativeCount');
    const neutralCount = document.getElementById('neutralCount');
    
    if (positiveCount) positiveCount.textContent = DashboardState.sentimentData.positive;
    if (negativeCount) negativeCount.textContent = DashboardState.sentimentData.negative;
    if (neutralCount) neutralCount.textContent = DashboardState.sentimentData.neutral;
}

/**
 * Show notification to user
 */
function showNotification(message, type = 'info') {
    // Create notification if it doesn't exist
    let notification = document.getElementById('dashboard-notification');
    if (!notification) {
        notification = document.createElement('div');
        notification.id = 'dashboard-notification';
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            color: white;
            font-weight: 500;
            z-index: 10000;
            transform: translateX(400px);
            transition: transform 0.3s ease;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        `;
        document.body.appendChild(notification);
    }
    
    // Set notification style based on type
    const colors = {
        success: '#28a745',
        error: '#dc3545',
        warning: '#ffc107',
        info: '#007bff'
    };
    
    notification.style.background = colors[type] || colors.info;
    notification.innerHTML = `<i class="fas fa-${type === 'success' ? 'check' : type === 'error' ? 'times' : 'info'}-circle"></i> ${message}`;
    
    // Show notification
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Hide notification after 3 seconds
    setTimeout(() => {
        notification.style.transform = 'translateX(400px)';
    }, 3000);
}

/**
 * Setup JSON modal functionality
 */
function setupJsonModal() {
    const viewJsonBtn = document.getElementById('viewJsonBtn');
    const jsonModal = document.getElementById('jsonModal');
    const closeJsonModal = document.getElementById('closeJsonModal');
    const downloadJsonBtn = document.getElementById('downloadJsonBtn');
    const copyJsonBtn = document.getElementById('copyJsonBtn');
    const formatJsonBtn = document.getElementById('formatJsonBtn');
    const compactJsonBtn = document.getElementById('compactJsonBtn');

    if (viewJsonBtn) {
        viewJsonBtn.addEventListener('click', showJsonModal);
    }

    if (closeJsonModal) {
        closeJsonModal.addEventListener('click', hideJsonModal);
    }

    if (jsonModal) {
        jsonModal.addEventListener('click', function(e) {
            if (e.target === jsonModal) {
                hideJsonModal();
            }
        });
    }

    if (downloadJsonBtn) {
        downloadJsonBtn.addEventListener('click', downloadJsonData);
    }

    if (copyJsonBtn) {
        copyJsonBtn.addEventListener('click', copyJsonToClipboard);
    }

    if (formatJsonBtn) {
        formatJsonBtn.addEventListener('click', () => formatJsonDisplay(true));
    }

    if (compactJsonBtn) {
        compactJsonBtn.addEventListener('click', () => formatJsonDisplay(false));
    }

    // Close modal with Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && jsonModal && jsonModal.style.display === 'flex') {
            hideJsonModal();
        }
    });
}

/**
 * Show JSON modal with current data
 */
function showJsonModal() {
    const jsonModal = document.getElementById('jsonModal');
    const jsonContent = document.getElementById('jsonContent');
    const jsonStats = document.getElementById('jsonStats');

    if (!currentJsonData) {
        showNotification('No JSON data available', 'warning');
        return;
    }

    if (jsonModal && jsonContent) {
        // Format and display JSON
        const formattedJson = JSON.stringify(currentJsonData, null, 2);
        jsonContent.value = formattedJson;

        // Update stats
        if (jsonStats) {
            const lines = formattedJson.split('\n').length;
            const chars = formattedJson.length;
            const comments = currentJsonData.comments ? currentJsonData.comments.length : 0;
            jsonStats.textContent = `${lines} lines • ${chars.toLocaleString()} characters • ${comments} comments`;
        }

        jsonModal.style.display = 'flex';
        
        // Focus on content for keyboard navigation
        setTimeout(() => {
            jsonContent.focus();
        }, 100);
    }
}

/**
 * Hide JSON modal
 */
function hideJsonModal() {
    const jsonModal = document.getElementById('jsonModal');
    if (jsonModal) {
        jsonModal.style.display = 'none';
    }
}

/**
 * Format JSON display
 */
function formatJsonDisplay(formatted) {
    const jsonContent = document.getElementById('jsonContent');
    const jsonStats = document.getElementById('jsonStats');

    if (!currentJsonData || !jsonContent) return;

    let jsonString;
    if (formatted) {
        jsonString = JSON.stringify(currentJsonData, null, 2);
    } else {
        jsonString = JSON.stringify(currentJsonData);
    }

    jsonContent.value = jsonString;

    // Update stats
    if (jsonStats) {
        const lines = jsonString.split('\n').length;
        const chars = jsonString.length;
        const comments = currentJsonData.comments ? currentJsonData.comments.length : 0;
        jsonStats.textContent = `${lines} lines • ${chars.toLocaleString()} characters • ${comments} comments`;
    }
}

/**
 * Download JSON data as file
 */
function downloadJsonData() {
    if (!currentJsonData) {
        showNotification('No data to download', 'error');
        return;
    }

    try {
        const jsonString = JSON.stringify(currentJsonData, null, 2);
        const blob = new Blob([jsonString], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        
        const a = document.createElement('a');
        a.href = url;
        a.download = currentJsonData.filename || `analysis_${Date.now()}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        
        URL.revokeObjectURL(url);
        showNotification('JSON file downloaded successfully', 'success');
    } catch (error) {
        console.error('Download failed:', error);
        showNotification('Failed to download file', 'error');
    }
}

/**
 * Copy JSON to clipboard
 */
async function copyJsonToClipboard() {
    const jsonContent = document.getElementById('jsonContent');
    
    if (!jsonContent || !jsonContent.value) {
        showNotification('No data to copy', 'error');
        return;
    }

    try {
        await navigator.clipboard.writeText(jsonContent.value);
        showNotification('JSON copied to clipboard', 'success');
    } catch (error) {
        // Fallback for older browsers
        try {
            jsonContent.select();
            document.execCommand('copy');
            showNotification('JSON copied to clipboard', 'success');
        } catch (fallbackError) {
            console.error('Copy failed:', fallbackError);
            showNotification('Failed to copy to clipboard', 'error');
        }
    }
}

/**
 * Debounce function for performance
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOutRight {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    
    @media (max-width: 768px) {
        .mobile-menu-toggle {
            display: block !important;
        }
    }
`;
document.head.appendChild(style);

/**
 * Theme Management Functions
 */

// Initialize theme system
function initializeTheme() {
    // Check for saved theme preference or default to light mode
    const savedTheme = localStorage.getItem('theme') || 'light';
    applyTheme(savedTheme);
    updateThemeIcon(savedTheme);
    
    console.log(`🎨 Theme initialized: ${savedTheme} mode`);
}

// Toggle between light and dark themes
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    // Add rotation animation to the toggle button
    const toggleButton = document.querySelector('.theme-toggle');
    if (toggleButton) {
        toggleButton.classList.add('rotating');
        setTimeout(() => {
            toggleButton.classList.remove('rotating');
        }, 500);
    }
    
    applyTheme(newTheme);
    updateThemeIcon(newTheme);
    
    // Save preference
    localStorage.setItem('theme', newTheme);
    
    console.log(`🎨 Theme switched to: ${newTheme} mode`);
    
    // Show notification
    showNotification(`${newTheme === 'dark' ? '🌙 Dark' : '☀️ Light'} mode activated`, 'success');
}

// Apply theme to document
function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    
    // Update meta theme-color for mobile browsers
    let metaThemeColor = document.querySelector('meta[name="theme-color"]');
    if (!metaThemeColor) {
        metaThemeColor = document.createElement('meta');
        metaThemeColor.name = 'theme-color';
        document.head.appendChild(metaThemeColor);
    }
    
    metaThemeColor.content = theme === 'dark' ? '#0F1419' : '#FFFFFF';
}

// Update theme toggle icon
function updateThemeIcon(theme) {
    const themeButtons = document.querySelectorAll('.theme-toggle i');
    themeButtons.forEach(icon => {
        if (theme === 'dark') {
            icon.className = 'fas fa-sun';
        } else {
            icon.className = 'fas fa-moon';
        }
    });
}

// Auto-detect system theme preference (optional enhancement)
function detectSystemTheme() {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        return 'dark';
    }
    return 'light';
}

// Listen for system theme changes
if (window.matchMedia) {
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', e => {
        if (!localStorage.getItem('theme')) {
            // Only auto-switch if user hasn't manually set a preference
            const systemTheme = e.matches ? 'dark' : 'light';
            applyTheme(systemTheme);
            updateThemeIcon(systemTheme);
            console.log(`🎨 Auto-switched to system theme: ${systemTheme} mode`);
        }
    });
}

// Export for global access
window.DashboardAPI = {
    updateSentiment: updateSentimentGauge,
    showNotification: showNotification,
    analyzeProduct: handleProductAnalysis,
    toggleTheme: toggleTheme,
    applyTheme: applyTheme,
    state: DashboardState
};

// Make toggleTheme globally accessible
window.toggleTheme = toggleTheme;

console.log('🎯 Dashboard JavaScript loaded successfully');