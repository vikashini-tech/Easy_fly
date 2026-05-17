/**
 * Floating Offers Widget - Shows offers on all pages except login
 */

// Offers widget HTML template
const offersWidgetHTML = `
<div id="offersWidget" class="fixed bottom-4 right-4 z-50 max-w-sm">
    <!-- Minimized State -->
    <div id="offersMinimized" class="bg-gradient-to-r from-orange-500 to-red-500 text-white p-4 rounded-lg shadow-lg cursor-pointer hover:shadow-xl transition-all duration-300">
        <div class="flex items-center justify-between">
            <div class="flex items-center">
                <i class="fas fa-tags mr-2 text-lg"></i>
                <span class="font-bold">Hot Deals!</span>
            </div>
            <div class="flex items-center">
                <span id="dealsCount" class="bg-white text-orange-500 px-2 py-1 rounded-full text-xs font-bold mr-2">3</span>
                <i class="fas fa-chevron-up text-sm"></i>
            </div>
        </div>
        <div class="text-xs mt-1 opacity-90">Click to view exclusive offers</div>
    </div>

    <!-- Expanded State -->
    <div id="offersExpanded" class="bg-white rounded-lg shadow-2xl border-t-4 border-orange-500 overflow-hidden" style="display: none;">
        <!-- Header -->
        <div class="bg-gradient-to-r from-orange-500 to-red-500 text-white p-4">
            <div class="flex items-center justify-between">
                <div class="flex items-center">
                    <i class="fas fa-fire mr-2"></i>
                    <span class="font-bold">Flash Offers</span>
                </div>
                <button id="closeOffersWidget" class="text-white hover:text-orange-200">
                    <i class="fas fa-chevron-down"></i>
                </button>
            </div>
        </div>

        <!-- Offers Content -->
        <div class="p-4 max-h-80 overflow-y-auto">
            <!-- Flash Deal 1 -->
            <div class="mb-4 pb-4 border-b border-gray-200">
                <div class="flex items-center justify-between mb-2">
                    <span class="bg-red-100 text-red-800 px-2 py-1 rounded-full text-xs font-bold">FLASH DEAL</span>
                    <span class="text-lg font-bold text-red-600">50% OFF</span>
                </div>
                <h4 class="font-semibold text-gray-800 mb-1">🍕 Food Court Special</h4>
                <p class="text-sm text-gray-600 mb-2">Any combo meal at Main Food Court</p>
                <div class="flex items-center justify-between">
                    <div class="text-xs text-red-600 font-semibold">
                        <i class="fas fa-clock mr-1"></i>
                        <span id="timer1">2h 45m</span> left
                    </div>
                    <button onclick="navigateToOffer('Main Food Court')" class="bg-red-500 text-white px-3 py-1 rounded text-xs hover:bg-red-600">
                        Get Now
                    </button>
                </div>
            </div>

            <!-- Flash Deal 2 -->
            <div class="mb-4 pb-4 border-b border-gray-200">
                <div class="flex items-center justify-between mb-2">
                    <span class="bg-green-100 text-green-800 px-2 py-1 rounded-full text-xs font-bold">LIMITED</span>
                    <span class="text-lg font-bold text-green-600">Buy 2 Get 1</span>
                </div>
                <h4 class="font-semibold text-gray-800 mb-1">🛍️ Duty Free Shopping</h4>
                <p class="text-sm text-gray-600 mb-2">Premium perfumes & cosmetics</p>
                <div class="flex items-center justify-between">
                    <div class="text-xs text-green-600 font-semibold">
                        <i class="fas fa-clock mr-1"></i>
                        <span id="timer2">1h 15m</span> left
                    </div>
                    <button onclick="navigateToOffer('Duty Free Shop')" class="bg-green-500 text-white px-3 py-1 rounded text-xs hover:bg-green-600">
                        Shop Now
                    </button>
                </div>
            </div>

            <!-- Flash Deal 3 -->
            <div class="mb-4">
                <div class="flex items-center justify-between mb-2">
                    <span class="bg-purple-100 text-purple-800 px-2 py-1 rounded-full text-xs font-bold">HOURLY</span>
                    <span class="text-lg font-bold text-purple-600">₹99</span>
                </div>
                <h4 class="font-semibold text-gray-800 mb-1">☕ Coffee Corner Deal</h4>
                <p class="text-sm text-gray-600 mb-2">Premium coffee + pastry combo</p>
                <div class="flex items-center justify-between">
                    <div class="text-xs text-purple-600 font-semibold">
                        <i class="fas fa-clock mr-1"></i>
                        <span id="timer3">58m</span> left
                    </div>
                    <button onclick="navigateToOffer('Coffee Corner')" class="bg-purple-500 text-white px-3 py-1 rounded text-xs hover:bg-purple-600">
                        Order Now
                    </button>
                </div>
            </div>
        </div>

        <!-- Footer -->
        <div class="bg-gray-50 p-3 border-t">
            <button onclick="viewAllOffers()" class="w-full bg-orange-500 text-white py-2 rounded font-semibold hover:bg-orange-600 transition">
                <i class="fas fa-tags mr-2"></i>View All Offers
            </button>
        </div>
    </div>
</div>
`;

