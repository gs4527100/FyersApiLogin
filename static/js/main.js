/**
 * Main JavaScript file for Fyers Trading Dashboard
 * Contains common utility functions and event handlers
 */

// Global variables
let notifications = [];
let reconnectAttempts = 0;
const maxReconnectAttempts = 5;

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * Initialize the application
 */
function initializeApp() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize notification system
    initializeNotifications();
    
    // Initialize real-time updates
    initializeRealTimeUpdates();
    
    // Initialize keyboard shortcuts
    initializeKeyboardShortcuts();
    
    // Initialize auto-save functionality
    initializeAutoSave();
    
    console.log('Fyers Trading Dashboard initialized successfully');
}

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Initialize notification system
 */
function initializeNotifications() {
    // Check if browser supports notifications
    if ('Notification' in window) {
        if (Notification.permission === 'default') {
            Notification.requestPermission();
        }
    }
}

/**
 * Initialize real-time updates
 */
function initializeRealTimeUpdates() {
    // Update time displays
    updateTimeDisplays();
    setInterval(updateTimeDisplays, 1000);
    
    // Update market status
    updateMarketStatus();
    setInterval(updateMarketStatus, 30000); // Every 30 seconds
}

/**
 * Initialize keyboard shortcuts
 */
function initializeKeyboardShortcuts() {
    document.addEventListener('keydown', function(event) {
        // Ctrl/Cmd + D: Go to Dashboard
        if ((event.ctrlKey || event.metaKey) && event.key === 'd') {
            event.preventDefault();
            window.location.href = '/dashboard';
        }
        
        // Ctrl/Cmd + T: Go to Trading
        if ((event.ctrlKey || event.metaKey) && event.key === 't') {
            event.preventDefault();
            window.location.href = '/trading';
        }
        
        // Ctrl/Cmd + O: Go to Orders
        if ((event.ctrlKey || event.metaKey) && event.key === 'o') {
            event.preventDefault();
            window.location.href = '/orders';
        }
        
        // Ctrl/Cmd + M: Go to Market Data
        if ((event.ctrlKey || event.metaKey) && event.key === 'm') {
            event.preventDefault();
            window.location.href = '/market-data';
        }
        
        // Ctrl/Cmd + V: Go to Volume Screener
        if ((event.ctrlKey || event.metaKey) && event.key === 'v') {
            event.preventDefault();
            window.location.href = '/volume-screener';
        }
        
        // Ctrl/Cmd + L: Go to Stock List
        if ((event.ctrlKey || event.metaKey) && event.key === 'l') {
            event.preventDefault();
            window.location.href = '/stock-list';
        }
        
        // Escape: Close modals
        if (event.key === 'Escape') {
            const modals = document.querySelectorAll('.modal.show');
            modals.forEach(modal => {
                const modalInstance = bootstrap.Modal.getInstance(modal);
                if (modalInstance) modalInstance.hide();
            });
        }
    });
}

/**
 * Initialize auto-save functionality
 */
function initializeAutoSave() {
    // Auto-save form data to localStorage
    const forms = document.querySelectorAll('form[data-autosave]');
    forms.forEach(form => {
        const formId = form.id || 'anonymous-form';
        
        // Load saved data
        loadFormData(form, formId);
        
        // Save on input changes
        form.addEventListener('input', function() {
            saveFormData(form, formId);
        });
    });
}

/**
 * Save form data to localStorage
 */
function saveFormData(form, formId) {
    const formData = new FormData(form);
    const data = {};
    
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    localStorage.setItem(`form-${formId}`, JSON.stringify(data));
}

/**
 * Load form data from localStorage
 */
function loadFormData(form, formId) {
    const savedData = localStorage.getItem(`form-${formId}`);
    
    if (savedData) {
        try {
            const data = JSON.parse(savedData);
            
            for (let [key, value] of Object.entries(data)) {
                const input = form.querySelector(`[name="${key}"]`);
                if (input && input.type !== 'password') {
                    input.value = value;
                }
            }
        } catch (error) {
            console.error('Error loading saved form data:', error);
        }
    }
}

/**
 * Clear saved form data
 */
function clearSavedFormData(formId) {
    localStorage.removeItem(`form-${formId}`);
}

/**
 * Update time displays
 */
