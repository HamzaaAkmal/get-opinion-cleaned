/**
 * Theme Management System
 * Handles light/dark mode switching across all pages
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
    
    // Show notification if showNotification function exists
    if (typeof showNotification === 'function') {
        showNotification(`${newTheme === 'dark' ? '🌙 Dark' : '☀️ Light'} mode activated`, 'success');
    } else {
        // Fallback notification
        const notification = document.createElement('div');
        notification.textContent = `${newTheme === 'dark' ? '🌙 Dark' : '☀️ Light'} mode activated`;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: var(--primary-blue);
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            z-index: 10000;
            font-weight: 500;
            box-shadow: var(--shadow-lg);
            transition: var(--transition-normal);
        `;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.opacity = '0';
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => notification.remove(), 300);
        }, 2000);
    }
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

// Initialize theme when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeTheme();
});

// Make functions globally accessible
window.toggleTheme = toggleTheme;
window.applyTheme = applyTheme;
window.initializeTheme = initializeTheme;

console.log('🎨 Theme system loaded successfully');