// SmartEats JavaScript

// ============================================
// Cart State Management
// ============================================

const Cart = {
    getItems() {
        return JSON.parse(localStorage.getItem('smarteats_cart') || '[]');
    },
    
    save(items) {
        localStorage.setItem('smarteats_cart', JSON.stringify(items));
        this.updateBadge();
    },
    
    addItem(item) {
        const cart = this.getItems();
        cart.push({ ...item, quantity: 1 });
        this.save(cart);
        showToast(`${item.name} added to cart!`, 'success');
    },
    
    removeItem(index) {
        const cart = this.getItems();
        cart.splice(index, 1);
        this.save(cart);
    },
    
    updateQuantity(index, qty) {
        const cart = this.getItems();
        if (qty < 1) qty = 1;
        cart[index].quantity = qty;
        this.save(cart);
    },
    
    clear() {
        this.save([]);
    },
    
    getTotal() {
        const cart = this.getItems();
        return cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    },
    
    getItemCount() {
        return this.getItems().length;
    },
    
    updateBadge() {
        const count = this.getItemCount();
        const badge = document.getElementById('cartBadge');
        if (badge) {
            badge.textContent = count;
            badge.style.display = count > 0 ? 'block' : 'none';
            badge.classList.add('cart-badge-animate');
            setTimeout(() => badge.classList.remove('cart-badge-animate'), 300);
        }
        this.renderCartPage();
    },
    
    renderCartPage() {
        const cartPage = document.getElementById('cartItems');
        if (!cartPage) return;
        
        const cart = this.getItems();
        
        if (cart.length === 0) {
            document.getElementById('cartContent').style.display = 'none';
            document.getElementById('emptyCart').style.display = 'block';
            return;
        }
        
        document.getElementById('cartContent').style.display = 'block';
        document.getElementById('emptyCart').style.display = 'none';
        
        cartPage.innerHTML = cart.map((item, index) => `
            <div class="cart-item" data-index="${index}">
                <img src="${item.image_url || 'https://via.placeholder.com/60x60?text=Food'}" class="cart-item-image" alt="${item.name}">
                <div class="cart-item-details">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">$${parseFloat(item.price).toFixed(2)} each</div>
                </div>
                <div class="quantity-stepper">
                    <button class="quantity-btn" onclick="Cart.updateQuantity(${index}, ${item.quantity - 1})">
                        <i class="bi bi-dash"></i>
                    </button>
                    <input type="number" class="quantity-input" value="${item.quantity}" min="1" 
                           onchange="Cart.updateQuantity(${index}, parseInt(this.value) || 1)">
                    <button class="quantity-btn" onclick="Cart.updateQuantity(${index}, ${item.quantity + 1})">
                        <i class="bi bi-plus"></i>
                    </button>
                </div>
                <button class="remove-btn" onclick="Cart.confirmRemove(${index})" title="Remove item">
                    <i class="bi bi-trash"></i>
                </button>
            </div>
        `).join('');
        
        this.updateSummary();
    },
    
    updateSummary() {
        const subtotal = this.getTotal();
        const deliveryFee = 2.99;
        const tax = subtotal * 0.08;
        const total = subtotal + deliveryFee + tax;
        
        const subtotalEl = document.getElementById('subtotal');
        const taxEl = document.getElementById('tax');
        const totalEl = document.getElementById('total');
        
        if (subtotalEl) subtotalEl.textContent = `$${subtotal.toFixed(2)}`;
        if (taxEl) taxEl.textContent = `$${tax.toFixed(2)}`;
        if (totalEl) totalEl.textContent = `$${total.toFixed(2)}`;
    },
    
    confirmRemove(index) {
        if (confirm('Remove this item from your cart?')) {
            const cartItem = document.querySelector(`.cart-item[data-index="${index}"]`);
            if (cartItem) {
                cartItem.classList.add('removing');
                setTimeout(() => {
                    this.removeItem(index);
                    this.updateBadge();
                }, 300);
            }
        }
    }
};

// Make Cart globally available
window.Cart = Cart;


// ============================================
// API Integration Layer
// ============================================