function updateTimeDisplays() {
    const timeElements = document.querySelectorAll('[data-time="current"]');
    const now = new Date();
    
    timeElements.forEach(element => {
        const format = element.dataset.format || 'datetime';
        
        switch (format) {
            case 'time':
                element.textContent = now.toLocaleTimeString();
                break;
            case 'date':
                element.textContent = now.toLocaleDateString();
                break;
            default:
                element.textContent = now.toLocaleString();
        }
    });
}

/**
 * Update market status
 */
function updateMarketStatus() {
    const now = new Date();
    const currentTime = now.getHours() * 100 + now.getMinutes();
    const day = now.getDay();
    
    // Market hours: 9:15 AM to 3:30 PM on weekdays
    const isWeekday = day >= 1 && day <= 5;
    const isMarketHours = currentTime >= 915 && currentTime <= 1530;
    const isOpen = isWeekday && isMarketHours;
    
    const statusElements = document.querySelectorAll('[data-market-status]');
    statusElements.forEach(element => {
        element.textContent = isOpen ? 'Market Open' : 'Market Closed';
        element.className = isOpen ? 'badge bg-success' : 'badge bg-danger';
    });
}

/**
 * Show notification
 */
function showNotification(message, type = 'info', duration = 5000) {
    const notification = {
        id: Date.now(),
        message: message,
        type: type,
        timestamp: new Date()
    };
    
    notifications.push(notification);
    
    // Create notification element
    const notificationEl = createNotificationElement(notification);
    document.body.appendChild(notificationEl);
    
    // Auto remove after duration
    setTimeout(() => {
        removeNotification(notification.id);
    }, duration);
    
    // Browser notification if supported and permission granted
    if ('Notification' in window && Notification.permission === 'granted') {
        const browserNotification = new Notification('Fyers Trading', {
            body: message,
            icon: '/static/favicon.ico'
        });
        
        setTimeout(() => {
            browserNotification.close();
        }, duration);
    }
}

/**
 * Create notification element
 */
function createNotificationElement(notification) {
    const div = document.createElement('div');
    div.id = `notification-${notification.id}`;
    div.className = `alert alert-${notification.type} alert-dismissible fade show position-fixed`;
    div.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 9999;
        max-width: 350px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    `;
    
    div.innerHTML = `
        <strong>${notification.type.toUpperCase()}</strong> ${notification.message}
        <button type="button" class="btn-close" onclick="removeNotification(${notification.id})"></button>
    `;
    
    return div;
}

/**
 * Remove notification
 */
function removeNotification(notificationId) {
    const element = document.getElementById(`notification-${notificationId}`);
    if (element) {
        element.classList.remove('show');
        setTimeout(() => {
            element.remove();
        }, 150);
    }
    
    notifications = notifications.filter(n => n.id !== notificationId);
}

/**
 * Format currency
 */
function formatCurrency(amount, currency = 'INR') {
    if (typeof amount !== 'number') {
        amount = parseFloat(amount) || 0;
    }
    
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: currency,
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(amount);
}

/**
 * Format number
 */
function formatNumber(number, decimals = 2) {
    if (typeof number !== 'number') {
        number = parseFloat(number) || 0;
    }
    
    return new Intl.NumberFormat('en-IN', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(number);
}

/**
 * Format percentage
 */
function formatPercentage(value, decimals = 2) {
    if (typeof value !== 'number') {
        value = parseFloat(value) || 0;
    }
    
    return `${value >= 0 ? '+' : ''}${formatNumber(value, decimals)}%`;
}

/**
 * Calculate P&L color class
 */
function getPnLColorClass(value) {
    if (value > 0) return 'text-success';
    if (value < 0) return 'text-danger';
    return 'text-muted';
}

/**
 * Debounce function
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

/**
 * Throttle function
 */
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * Copy text to clipboard
 */
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showNotification('Copied to clipboard!', 'success', 2000);
    } catch (error) {
        console.error('Failed to copy to clipboard:', error);
        showNotification('Failed to copy to clipboard', 'error', 3000);
    }
}

/**
 * Download data as CSV
 */
function downloadCSV(data, filename) {
    const csv = convertToCSV(data);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    
    if (link.download !== undefined) {
        const url = URL.createObjectURL(blob);
        link.setAttribute('href', url);
        link.setAttribute('download', filename);
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    }
}

/**
 * Convert array of objects to CSV
 */
function convertToCSV(data) {
    if (!data || data.length === 0) return '';
    
    const headers = Object.keys(data[0]);
    const csvHeaders = headers.join(',');
    
    const csvRows = data.map(row => {
        return headers.map(header => {
            let value = row[header];
            if (typeof value === 'string') {
                value = `"${value.replace(/"/g, '""')}"`;
            }
            return value;
        }).join(',');
    });
    
    return [csvHeaders, ...csvRows].join('\n');
}