// CSS Styles
const offersWidgetCSS = `
<style>
    #offersWidget {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    #offersMinimized {
        animation: pulse-glow 2s infinite;
    }
    
    @keyframes pulse-glow {
        0%, 100% { 
            box-shadow: 0 4px 20px rgba(249, 115, 22, 0.3);
            transform: scale(1);
        }
        50% { 
            box-shadow: 0 8px 30px rgba(249, 115, 22, 0.5);
            transform: scale(1.02);
        }
    }
    
    #offersExpanded {
        animation: slideUp 0.3s ease-out;
        min-width: 320px;
        max-width: 400px;
    }
    
    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .offers-widget-hidden {
        display: none !important;
    }
    
    /* Responsive adjustments */
    @media (max-width: 640px) {
        #offersWidget {
            bottom: 10px;
            right: 10px;
            left: 10px;
            max-width: none;
        }
        
        #offersExpanded {
            min-width: auto;
            max-width: none;
        }
    }
</style>
`;

// Initialize offers widget
function initOffersWidget() {
    // Don't show on login page or offers page
    if (window.location.pathname.includes('login.html') || 
        window.location.pathname.includes('offers.html') ||
        document.title.toLowerCase().includes('login') ||
        document.title.toLowerCase().includes('offers')) {
        return;
    }
    
    // Add CSS
    document.head.insertAdjacentHTML('beforeend', offersWidgetCSS);
    
    // Add HTML
    document.body.insertAdjacentHTML('beforeend', offersWidgetHTML);
    
    // Add event listeners
    setupOffersWidgetEvents();
    
    // Start countdown timers
    startOffersTimers();
}

// Setup event listeners
function setupOffersWidgetEvents() {
    const minimized = document.getElementById('offersMinimized');
    const expanded = document.getElementById('offersExpanded');
    const closeButton = document.getElementById('closeOffersWidget');
    
    // Toggle widget
    minimized.addEventListener('click', () => {
        minimized.style.display = 'none';
        expanded.style.display = 'block';
    });
    
    closeButton.addEventListener('click', () => {
        expanded.style.display = 'none';
        minimized.style.display = 'block';
    });
    
    // Auto-hide expanded state after 10 seconds of no interaction
    let autoHideTimer;
    
    expanded.addEventListener('mouseenter', () => {
        clearTimeout(autoHideTimer);
    });
    
    expanded.addEventListener('mouseleave', () => {
        autoHideTimer = setTimeout(() => {
            expanded.style.display = 'none';
            minimized.style.display = 'block';
        }, 10000);
    });
}

// Start countdown timers
function startOffersTimers() {
    // Timer 1: 2h 45m
    let time1 = 2 * 3600 + 45 * 60;
    // Timer 2: 1h 15m  
    let time2 = 1 * 3600 + 15 * 60;
    // Timer 3: 58m
    let time3 = 58 * 60;
    
    setInterval(() => {
        // Update timer 1
        if (time1 > 0) {
            time1--;
            const h1 = Math.floor(time1 / 3600);
            const m1 = Math.floor((time1 % 3600) / 60);
            document.getElementById('timer1').textContent = h1 > 0 ? `${h1}h ${m1}m` : `${m1}m`;
        } else {
            document.getElementById('timer1').textContent = 'EXPIRED';
        }
        
        // Update timer 2
        if (time2 > 0) {
            time2--;
            const h2 = Math.floor(time2 / 3600);
            const m2 = Math.floor((time2 % 3600) / 60);
            document.getElementById('timer2').textContent = h2 > 0 ? `${h2}h ${m2}m` : `${m2}m`;
        } else {
            document.getElementById('timer2').textContent = 'EXPIRED';
        }
        
        // Update timer 3
        if (time3 > 0) {
            time3--;
            const m3 = Math.floor(time3 / 60);
            document.getElementById('timer3').textContent = `${m3}m`;
        } else {
            document.getElementById('timer3').textContent = 'EXPIRED';
        }
    }, 1000);
}

// Navigate to specific offer
function navigateToOffer(offerName) {
    // Store offer context
    localStorage.setItem('selected_offer', offerName);
    
    // Navigate to offers page
    if (window.location.pathname.includes('offers.html')) {
        // Already on offers page, just scroll to offer
        highlightOffer(offerName);
    } else {
        // Navigate to offers page
        window.open('offers.html', '_blank');
    }
}

// View all offers
function viewAllOffers() {
    window.open('offers.html', '_blank');
}

// Highlight specific offer on offers page
function highlightOffer(offerName) {
    // This function will be called on the offers page
    setTimeout(() => {
        const offerCards = document.querySelectorAll('.offer-card');
        offerCards.forEach(card => {
            const title = card.querySelector('h3');
            if (title && title.textContent.includes(offerName.split(' ')[0])) {
                card.style.border = '3px solid #f97316';
                card.style.boxShadow = '0 0 20px rgba(249, 115, 22, 0.3)';
                card.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        });
    }, 500);
}

// Auto-initialize when DOM is loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initOffersWidget);
} else {
    initOffersWidget();
}