const API = {
    getToken() {
        return localStorage.getItem('smarteats_token');
    },
    
    async request(endpoint, options = {}) {
        const token = this.getToken();
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        showLoading();
        
        try {
            const response = await fetch(endpoint, {
                ...options,
                headers
            });
            
            hideLoading();
            
            if (response.status === 401) {
                localStorage.removeItem('smarteats_token');
                window.location.href = '/login';
                return null;
            }
            
            if (!response.ok) {
                const error = await response.json().catch(() => ({}));
                showToast(error.message || 'An error occurred', 'error');
                throw new Error(error.message || 'Request failed');
            }
            
            return await response.json();
        } catch (error) {
            hideLoading();
            if (!options.skipErrorToast) {
                showToast(error.message || 'Network error', 'error');
            }
            throw error;
        }
    },
    
    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    },
    
    async post(endpoint, body, options = {}) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(body),
            ...options
        });
    }
};

window.API = API;


// ============================================
// Toast Notification System
// ============================================

function showToast(message, type = 'success') {
    const existing = document.querySelector('.toast-notification');
    if (existing) existing.remove();
    
    const toast = document.createElement('div');
    toast.className = `toast-notification toast-${type}`;
    toast.innerHTML = `
        <i class="bi bi-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    document.body.appendChild(toast);
    
    requestAnimationFrame(() => toast.classList.add('show'));
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

window.showToast = showToast;


// ============================================
// Loading Spinner
// ============================================

function showLoading() {
    let loader = document.getElementById('globalLoader');
    if (!loader) {
        loader = document.createElement('div');
        loader.id = 'globalLoader';
        loader.innerHTML = `
            <div class="loader-overlay">
                <div class="loader-spinner"></div>
            </div>
        `;
        document.body.appendChild(loader);
    }
    loader.classList.add('show');
}

function hideLoading() {
    const loader = document.getElementById('globalLoader');
    if (loader) loader.classList.remove('show');
}

window.showLoading = showLoading;
window.hideLoading = hideLoading;


// ============================================
// Category Tab Switching
// ============================================

function filterMenuByCategory(category) {
    const cards = document.querySelectorAll('.food-card');
    const activeTab = document.querySelector('.category-tab.active');
    
    cards.forEach(card => {
        const cardCategory = card.dataset.category;
        const shouldShow = category === 'all' || cardCategory === category;
        
        if (shouldShow) {
            card.style.display = '';
            requestAnimationFrame(() => card.classList.add('fade-in'));
        } else {
            card.style.display = 'none';
            card.classList.remove('fade-in');
        }
    });
    
    if (activeTab) {
        document.querySelectorAll('.category-tab').forEach(tab => {
            tab.classList.toggle('active', tab.dataset.category === category);
        });
    }
    
    window.location.hash = category === 'all' ? '' : category.toLowerCase();
}

window.filterMenuByCategory = filterMenuByCategory;


// ============================================
// Chatbot Panel
// ============================================

const Chat = {
    mode: 'ask',
    buildState: {
        step: 0,
        mood: '',
        cuisine: '',
        dietary: '',
        items: []
    },
    
    open(mode = 'ask') {
        const chatPanel = document.getElementById('chatPanel');
        const chatToggle = document.getElementById('chatToggle');
        const chatSuggestions = document.getElementById('chatSuggestions');
        
        if (chatPanel && chatToggle) {
            chatPanel.classList.add('show');
            chatToggle.classList.add('hidden');
            
            setTimeout(() => {
                if (chatSuggestions) chatSuggestions.style.display = 'flex';
            }, 800);
        }
        
        this.mode = mode;
        
        if (mode === 'build') {
            this.startBuildMeal();
        }
    },
    
    close() {
        const chatPanel = document.getElementById('chatPanel');
        const chatToggle = document.getElementById('chatToggle');
        
        if (chatPanel && chatToggle) {
            chatPanel.classList.remove('show', 'minimized');
            chatToggle.classList.remove('hidden');
        }
    },
    
    minimize() {
        const chatPanel = document.getElementById('chatPanel');
        const icon = document.getElementById('chatMinimize')?.querySelector('i');
        
        if (chatPanel) {
            chatPanel.classList.toggle('minimized');
            if (icon) {
                icon.className = chatPanel.classList.contains('minimized') ? 'bi bi-plus-lg' : 'bi bi-dash-lg';
            }
        }
    },
    
    switchMode(mode) {
        this.mode = mode;
        
        document.getElementById('modeAsk')?.classList.toggle('active', mode === 'ask');
        document.getElementById('modeBuild')?.classList.toggle('active', mode === 'build');
        
        if (mode === 'build') {
            this.startBuildMeal();
        } else {
            this.resetBuildState();
        }
    },
    
    resetBuildState() {
        this.buildState = { step: 0, mood: '', cuisine: '', dietary: '', items: [] };
    },
    
    startBuildMeal() {
        this.resetBuildState();
        const messages = document.getElementById('chatMessages');
        if (messages) messages.innerHTML = '';
        
        this.renderBotMessage("I'd love to help you build a custom meal! Let's start.\n\n**What are you in the mood for?** (e.g., something light, hearty, spicy, or sweet)");
        this.buildState.step = 1;
    },
    
    getTimestamp() {
        return new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
    },
    
    renderMessage(role, content, extras = {}) {
        const messages = document.getElementById('chatMessages');
        if (!messages) return;
        
        const wrapper = document.createElement('div');
        wrapper.className = `chat-bubble-wrapper ${role === 'user' ? 'user' : 'bot'}`;
        
        let bubbleContent = '';
        
        if (role === 'user') {
            bubbleContent = `<div class="chat-bubble-user">${content}</div>`;
        } else {
            bubbleContent = `<div class="chat-bubble-bot">${content}</div>`;
            
            if (extras.foodCards) {
                bubbleContent += extras.foodCards.map(item => this.renderMealCard(item)).join('');
            }
            
            if (extras.mealSummary) {
                bubbleContent += this.renderMealSummary();
            }
            
            if (extras.showAddToCart) {
                bubbleContent += `
                    <button class="btn btn-primary mt-2" onclick="Chat.addMealToCart()" style="width: 100%;">
                        <i class="bi bi-cart-plus me-2"></i>Add All to Cart
                    </button>
                `;
            }
        }
        
        wrapper.innerHTML = bubbleContent + `<span class="chat-timestamp">${this.getTimestamp()}</span>`;
        messages.appendChild(wrapper);
        messages.scrollTop = messages.scrollHeight;
        
        if (role === 'user') {
            const suggestions = document.getElementById('chatSuggestions');
            if (suggestions) suggestions.style.display = 'none';
        }
    },
    
    renderMealCard(item) {
        return `
            <div class="chat-food-card">
                <img src="${item.image_url || 'https://via.placeholder.com/200x100?text=Food'}" alt="${item.name}">
                <div class="chat-food-card-body">
                    <div class="chat-food-card-title">${item.name}</div>
                    <div class="d-flex justify-content-between align-items-center">
                        <span class="chat-food-card-price">$${parseFloat(item.price).toFixed(2)}</span>
                        <button class="btn btn-cart btn-sm" onclick="Cart.addItem({id: ${item.id}, name: '${item.name}', price: ${item.price}})">
                            <i class="bi bi-cart-plus"></i> Add
                        </button>
                    </div>
                </div>
            </div>
        `;
    },
    
    renderMealSummary() {
        const items = this.buildState.items;
        let itemsHtml = items.map(item => `
            <li><span>${item.name} x${item.qty}</span><span>$${(item.price * item.qty).toFixed(2)}</span></li>
        `).join('');
        
        const total = items.reduce((sum, item) => sum + (item.price * item.qty), 0);
        
        return `
            <div class="meal-builder-card">
                <h6><i class="bi bi-check2-square"></i> Your Meal So Far</h6>
                <ul class="meal-item-list">
                    ${itemsHtml}
                    <li><span>Total</span><span>$${total.toFixed(2)}</span></li>
                </ul>
            </div>
        `;
    },
    
    renderTypingIndicator() {
        const messages = document.getElementById('chatMessages');
        if (!messages) return;
        
        const wrapper = document.createElement('div');
        wrapper.className = 'chat-bubble-wrapper bot';
        wrapper.id = 'typingIndicator';
        wrapper.innerHTML = `
            <div class="typing-indicator">
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
            </div>
        `;
        messages.appendChild(wrapper);
        messages.scrollTop = messages.scrollHeight;
    },
    
    removeTypingIndicator() {
        document.getElementById('typingIndicator')?.remove();
    },
    
    renderUserMessage(text) {
        this.renderMessage('user', text);
    },
    
    renderBotMessage(text, options = {}) {
        this.renderMessage('bot', text, options);
    },
    
    async sendMessage(text) {
        if (!text.trim()) return;
        
        this.renderUserMessage(text);
        
        const chatInput = document.getElementById('chatInput');
        if (chatInput) chatInput.value = '';
        
        this.renderTypingIndicator();
        
        try {
            const response = await API.post('/api/chat/message', {
                message: text,
                mode: this.mode,
                buildState: this.buildState
            }, { skipErrorToast: true });
            
            this.removeTypingIndicator();
            
            if (this.mode === 'build' && response.buildState) {
                this.buildState = response.buildState;
                
                if (response.mealComplete) {
                    this.renderBotMessage(response.response || 'Your meal is ready!', {
                        mealSummary: true,
                        showAddToCart: true
                    });
                } else if (response.showMealSummary) {
                    this.renderBotMessage(response.response || 'Here\'s your meal so far:', {
                        mealSummary: true
                    });
                } else {
                    this.renderBotMessage(response.response);
                }
            } else {
                this.renderBotMessage(response.response || 'I\'m here to help!', {
                    foodCards: response.foodCards || []
                });
            }
        } catch (error) {
            this.removeTypingIndicator();
            // Fallback demo response
            setTimeout(() => {
                this.renderBotMessage("I'm analyzing your request. Here are some popular items:", {
                    foodCards: [
                        { id: 1, name: 'Grilled Chicken Salad', price: 12.99, image_url: '' },
                        { id: 2, name: 'Beef Burger Combo', price: 14.99, image_url: '' }
                    ]
                });
            }, 500);
        }
    },
    
    addMealToCart() {
        const items = this.buildState.items;
        items.forEach(item => {
            for (let i = 0; i < item.qty; i++) {
                Cart.addItem({ id: item.id, name: item.name, price: item.price });
            }
        });
        
        this.renderUserMessage("Yes, add to cart!");
        this.renderBotMessage("Great! Your meal has been added to the cart.");
        
        this.resetBuildState();
    }
};

window.Chat = Chat;


// ============================================
// Global Initialization
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    // Initialize cart badge
    Cart.updateBadge();
    
    // Initialize order badge
    const orders = JSON.parse(localStorage.getItem('smarteats_orders') || '[]');
    const activeOrders = orders.filter(o => o.status !== 'delivered' && o.status !== 'cancelled').length;
    const orderBadge = document.getElementById('orderBadge');
    if (orderBadge) {
        orderBadge.textContent = activeOrders;
        orderBadge.style.display = activeOrders > 0 ? 'block' : 'none';
    }
    
    // Initialize chat welcome
    const chatMessages = document.getElementById('chatMessages');
    if (chatMessages && chatMessages.children.length === 0) {
        Chat.renderBotMessage("Hi! I'm Foodie, your personal food assistant. I can help you find the perfect meal or help you build a custom meal. What would you like today?");
    }
    
    // Handle URL hash for category
    const hash = window.location.hash.slice(1).toLowerCase();
    const categories = ['breakfast', 'lunch', 'dinner'];
    if (categories.includes(hash)) {
        const category = hash.charAt(0).toUpperCase() + hash.slice(1);
        filterMenuByCategory(category);
    }
    
    // Add fade-in to body
    document.body.classList.add('page-loaded');
});


// ============================================
// Page fade-in transition
// ============================================

const pageStyle = document.createElement('style');
pageStyle.textContent = `
    body {
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    body.page-loaded {
        opacity: 1;
    }
    
    .toast-notification {
        position: fixed;
        top: 80px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: var(--radius-md);
        background: white;
        box-shadow: var(--shadow-lg);
        display: flex;
        align-items: center;
        gap: 0.75rem;
        z-index: 2000;
        transform: translateX(120%);
        transition: transform 0.3s ease;
    }
    
    .toast-notification.show {
        transform: translateX(0);
    }
    
    .toast-success { border-left: 4px solid var(--success); }
    .toast-success i { color: var(--success); }
    
    .toast-error { border-left: 4px solid var(--danger); }
    .toast-error i { color: var(--danger); }
    
    .toast-info { border-left: 4px solid var(--primary); }
    .toast-info i { color: var(--primary); }
    
    .loader-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(255,255,255,0.8);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 9999;
        opacity: 0;
        visibility: hidden;
        transition: all 0.3s ease;
    }
    
    .loader-overlay.show {
        opacity: 1;
        visibility: visible;
    }
    
    .loader-spinner {
        width: 48px;
        height: 48px;
        border: 4px solid var(--primary-light);
        border-top-color: var(--primary);
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
`;
document.head.appendChild(pageStyle);