/**
 * Validate form
 */
function validateForm(form) {
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    
    return isValid;
}

/**
 * Show loading spinner on element
 */
function showLoading(element, text = 'Loading...') {
    const originalContent = element.innerHTML;
    element.dataset.originalContent = originalContent;
    
    element.innerHTML = `
        <div class="d-flex align-items-center justify-content-center">
            <div class="spinner-border spinner-border-sm me-2" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            ${text}
        </div>
    `;
    element.disabled = true;
}

/**
 * Hide loading spinner on element
 */
function hideLoading(element) {
    if (element.dataset.originalContent) {
        element.innerHTML = element.dataset.originalContent;
        delete element.dataset.originalContent;
    }
    element.disabled = false;
}

/**
 * Handle API errors
 */
function handleApiError(error, context = 'API call') {
    console.error(`${context} failed:`, error);
    
    let message = 'An unexpected error occurred';
    
    if (error.response) {
        // Server responded with error status
        message = error.response.data?.message || `Server error: ${error.response.status}`;
    } else if (error.request) {
        // Request made but no response received
        message = 'No response from server. Please check your connection.';
    } else {
        // Error in request setup
        message = error.message || 'Request setup error';
    }
    
    showNotification(message, 'error');
}

/**
 * Format timestamp
 */
function formatTimestamp(timestamp, format = 'datetime') {
    const date = new Date(timestamp);
    
    switch (format) {
        case 'date':
            return date.toLocaleDateString('en-IN');
        case 'time':
            return date.toLocaleTimeString('en-IN');
        case 'relative':
            return getRelativeTime(date);
        default:
            return date.toLocaleString('en-IN');
    }
}

/**
 * Get relative time (e.g., "2 minutes ago")
 */
function getRelativeTime(date) {
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const seconds = Math.floor(diff / 1000);
    
    if (seconds < 60) return 'Just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)} hours ago`;
    return `${Math.floor(seconds / 86400)} days ago`;
}

/**
 * Check if market is open
 */
function isMarketOpen() {
    const now = new Date();
    const currentTime = now.getHours() * 100 + now.getMinutes();
    const day = now.getDay();
    
    // Market hours: 9:15 AM to 3:30 PM on weekdays
    const isWeekday = day >= 1 && day <= 5;
    const isMarketHours = currentTime >= 915 && currentTime <= 1530;
    
    return isWeekday && isMarketHours;
}

/**
 * Get market status text
 */
function getMarketStatusText() {
    return isMarketOpen() ? 'Market Open' : 'Market Closed';
}

/**
 * Initialize page-specific functionality
 */
function initPageSpecific() {
    const page = document.body.dataset.page;
    
    switch (page) {
        case 'dashboard':
            initDashboard();
            break;
        case 'trading':
            initTrading();
            break;
        case 'orders':
            initOrders();
            break;
        case 'market-data':
            initMarketData();
            break;
    }
}

// Export functions for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        showNotification,
        formatCurrency,
        formatNumber,
        formatPercentage,
        getPnLColorClass,
        debounce,
        throttle,
        copyToClipboard,
        downloadCSV,
        validateForm,
        showLoading,
        hideLoading,
        handleApiError,
        formatTimestamp,
        isMarketOpen,
        getMarketStatusText
    };
}

// Add event listeners for common actions
document.addEventListener('click', function(event) {
    // Handle copy buttons
    if (event.target.matches('[data-copy]')) {
        event.preventDefault();
        const textToCopy = event.target.dataset.copy || event.target.textContent;
        copyToClipboard(textToCopy);
    }
    
    // Handle refresh buttons
    if (event.target.matches('[data-refresh]') || event.target.closest('[data-refresh]')) {
        event.preventDefault();
        const target = event.target.dataset.refresh || event.target.closest('[data-refresh]').dataset.refresh;
        if (target === 'page') {
            location.reload();
        } else if (typeof window[target] === 'function') {
            window[target]();
        }
    }
});

// Initialize page-specific functionality when DOM is ready
document.addEventListener('DOMContentLoaded', initPageSpecific);
