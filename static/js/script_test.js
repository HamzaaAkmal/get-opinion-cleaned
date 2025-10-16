// Fixed YouTube scraper JavaScript
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded - initializing YouTube scraper');

    const searchBtn = document.getElementById('searchBtn');
    const quickSearchBtn = document.getElementById('quickSearchBtn');
    const searchInput = document.getElementById('searchInput');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    const errorDiv = document.getElementById('error');
    const errorText = document.getElementById('errorText');

    console.log('Elements found:', {
        searchBtn: !!searchBtn,
        quickSearchBtn: !!quickSearchBtn,
        searchInput: !!searchInput,
        loading: !!loading,
        results: !!results,
        errorDiv: !!errorDiv,
        errorText: !!errorText
    });

    // Event listeners
    if (searchBtn) {
        searchBtn.addEventListener('click', function() {
            console.log('Advanced search button clicked');
            performAdvancedSearch();
        });
    }

    if (quickSearchBtn) {
        quickSearchBtn.addEventListener('click', function() {
            console.log('Quick search button clicked');
            performQuickSearch();
        });
    }

    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                console.log('Enter pressed - performing quick search');
                performQuickSearch();
            }
        });
    }

    // Quick Search Function
    async function performQuickSearch() {
        console.log('performQuickSearch called');

        const query = searchInput ? searchInput.value.trim() : '';

        if (!query) {
            showError('Please enter a search query!');
            return;
        }

        showLoading('⚡ Quick search in progress...');
        hideResults();
        hideError();

        // Disable buttons
        if (quickSearchBtn) {
            quickSearchBtn.disabled = true;
            quickSearchBtn.innerHTML = '<i class="fas fa-bolt"></i> Searching...';
        }
        if (searchBtn) {
            searchBtn.disabled = true;
        }

        try {
            console.log('Sending request to /api/quick-search');

            const response = await fetch('/api/quick-search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: query
                })
            });

            console.log('Quick search response status:', response.status);

            const data = await response.json();
            console.log('Quick search response data received:', data);

            if (!response.ok) {
                throw new Error(data.error || `HTTP ${response.status}: ${response.statusText}`);
            }

            // Display quick search results
            displayQuickSearchResults(data);

        } catch (error) {
            console.error('Quick search error:', error);
            showError(`Quick search failed: ${error.message}`);
        } finally {
            // Re-enable buttons
            if (quickSearchBtn) {
                quickSearchBtn.disabled = false;
                quickSearchBtn.innerHTML = '<i class="fas fa-bolt"></i> Quick Search';
            }
            if (searchBtn) {
                searchBtn.disabled = false;
            }
        }
    }

    // Advanced Search Function
    async function performAdvancedSearch() {
        console.log('performAdvancedSearch called');

        const query = searchInput ? searchInput.value.trim() : '';

        if (!query) {
            showError('Please enter a search query!');
            return;
        }

        showLoading('🤖 AI is generating query variations...');
        hideResults();
        hideError();

        // Disable buttons
        if (searchBtn) {
            searchBtn.disabled = true;
            searchBtn.innerHTML = '<i class="fas fa-robot"></i> AI Processing...';
        }
        if (quickSearchBtn) {
            quickSearchBtn.disabled = true;
        }

        try {
            const response = await fetch('/api/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: query
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP ${response.status}: ${response.statusText}`);
            }

            displayResults(data);

        } catch (error) {
            console.error('Advanced search error:', error);
            showError(`Advanced search failed: ${error.message}`);
        } finally {
            // Re-enable buttons
            if (searchBtn) {
                searchBtn.disabled = false;
                searchBtn.innerHTML = '<i class="fas fa-robot"></i> Advanced AI Search';
            }
            if (quickSearchBtn) {
                quickSearchBtn.disabled = false;
            }
        }
    }

    // Display Quick Search Results
    function displayQuickSearchResults(data) {
        console.log('🔥 DISPLAY FUNCTION CALLED! Data received:', data);
        console.log('🔥 Comments array:', data.comments);
        console.log('🔥 Comments length:', data.comments ? data.comments.length : 'NO COMMENTS');

        // Update summary stats
        updateSummaryStats(data.summary);

        // Display all comments in enhanced format
        const videosContainer = document.getElementById('videosContainer');
        console.log('🔥 videosContainer found:', !!videosContainer);
        console.log('🔥 data.comments exists:', !!data.comments);
        
        if (videosContainer && data.comments) {
            console.log('🔥 ENTERING DISPLAY LOGIC - About to show', data.comments.length, 'comments');
            videosContainer.innerHTML = '';

            // Create main results container
            const resultsContainer = document.createElement('div');
            resultsContainer.className = 'quick-search-results';
            
            // Header section
            const headerHTML = `
                <div class="results-header">
                    <div class="results-title">
                        <h3><i class="fas fa-bolt"></i> Quick Search Results</h3>
                        <div class="search-type-badge quick-badge">⚡ Quick Search - All Processed Comments</div>
                    </div>
                    <div class="results-summary">
                        <div class="summary-item youtube">
                            <span class="summary-count">${data.summary.total_youtube_comments}</span>
                            <span class="summary-label">YouTube Comments</span>
                        </div>
                        <div class="summary-item reddit">
                            <span class="summary-count">${data.summary.total_reddit_comments}</span>
                            <span class="summary-label">Reddit Comments</span>
                        </div>
                        <div class="summary-item total">
                            <span class="summary-count">${data.summary.total_comments}</span>
                            <span class="summary-label">Total Comments</span>
                        </div>
                        <div class="summary-item grand">
                            <span class="summary-count">${data.summary.grand_total}</span>
                            <span class="summary-label">Grand Total</span>
                        </div>
                    </div>
                </div>
            `;

            // Controls section
            const controlsHTML = `
                <div class="results-controls">
                    <div class="view-options">
                        <button onclick="toggleDataStructure()" class="control-btn">
                            <i class="fas fa-code"></i> Show Data Structure
                        </button>
                        <button onclick="filterBySource('all')" class="control-btn active" data-filter="all">
                            <i class="fas fa-filter"></i> All Sources
                        </button>
                        <button onclick="filterBySource('youtube')" class="control-btn" data-filter="youtube">
                            <i class="fab fa-youtube"></i> YouTube Only
                        </button>
                        <button onclick="filterBySource('reddit')" class="control-btn" data-filter="reddit">
                            <i class="fab fa-reddit"></i> Reddit Only
                        </button>
                    </div>
                    <div class="search-info">
                        <span>Search completed in ${data.summary.search_duration}s</span>
                        <span>•</span>
                        <span>Query: "${data.query}"</span>
                    </div>
                </div>
            `;

            // Data structure preview
            const dataStructureHTML = `
                <div class="data-structure-preview" id="dataStructurePreview" style="display: none;">
                    <h4><i class="fas fa-code"></i> Comment Data Structure Preview</h4>
                    <div class="structure-sample">
                        <pre><code>${JSON.stringify({
                            source: 'youtube/reddit',
                            video_title: 'Video Title / Post Title',
                            author: 'Comment Author',
                            text: 'Comment Text Content',
                            likes: 'Number of likes/upvotes',
                            published_at: 'ISO timestamp',
                            replies_count: 'Number of replies',
                            replies: ['Array of reply objects']
                        }, null, 2)}</code></pre>
                    </div>
                </div>
            `;

            // Comments container
            const commentsContainer = document.createElement('div');
            commentsContainer.className = 'all-comments-container';
            commentsContainer.id = 'allCommentsContainer';

            // Generate all comment cards
            data.comments.forEach((comment, index) => {
                const commentCard = createDetailedCommentCard(comment, index);
                commentsContainer.appendChild(commentCard);
            });

            // Assemble everything
            resultsContainer.innerHTML = headerHTML + controlsHTML + dataStructureHTML;
            resultsContainer.appendChild(commentsContainer);
            videosContainer.appendChild(resultsContainer);
            console.log('🔥 RESULTS ADDED TO DOM! Container has', videosContainer.children.length, 'children');
        } else {
            console.log('🔥 FAILED TO DISPLAY - videosContainer:', !!videosContainer, 'data.comments:', !!data.comments);
        }

        hideLoading();
        showResults();
        console.log('🔥 ABOUT TO SHOW SUCCESS MESSAGE');
        showSuccessMessage(`✅ Quick search completed! All ${data.comments?.length || 0} comments are displayed on screen.`);
    }

    // Create detailed comment card
    function createDetailedCommentCard(comment, index) {
        const card = document.createElement('div');
        card.className = `detailed-comment-card ${comment.source}-comment`;
        card.setAttribute('data-source', comment.source);
        
        const sourceIcon = comment.source === 'youtube' ? 'fab fa-youtube' : 'fab fa-reddit';
        const sourceColor = comment.source === 'youtube' ? '#ff0000' : '#ff4500';
        
        card.innerHTML = `
            <div class="comment-card-header">
                <div class="source-badge ${comment.source}">
                    <i class="${sourceIcon}" style="color: ${sourceColor}"></i>
                    <span>${comment.source.toUpperCase()}</span>
                </div>
                <div class="comment-index">#${index + 1}</div>
            </div>
            
            <div class="comment-metadata">
                <div class="metadata-item">
                    <strong>Title:</strong> ${comment.video_title || comment.post_title || 'N/A'}
                </div>
                ${comment.source === 'youtube' ? `
                    <div class="metadata-item">
                        <strong>Channel:</strong> ${comment.channel || 'N/A'}
                    </div>
                ` : `
                    <div class="metadata-item">
                        <strong>Subreddit:</strong> r/${comment.subreddit || 'N/A'}
                    </div>
                `}
            </div>
            
            <div class="comment-content">
                <div class="comment-author-info">
                    <span class="author-name">${comment.author}</span>
                    <span class="comment-stats">
                        <i class="fas fa-thumbs-up"></i> ${comment.likes}
                        <i class="fas fa-clock"></i> ${new Date(comment.published_at).toLocaleDateString()}
                        ${comment.replies_count > 0 ? `<i class="fas fa-reply"></i> ${comment.replies_count}` : ''}
                    </span>
                </div>
                
                <div class="comment-text-content">
                    <div class="comment-text-preview" id="textPreview_${index}">
                        ${comment.text.length > 300 ? comment.text.substring(0, 300) + '...' : comment.text}
                    </div>
                    ${comment.text.length > 300 ? `
                        <div class="comment-text-full" id="textFull_${index}" style="display: none;">
                            ${comment.text}
                        </div>
                        <button onclick="toggleCommentText(${index})" class="toggle-text-btn">
                            Show Full Text
                        </button>
                    ` : ''}
                </div>
            </div>
            
            ${comment.replies && comment.replies.length > 0 ? `
                <div class="replies-section">
                    <button onclick="toggleRepliesSection(${index})" class="replies-toggle-btn">
                        <i class="fas fa-reply"></i> Show ${comment.replies.length} Replies
                    </button>
                    <div class="replies-container" id="repliesContainer_${index}" style="display: none;">
                        ${comment.replies.map(reply => `
                            <div class="reply-item">
                                <div class="reply-author">${reply.author}</div>
                                <div class="reply-text">${reply.text}</div>
                                <div class="reply-stats">
                                    <span><i class="fas fa-thumbs-up"></i> ${reply.likes}</span>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            ` : ''}
            
            <div class="comment-actions">
                <button onclick="showDataStructure(${index})" class="action-btn">
                    <i class="fas fa-code"></i> View Raw Data
                </button>
            </div>
            
            <div class="data-structure-view" id="dataStructure_${index}" style="display: none;">
                <h5><i class="fas fa-code"></i> Raw Data Structure</h5>
                <pre><code>${JSON.stringify(comment, null, 2)}</code></pre>
            </div>
        `;
        
        return card;
    }

    // Display Advanced Search Results
    function displayResults(data) {
        console.log('Displaying advanced search results:', data);
        updateSummaryStats(data);
        hideLoading();
        showResults();
        showSuccessMessage('✅ Advanced search completed!');
    }

    // Update summary statistics
    function updateSummaryStats(summary) {
        const elements = {
            totalVideos: document.getElementById('totalVideos'),
            totalComments: document.getElementById('totalComments'),
            totalReplies: document.getElementById('totalReplies'),
            grandTotal: document.getElementById('grandTotal'),
            latencyTime: document.getElementById('latencyTime')
        };

        if (summary) {
            if (elements.totalVideos) elements.totalVideos.textContent = '5 (quick)';
            if (elements.totalComments) elements.totalComments.textContent = summary.total_comments || 0;
            if (elements.totalReplies) elements.totalReplies.textContent = summary.total_replies || 0;
            if (elements.grandTotal) elements.grandTotal.textContent = summary.grand_total || 0;
            if (elements.latencyTime) elements.latencyTime.textContent = summary.search_duration ? `${summary.search_duration}s` : 'N/A';
        }
    }

    // Utility functions
    function showLoading(message = 'Searching...') {
        if (loading) {
            loading.style.display = 'block';
            const loadingText = loading.querySelector('p');
            if (loadingText) {
                loadingText.textContent = message;
            }
        }
    }

    function hideLoading() {
        if (loading) loading.style.display = 'none';
    }

    function showResults() {
        if (results) results.style.display = 'block';
    }

    function hideResults() {
        if (results) results.style.display = 'none';
    }

    function showError(message) {
        if (errorDiv && errorText) {
            errorText.innerHTML = message;
            errorDiv.style.display = 'block';
        } else {
            console.error('Error:', message);
            alert('Error: ' + message);
        }
    }

    function hideError() {
        if (errorDiv) errorDiv.style.display = 'none';
    }

    function showSuccessMessage(message) {
        console.log('Success:', message);
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #4caf50;
            color: white;
            padding: 15px 20px;
            border-radius: 10px;
            z-index: 10000;
            max-width: 400px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            font-weight: 600;
        `;
        notification.innerHTML = message;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
    }

    // Global functions for interactions
    window.toggleDataStructure = function() {
        const preview = document.getElementById('dataStructurePreview');
        const btn = document.querySelector('[onclick="toggleDataStructure()"]');
        
        if (preview && btn) {
            if (preview.style.display === 'none') {
                preview.style.display = 'block';
                btn.innerHTML = '<i class="fas fa-code"></i> Hide Data Structure';
            } else {
                preview.style.display = 'none';
                btn.innerHTML = '<i class="fas fa-code"></i> Show Data Structure';
            }
        }
    };

    window.filterBySource = function(source) {
        const cards = document.querySelectorAll('.detailed-comment-card');
        const buttons = document.querySelectorAll('[data-filter]');
        
        buttons.forEach(btn => {
            btn.classList.remove('active');
            if (btn.dataset.filter === source) {
                btn.classList.add('active');
            }
        });
        
        cards.forEach(card => {
            if (source === 'all' || card.dataset.source === source) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });
    };

    window.toggleCommentText = function(index) {
        const preview = document.getElementById(`textPreview_${index}`);
        const full = document.getElementById(`textFull_${index}`);
        const btn = document.querySelector(`[onclick="toggleCommentText(${index})"]`);
        
        if (preview && full && btn) {
            if (full.style.display === 'none') {
                preview.style.display = 'none';
                full.style.display = 'block';
                btn.textContent = 'Show Less';
            } else {
                preview.style.display = 'block';
                full.style.display = 'none';
                btn.textContent = 'Show Full Text';
            }
        }
    };

    window.toggleRepliesSection = function(index) {
        const container = document.getElementById(`repliesContainer_${index}`);
        const btn = document.querySelector(`[onclick="toggleRepliesSection(${index})"]`);
        
        if (container && btn) {
            if (container.style.display === 'none') {
                container.style.display = 'block';
                btn.innerHTML = '<i class="fas fa-reply"></i> Hide Replies';
            } else {
                container.style.display = 'none';
                const replyCount = container.querySelectorAll('.reply-item').length;
                btn.innerHTML = `<i class="fas fa-reply"></i> Show ${replyCount} Replies`;
            }
        }
    };

    window.showDataStructure = function(index) {
        const structureDiv = document.getElementById(`dataStructure_${index}`);
        if (structureDiv) {
            if (structureDiv.style.display === 'none') {
                structureDiv.style.display = 'block';
            } else {
                structureDiv.style.display = 'none';
            }
        }
    };
});