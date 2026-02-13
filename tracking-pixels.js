/**
 * Agent 6 Conversion Tracking Pixels for aiflow.to
 * Real-time event tracking and analytics implementation
 */

(function(window) {
    'use strict';
    
    class AIFlowTracker {
        constructor(config = {}) {
            this.config = {
                siteId: config.siteId || 'aiflow_to',
                apiEndpoint: config.apiEndpoint || 'https://aiflow.to/wp-json/agent6/v1/track-conversion',
                autoTrack: config.autoTrack !== false,
                debug: config.debug || false,
                sessionTimeout: 30 * 60 * 1000, // 30 minutes
                ...config
            };
            
            this.sessionId = this.generateSessionId();
            this.userId = this.getUserId();
            this.events = [];
            this.isTracking = false;
            this.queue = [];
            
            if (this.config.autoTrack) {
                this.init();
            }
        }
        
        init() {
            if (this.isTracking) return;
            
            this.isTracking = true;
            this.log('Initializing AIFlow Tracker...');
            
            // Track page view
            this.trackPageView();
            
            // Setup automatic event tracking
            this.setupClickTracking();
            this.setupScrollTracking();
            this.setupFormTracking();
            this.setupAffiliateLinkTracking();
            
            // Send queued events
            this.processQueue();
            
            // Setup periodic sync
            this.setupPeriodicSync();
            
            // Track session end
            this.setupSessionTracking();
        }
        
        generateSessionId() {
            return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        }
        
        getUserId() {
            // Get or generate user ID from localStorage
            let userId = localStorage.getItem('aiflow_user_id');
            if (!userId) {
                userId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
                localStorage.setItem('aiflow_user_id', userId);
            }
            return userId;
        }
        
        trackPageView() {
            this.track({
                type: 'page_view',
                data: {
                    url: window.location.href,
                    title: document.title,
                    referrer: document.referrer,
                    user_agent: navigator.userAgent,
                    timestamp: new Date().toISOString()
                }
            });
        }
        
        trackConversion(conversionData) {
            const event = {
                type: 'conversion',
                data: {
                    conversion_type: conversionData.type || 'unknown',
                    value: conversionData.value || 0,
                    currency: conversionData.currency || 'USD',
                    product_id: conversionData.productId || '',
                    content_id: conversionData.contentId || '',
                    source: conversionData.source || 'website',
                    medium: conversionData.medium || '',
                    campaign: conversionData.campaign || '',
                    timestamp: new Date().toISOString(),
                    ...conversionData
                }
            };
            
            this.track(event);
            this.log('Conversion tracked:', event);
        }
        
        trackClick(element, context = {}) {
            const event = {
                type: 'click',
                data: {
                    element_type: element.tagName.toLowerCase(),
                    element_id: element.id || '',
                    element_class: element.className || '',
                    element_text: element.textContent?.trim().substring(0, 100) || '',
                    element_href: element.href || '',
                    page_url: window.location.href,
                    timestamp: new Date().toISOString(),
                    ...context
                }
            };
            
            this.track(event);
        }
        
        trackScroll(depth) {
            this.track({
                type: 'scroll',
                data: {
                    scroll_depth: depth,
                    page_url: window.location.href,
                    timestamp: new Date().toISOString()
                }
            });
        }
        
        trackFormSubmit(form, context = {}) {
            this.track({
                type: 'form_submit',
                data: {
                    form_id: form.id || '',
                    form_class: form.className || '',
                    form_action: form.action || '',
                    page_url: window.location.href,
                    timestamp: new Date().toISOString(),
                    ...context
                }
            });
        }
        
        track(event) {
            // Add session and user info
            event.session_id = this.sessionId;
            event.user_id = this.userId;
            event.site_id = this.config.siteId;
            
            // Add unique event ID
            event.event_id = this.generateEventId();
            
            // Add to queue
            this.events.push(event);
            
            // Try to send immediately
            this.sendEvent(event);
        }
        
        generateEventId() {
            return 'event_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        }
        
        sendEvent(event) {
            if (navigator.sendBeacon) {
                // Use sendBeacon for better performance
                const data = new Blob([JSON.stringify(event)], {type: 'application/json'});
                navigator.sendBeacon(this.config.apiEndpoint, data);
            } else {
                // Fallback to fetch
                fetch(this.config.apiEndpoint, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(event)
                }).catch(error => {
                    this.log('Failed to send event:', error);
                    this.queue.push(event);
                });
            }
        }
        
        setupClickTracking() {
            document.addEventListener('click', (event) => {
                const target = event.target;
                
                // Track affiliate links specifically
                if (target.classList.contains('affiliate-link') || 
                    target.href?.includes('/go/') || 
                    target.dataset.product) {
                    
                    this.trackClick(target, {
                        link_type: 'affiliate',
                        product_id: target.dataset.product || '',
                        campaign: target.dataset.campaign || ''
                    });
                }
                
                // Track all external links
                if (target.href && target.href.startsWith('http') && 
                    !target.href.includes(window.location.hostname)) {
                    this.trackClick(target, {
                        link_type: 'external'
                    });
                }
            });
        }
        
        setupScrollTracking() {
            let maxDepth = 0;
            const milestones = [25, 50, 75, 90];
            
            const checkScrollDepth = () => {
                const scrollHeight = document.documentElement.scrollHeight - window.innerHeight;
                const scrollPosition = window.scrollY;
                const depth = Math.round((scrollPosition / scrollHeight) * 100);
                
                if (depth > maxDepth) {
                    maxDepth = depth;
                    
                    milestones.forEach(milestone => {
                        if (depth >= milestone && maxDepth <= milestone + 5) {
                            this.trackScroll(milestone);
                        }
                    });
                }
            };
            
            let scrollTimer;
            window.addEventListener('scroll', () => {
                clearTimeout(scrollTimer);
                scrollTimer = setTimeout(checkScrollDepth, 100);
            });
        }
        
        setupFormTracking() {
            document.addEventListener('submit', (event) => {
                const form = event.target;
                if (form.tagName === 'FORM') {
                    this.trackFormSubmit(form);
                }
            });
        }
        
        setupAffiliateLinkTracking() {
            // Auto-setup for affiliate links
            const affiliateLinks = document.querySelectorAll('a[href*="/go/"], a.affiliate-link');
            
            affiliateLinks.forEach(link => {
                // Add click tracking if not already present
                if (!link.dataset.tracked) {
                    link.addEventListener('click', (e) => {
                        this.trackClick(link, {
                            link_type: 'affiliate',
                            product_id: link.dataset.product || '',
                            campaign: link.dataset.campaign || '',
                            destination: link.href
                        });
                    });
                    link.dataset.tracked = 'true';
                }
            });
        }
        
        setupPeriodicSync() {
            // Sync events every 30 seconds
            setInterval(() => {
                if (this.queue.length > 0) {
                    this.processQueue();
                }
            }, 30000);
        }
        
        setupSessionTracking() {
            // Track session end
            const events = ['pagehide', 'beforeunload', 'unload'];
            
            events.forEach(eventType => {
                window.addEventListener(eventType, () => {
                    this.track({
                        type: 'session_end',
                        data: {
                            session_duration: Date.now() - parseInt(this.sessionId.split('_')[1]),
                            events_count: this.events.length,
                            timestamp: new Date().toISOString()
                        }
                    });
                });
            });
        }
        
        processQueue() {
            while (this.queue.length > 0) {
                const event = this.queue.shift();
                this.sendEvent(event);
            }
        }
        
        log(...args) {
            if (this.config.debug) {
                console.log('[AIFlow Tracker]', ...args);
            }
        }
        
        // Public API methods
        identify(userId, traits = {}) {
            this.userId = userId;
            localStorage.setItem('aiflow_user_id', userId);
            
            this.track({
                type: 'identify',
                data: {
                    user_id: userId,
                    traits: traits,
                    timestamp: new Date().toISOString()
                }
            });
        }
        
        page(pageName, properties = {}) {
            this.track({
                type: 'page',
                data: {
                    page_name: pageName,
                    properties: properties,
                    timestamp: new Date().toISOString()
                }
            });
        }
        
        getProductInfo(productId) {
            return new Promise((resolve, reject) => {
                fetch(`/api/product-info/${productId}`)
                    .then(response => response.json())
                    .then(data => resolve(data))
                    .catch(error => reject(error));
            });
        }
        
        // E-commerce specific methods
        trackAddToCart(product, quantity = 1) {
            this.trackConversion({
                type: 'add_to_cart',
                productId: product.id,
                value: product.price * quantity,
                data: {
                    product_name: product.name,
                    quantity: quantity,
                    category: product.category
                }
            });
        }
        
        trackPurchase(order) {
            this.trackConversion({
                type: 'sale',
                value: order.total,
                data: {
                    order_id: order.id,
                    products: order.products,
                    currency: order.currency
                }
            });
        }
        
        trackLead(leadData) {
            this.trackConversion({
                type: 'lead',
                value: leadData.value || 0,
                data: {
                    email: leadData.email,
                    name: leadData.name,
                    source: leadData.source,
                    campaign: leadData.campaign
                }
            });
        }
        
        trackSignup(userData) {
            this.trackConversion({
                type: 'signup',
                value: userData.value || 0,
                data: {
                    user_type: userData.type || 'free',
                    method: userData.method || 'email'
                }
            });
        }
        
        trackDownload(content) {
            this.trackConversion({
                type: 'download',
                value: content.value || 0,
                data: {
                    content_name: content.name,
                    content_type: content.type,
                    file_size: content.size
                }
            });
        }
        
        trackTrial(product) {
            this.trackConversion({
                type: 'trial',
                value: product.trialValue || 0,
                data: {
                    product_name: product.name,
                    trial_length: product.trialDays,
                    product_id: product.id
                }
            });
        }
    }
    
    // Auto-initialize if script tag has data attributes
    let trackerInstance = null;
    
    function initializeTracker() {
        const script = document.querySelector('script[data-site-id]');
        if (script && !trackerInstance) {
            const config = {
                siteId: script.dataset.siteId || 'aiflow_to',
                apiEndpoint: script.dataset.apiEndpoint || 'https://aiflow.to/wp-json/agent6/v1/track-conversion',
                autoTrack: script.dataset.autoTrack !== 'false',
                debug: script.dataset.debug === 'true'
            };
            
            trackerInstance = new AIFlowTracker(config);
        }
    }
    
    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initializeTracker);
    } else {
        initializeTracker();
    }
    
    // Global API
    window.AIFlowTracker = AIFlowTracker;
    
    // Convenience global instance
    window.aiflow = {
        track: (event) => {
            if (!trackerInstance) initializeTracker();
            trackerInstance.track(event);
        },
        
        trackConversion: (data) => {
            if (!trackerInstance) initializeTracker();
            trackerInstance.trackConversion(data);
        },
        
        identify: (userId, traits) => {
            if (!trackerInstance) initializeTracker();
            trackerInstance.identify(userId, traits);
        },
        
        page: (pageName, properties) => {
            if (!trackerInstance) initializeTracker();
            trackerInstance.page(pageName, properties);
        }
    };
    
})(window);