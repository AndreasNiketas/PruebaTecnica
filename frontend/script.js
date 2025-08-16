// E-Commerce App - Enhanced Version
class ECommerceApp {
    constructor() {
        this.API_BASE = 'http://localhost:5000/api';
        this.currentUser = null;
        this.currentProducts = [];
        this.currentCategories = [];
        this.cart = null;
        this.isLoading = false;
        
        this.init();
    }

    // Initialize the application
    init() {
        this.setupEventListeners();
        this.checkAuthStatus();
    }

    // Setup event listeners
    setupEventListeners() {
        // Search functionality
        const searchInput = document.getElementById('searchInput');
        if (searchInput) {
            searchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.searchProducts();
                }
            });
            
            // Real-time search
            searchInput.addEventListener('input', this.debounce(() => {
                this.searchProducts();
            }, 300));
        }

        // Form submissions
        document.addEventListener('submit', (e) => {
            if (e.target.closest('#productForm')) {
                e.preventDefault();
                this.saveProduct();
            } else if (e.target.closest('#categoryForm')) {
                e.preventDefault();
                this.saveCategory();
            }
        });

        // ESC key to close modals
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                const openModals = document.querySelectorAll('.modal.show');
                openModals.forEach(modal => {
                    const bsModal = bootstrap.Modal.getInstance(modal);
                    if (bsModal) bsModal.hide();
                });
            }
        });
    }

    // Utility function for debouncing
    debounce(func, wait) {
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

    // Show/hide loading overlay
    showLoading(show = true) {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.style.display = show ? 'flex' : 'none';
        }
        this.isLoading = show;
    }

    // Enhanced notification system
    showNotification(message, type = 'info', duration = 3000) {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} notification-toast position-fixed`;
        notification.style.cssText = `
            top: 20px;
            right: 20px;
            z-index: 10000;
            min-width: 300px;
            animation: slideInRight 0.3s ease;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            border: none;
            border-radius: 12px;
        `;
        
        const icon = type === 'success' ? 'fa-check-circle' : 
                    type === 'danger' ? 'fa-exclamation-circle' : 
                    type === 'warning' ? 'fa-exclamation-triangle' : 'fa-info-circle';
        
        notification.innerHTML = `
            <div class="d-flex align-items-center">
                <i class="fas ${icon} me-2"></i>
                <span>${message}</span>
                <button type="button" class="btn-close ms-auto" onclick="this.parentElement.parentElement.remove()"></button>
            </div>
        `;

        document.body.appendChild(notification);

        setTimeout(() => {
            if (notification.parentNode) {
                notification.style.animation = 'slideOutRight 0.3s ease';
                setTimeout(() => notification.remove(), 300);
            }
        }, duration);
    }

    // Check authentication status
    async checkAuthStatus() {
        const token = localStorage.getItem('token');
        if (token) {
            try {
                this.showLoading(true);
                const response = await this.apiRequest(`${this.API_BASE}/auth/validate-token`, { 
                    method: 'POST' 
                });
                const data = await response.json();
                
                if (data.valid) {
                    this.currentUser = data.user;
                    this.updateNavbar();
                    this.showHome();
                    await Promise.all([
                        this.loadCategories(),
                        this.loadCart()
                    ]);
                } else {
                    localStorage.removeItem('token');
                    this.showLogin();
                }
            } catch (error) {
                console.error('Auth check error:', error);
                localStorage.removeItem('token');
                this.showLogin();
            } finally {
                this.showLoading(false);
            }
        } else {
            this.showLogin();
        }
    }

    // Authentication functions
    async login(event) {
        event.preventDefault();
        
        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value;
        
        if (!username || !password) {
            this.showNotification('Por favor completa todos los campos', 'warning');
            return;
        }

        const submitBtn = event.target.querySelector('button[type="submit"]');
        const loader = submitBtn.querySelector('.btn-loader');
        const originalText = submitBtn.innerHTML;
        
        try {
            submitBtn.disabled = true;
            loader.style.display = 'inline-block';
            
            const response = await fetch(`${this.API_BASE}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });
            
            const data = await response.json();
            
            if (data.token) {
                localStorage.setItem('token', data.token);
                this.currentUser = data.user;
                this.updateNavbar();
                this.showHome();
                
                await Promise.all([
                    this.loadCategories(),
                    this.loadCart()
                ]);
                
                this.showNotification(`¡Bienvenido, ${data.user.nombre}!`, 'success');
            } else {
                this.showNotification(data.error || 'Error de autenticación', 'danger');
            }
        } catch (error) {
            console.error('Login error:', error);
            this.showNotification('Error de conexión', 'danger');
        } finally {
            submitBtn.disabled = false;
            loader.style.display = 'none';
            submitBtn.innerHTML = originalText;
        }
    }

    logout() {
        if (confirm('¿Estás seguro que deseas cerrar sesión?')) {
            localStorage.removeItem('token');
            this.currentUser = null;
            this.cart = null;
            this.updateNavbar();
            this.showLogin();
            this.showNotification('Sesión cerrada correctamente', 'info');
        }
    }

    // Update navbar based on user state
    updateNavbar() {
        const authButtons = document.getElementById('authButtons');
        const loginButton = document.getElementById('loginButton');
        const userName = document.getElementById('userName');
        const sidebar = document.getElementById('sidebar');
        const mainContent = document.getElementById('mainContent');
        
        if (this.currentUser) {
            authButtons.style.display = 'flex';
            loginButton.style.display = 'none';
            userName.textContent = this.currentUser.nombre;
            sidebar.style.display = 'block';
            mainContent.className = 'col-lg-9 col-md-8 main-content';
            
            // Show admin menu items
            if (this.currentUser.rol === 'admin') {
                ['adminDivider', 'adminHeader', 'adminMenuProducts', 'adminMenuCategories', 'adminMenuOrders']
                    .forEach(id => {
                        const element = document.getElementById(id);
                        if (element) element.style.display = 'block';
                    });
            }
        } else {
            authButtons.style.display = 'none';
            loginButton.style.display = 'block';
            sidebar.style.display = 'none';
            mainContent.className = 'col-md-12 main-content';
        }
    }

    // View management functions
    hideAllViews() {
        const views = ['loginForm', 'homeView', 'cartView', 'ordersView', 
                      'adminProductsView', 'adminCategoriesView', 'adminOrdersView'];
        views.forEach(view => {
            const element = document.getElementById(view);
            if (element) element.style.display = 'none';
        });
    }

    showLogin() {
        this.hideAllViews();
        document.getElementById('loginForm').style.display = 'block';
        // Focus on username field
        setTimeout(() => {
            const usernameField = document.getElementById('username');
            if (usernameField) usernameField.focus();
        }, 100);
    }

    async showHome() {
        if (!this.currentUser) {
            this.showLogin();
            return;
        }
        this.hideAllViews();
        document.getElementById('homeView').style.display = 'block';
        await this.loadProducts();
    }

    async showCart() {
        if (!this.currentUser) {
            this.showLogin();
            return;
        }
        this.hideAllViews();
        document.getElementById('cartView').style.display = 'block';
        await this.loadCart();
    }

    async showOrders() {
        if (!this.currentUser) {
            this.showLogin();
            return;
        }
        this.hideAllViews();
        document.getElementById('ordersView').style.display = 'block';
        await this.loadOrders();
    }

    async showAdminProducts() {
        if (!this.currentUser || this.currentUser.rol !== 'admin') {
            this.showNotification('Acceso denegado', 'danger');
            return;
        }
        this.hideAllViews();
        document.getElementById('adminProductsView').style.display = 'block';
        await this.loadAdminProducts();
    }

    async showAdminCategories() {
        if (!this.currentUser || this.currentUser.rol !== 'admin') {
            this.showNotification('Acceso denegado', 'danger');
            return;
        }
        this.hideAllViews();
        document.getElementById('adminCategoriesView').style.display = 'block';
        await this.loadAdminCategories();
    }

    async showAdminOrders() {
        if (!this.currentUser || this.currentUser.rol !== 'admin') {
            this.showNotification('Acceso denegado', 'danger');
            return;
        }
        this.hideAllViews();
        document.getElementById('adminOrdersView').style.display = 'block';
        await this.loadAdminOrders();
    }

    // API request helper
    async apiRequest(url, options = {}) {
        const token = localStorage.getItem('token');
        
        if (token) {
            options.headers = {
                ...options.headers,
                'Authorization': `Bearer ${token}`
            };
        }
        
        return fetch(url, options);
    }

    // Category management
    async loadCategories() {
        try {
            const response = await fetch(`${this.API_BASE}/categories`);
            const data = await response.json();
            
            if (data.categories) {
                this.currentCategories = data.categories;
                this.updateCategoryList();
                this.updateProductCategorySelect();
            }
        } catch (error) {
            console.error('Error loading categories:', error);
            this.showNotification('Error al cargar categorías', 'danger');
        }
    }

    updateCategoryList() {
        const categoryList = document.getElementById('categoryList');
        if (!categoryList) return;
        
        let html = `<button class="category-item active" onclick="app.filterByCategory(null)">
            <i class="fas fa-th-large me-2"></i>
            Todas las categorías
        </button>`;
        
        this.currentCategories.forEach(category => {
            html += `<button class="category-item" onclick="app.filterByCategory(${category.id})">
                <i class="fas fa-tag me-2"></i>
                ${category.nombre}
            </button>`;
        });
        
        categoryList.innerHTML = html;
    }

    filterByCategory(categoryId) {
        // Update active category button
        const buttons = document.querySelectorAll('#categoryList .category-item');
        buttons.forEach(btn => btn.classList.remove('active'));
        
        if (categoryId) {
            event.target.classList.add('active');
            this.loadProducts(categoryId);
        } else {
            document.querySelector('#categoryList .category-item:first-child').classList.add('active');
            this.loadProducts();
        }
    }

    // Product management
    async loadProducts(categoryId = null) {
        try {
            this.showLoading(true);
            let url = `${this.API_BASE}/products`;
            if (categoryId) {
                url += `?category_id=${categoryId}`;
            }
            
            const response = await fetch(url);
            const data = await response.json();
            
            if (data.products) {
                this.currentProducts = data.products;
                this.displayProducts(this.currentProducts);
            }
        } catch (error) {
            console.error('Error loading products:', error);
            this.showNotification('Error al cargar productos', 'danger');
        } finally {
            this.showLoading(false);
        }
    }

    displayProducts(products) {
        const productGrid = document.getElementById('productGrid');
        if (!productGrid) return;
        
        if (products.length === 0) {
            productGrid.innerHTML = `
                <div class="col-12">
                    <div class="alert alert-info text-center animate-fade-in">
                        <i class="fas fa-box-open fa-3x mb-3 text-muted"></i>
                        <h5>No hay productos disponibles</h5>
                        <p class="mb-0">Intenta con una categoría diferente</p>
                    </div>
                </div>
            `;
            return;
        }
        
        let html = '';
        products.forEach(product => {
            const imageUrl = product.foto || 'https://via.placeholder.com/300x220?text=Producto';
            const price = parseFloat(product.precio_con_iva || 0);
            const isOutOfStock = product.stock === 0;
            
            html += `
                <div class="product-card animate-fade-in">
                    <img src="${imageUrl}" class="product-img" alt="${product.nombre}" 
                         onerror="this.src='https://via.placeholder.com/300x220?text=Sin+Imagen'">
                    <div class="card-body">
                        <h5 class="card-title">${product.nombre}</h5>
                        <p class="card-text">${product.descripcion || 'Sin descripción disponible'}</p>
                        <p class="card-text">
                            <small class="text-muted">${product.categoria_nombre || 'Sin categoría'}</small>
                        </p>
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <span class="h5 text-success mb-0">${price.toLocaleString()}</span>
                            <small class="text-muted">
                                <i class="fas fa-boxes me-1"></i>
                                Stock: ${product.stock}
                            </small>
                        </div>
                    </div>
                    <div class="card-footer">
                        <div class="quantity-controls d-flex align-items-center justify-content-between">
                            <div class="d-flex align-items-center">
                                <button class="btn btn-sm btn-outline-secondary" 
                                        onclick="app.changeQuantity(${product.id}, -1)" 
                                        ${isOutOfStock ? 'disabled' : ''}>
                                    <i class="fas fa-minus"></i>
                                </button>
                                <input type="number" class="form-control form-control-sm mx-2 text-center" 
                                       id="qty_${product.id}" value="1" min="1" max="${product.stock}" 
                                       style="width: 70px;" ${isOutOfStock ? 'disabled' : ''}>
                                <button class="btn btn-sm btn-outline-secondary" 
                                        onclick="app.changeQuantity(${product.id}, 1)" 
                                        ${isOutOfStock ? 'disabled' : ''}>
                                    <i class="fas fa-plus"></i>
                                </button>
                            </div>
                            <button class="btn btn-primary btn-sm" 
                                    onclick="app.addToCart(${product.id})" 
                                    ${isOutOfStock ? 'disabled' : ''}>
                                <i class="fas fa-cart-plus me-1"></i>
                                ${isOutOfStock ? 'Agotado' : 'Agregar'}
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });
        
        productGrid.innerHTML = html;
    }

    changeQuantity(productId, change) {
        const qtyInput = document.getElementById(`qty_${productId}`);
        if (!qtyInput) return;
        
        let newQty = parseInt(qtyInput.value) + change;
        const product = this.currentProducts.find(p => p.id === productId);
        
        if (newQty < 1) newQty = 1;
        if (newQty > product.stock) newQty = product.stock;
        
        qtyInput.value = newQty;
    }

    async addToCart(productId) {
        const qtyInput = document.getElementById(`qty_${productId}`);
        const quantity = parseInt(qtyInput.value);
        
        try {
            const response = await this.apiRequest(`${this.API_BASE}/cart/add`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    producto_id: productId,
                    cantidad: quantity
                })
            });
            
            const data = await response.json();
            
            if (data.message) {
                this.showNotification('Producto agregado al carrito', 'success');
                await this.loadCart();
                
                // Add animation to cart button
                const cartBtn = document.getElementById('cartButton');
                if (cartBtn) {
                    cartBtn.style.animation = 'bounce 0.6s ease';
                    setTimeout(() => cartBtn.style.animation = '', 600);
                }
            } else {
                this.showNotification(data.error || 'Error al agregar producto', 'danger');
            }
        } catch (error) {
            console.error('Error adding to cart:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    // Cart management
    async loadCart() {
        try {
            const response = await this.apiRequest(`${this.API_BASE}/cart`);
            const data = await response.json();
            
            if (data.cart_id !== undefined) {
                this.cart = data;
                this.updateCartDisplay();
                this.updateCartBadge();
            }
        } catch (error) {
            console.error('Error loading cart:', error);
        }
    }

    updateCartDisplay() {
        const cartItems = document.getElementById('cartItems');
        const cartSummary = document.getElementById('cartSummary');
        
        if (!cartItems || !cartSummary) return;
        
        if (!this.cart || this.cart.items.length === 0) {
            cartItems.innerHTML = `
                <div class="alert alert-info text-center animate-fade-in">
                    <i class="fas fa-shopping-cart fa-3x mb-3 text-muted"></i>
                    <h5>Tu carrito está vacío</h5>
                    <p class="mb-0">¡Agrega algunos productos increíbles!</p>
                    <button class="btn btn-primary mt-3" onclick="app.showHome()">
                        <i class="fas fa-shopping-bag me-2"></i>Ir de compras
                    </button>
                </div>
            `;
            cartSummary.style.display = 'none';
            return;
        }
        
        let html = '';
        this.cart.items.forEach(item => {
            const imageUrl = item.foto || 'https://via.placeholder.com/80x80?text=Producto';
            const price = parseFloat(item.precio_unitario);
            const subtotal = parseFloat(item.subtotal);
            
            html += `
                <div class="card animate-fade-in">
                    <div class="card-body">
                        <div class="row align-items-center">
                            <div class="col-md-2 col-3">
                                <img src="${imageUrl}" class="img-fluid rounded" 
                                     alt="${item.producto_nombre}"
                                     onerror="this.src='https://via.placeholder.com/80x80?text=Sin+Imagen'">
                            </div>
                            <div class="col-md-4 col-9">
                                <h6 class="mb-1">${item.producto_nombre}</h6>
                                <small class="text-muted">
                                    <i class="fas fa-tag me-1"></i>
                                    ${item.categoria_nombre || 'Sin categoría'}
                                </small>
                            </div>
                            <div class="col-md-2 col-6 text-center">
                                <strong>${price.toLocaleString()}</strong>
                            </div>
                            <div class="col-md-3 col-6">
                                <div class="input-group input-group-sm">
                                    <button class="btn btn-outline-secondary" 
                                            onclick="app.updateCartQuantity(${item.id}, ${item.cantidad - 1})">
                                        <i class="fas fa-minus"></i>
                                    </button>
                                    <input type="number" class="form-control text-center" 
                                           value="${item.cantidad}" readonly>
                                    <button class="btn btn-outline-secondary" 
                                            onclick="app.updateCartQuantity(${item.id}, ${item.cantidad + 1})">
                                        <i class="fas fa-plus"></i>
                                    </button>
                                </div>
                            </div>
                            <div class="col-md-1 col-6 text-end">
                                <strong>${subtotal.toLocaleString()}</strong>
                            </div>
                            <div class="col-md-1 col-6 text-end">
                                <button class="btn btn-danger btn-sm" 
                                        onclick="app.removeFromCart(${item.id})"
                                        title="Eliminar producto">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });
        
        cartItems.innerHTML = html;
        
        // Update summary
        const subtotal = parseFloat(this.cart.subtotal);
        document.getElementById('cartSubtotal').textContent = `${subtotal.toLocaleString()}`;
        document.getElementById('cartTotalItems').textContent = this.cart.total_items;
        cartSummary.style.display = 'block';
    }

    updateCartBadge() {
        const badge = document.getElementById('cartBadge');
        if (!badge) return;
        
        if (this.cart && this.cart.total_items > 0) {
            badge.textContent = this.cart.total_items;
            badge.style.display = 'flex';
        } else {
            badge.style.display = 'none';
        }
    }

    async updateCartQuantity(itemId, newQuantity) {
        if (newQuantity <= 0) {
            this.removeFromCart(itemId);
            return;
        }
        
        try {
            const response = await this.apiRequest(`${this.API_BASE}/cart/update/${itemId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ cantidad: newQuantity })
            });
            
            const data = await response.json();
            
            if (data.message) {
                await this.loadCart();
            } else {
                this.showNotification(data.error || 'Error al actualizar cantidad', 'danger');
            }
        } catch (error) {
            console.error('Error updating cart quantity:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    async removeFromCart(itemId) {
        if (!confirm('¿Eliminar este producto del carrito?')) return;
        
        try {
            const response = await this.apiRequest(`${this.API_BASE}/cart/remove/${itemId}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.message) {
                await this.loadCart();
                this.showNotification('Producto eliminado del carrito', 'info');
            } else {
                this.showNotification(data.error || 'Error al eliminar producto', 'danger');
            }
        } catch (error) {
            console.error('Error removing from cart:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    async clearCart() {
        if (!confirm('¿Vaciar todo el carrito?')) return;
        
        try {
            const response = await this.apiRequest(`${this.API_BASE}/cart/clear`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.message) {
                await this.loadCart();
                this.showNotification('Carrito vaciado', 'info');
            } else {
                this.showNotification(data.error || 'Error al vaciar carrito', 'danger');
            }
        } catch (error) {
            console.error('Error clearing cart:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    async createOrder() {
        if (!confirm('¿Realizar el pedido?')) return;
        
        try {
            this.showLoading(true);
            const response = await this.apiRequest(`${this.API_BASE}/orders`, {
                method: 'POST'
            });
            
            const data = await response.json();
            
            if (data.message) {
                const total = parseFloat(data.total);
                this.showNotification(
                    `Pedido creado exitosamente. Total: ${total.toLocaleString()}`, 
                    'success', 
                    5000
                );
                await this.loadCart();
                this.showOrders();
            } else {
                this.showNotification(data.error || 'Error al crear pedido', 'danger');
            }
        } catch (error) {
            console.error('Error creating order:', error);
            this.showNotification('Error de conexión', 'danger');
        } finally {
            this.showLoading(false);
        }
    }

    // Orders management
    async loadOrders() {
        try {
            this.showLoading(true);
            const response = await this.apiRequest(`${this.API_BASE}/orders`);
            const data = await response.json();
            
            if (data.orders) {
                this.displayOrders(data.orders);
            }
        } catch (error) {
            console.error('Error loading orders:', error);
            this.showNotification('Error al cargar pedidos', 'danger');
        } finally {
            this.showLoading(false);
        }
    }

    displayOrders(orders) {
        const ordersList = document.getElementById('ordersList');
        if (!ordersList) return;
        
        if (orders.length === 0) {
            ordersList.innerHTML = `
                <div class="alert alert-info text-center animate-fade-in">
                    <i class="fas fa-clipboard-list fa-3x mb-3 text-muted"></i>
                    <h5>No tienes pedidos realizados</h5>
                    <p class="mb-0">¡Haz tu primera compra!</p>
                    <button class="btn btn-primary mt-3" onclick="app.showHome()">
                        <i class="fas fa-shopping-bag me-2"></i>Ir de compras
                    </button>
                </div>
            `;
            return;
        }
        
        const statusConfig = {
            'pendiente': { class: 'warning', icon: 'fa-clock' },
            'confirmado': { class: 'info', icon: 'fa-check' },
            'enviado': { class: 'primary', icon: 'fa-truck' },
            'entregado': { class: 'success', icon: 'fa-check-circle' },
            'cancelado': { class: 'danger', icon: 'fa-times-circle' }
        };
        
        let html = '';
        orders.forEach(order => {
            const status = statusConfig[order.estado] || { class: 'secondary', icon: 'fa-question' };
            const total = parseFloat(order.total);
            const ivaTotal = parseFloat(order.iva_total);
            const date = new Date(order.fecha_pedido);
            
            html += `
                <div class="card animate-fade-in">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <div>
                            <h6 class="mb-0">
                                <i class="fas fa-receipt me-2"></i>
                                Pedido #${order.id}
                            </h6>
                            <small class="text-muted">
                                <i class="fas fa-calendar me-1"></i>
                                ${date.toLocaleDateString()} ${date.toLocaleTimeString()}
                            </small>
                        </div>
                        <span class="badge bg-${status.class} d-flex align-items-center">
                            <i class="fas ${status.icon} me-1"></i>
                            ${order.estado.toUpperCase()}
                        </span>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-6">
                                <div class="d-flex justify-content-between mb-2">
                                    <span><strong>Subtotal:</strong></span>
                                    <span>${(total - ivaTotal).toLocaleString()}</span>
                                </div>
                                <div class="d-flex justify-content-between mb-2">
                                    <span><strong>IVA:</strong></span>
                                    <span>${ivaTotal.toLocaleString()}</span>
                                </div>
                                <div class="d-flex justify-content-between">
                                    <span><strong>Total:</strong></span>
                                    <span class="h6 text-success mb-0">${total.toLocaleString()}</span>
                                </div>
                            </div>
                            <div class="col-md-6 text-end">
                                <button class="btn btn-outline-primary btn-sm" 
                                        onclick="app.viewOrderDetails(${order.id})"
                                        title="Ver detalles del pedido">
                                    <i class="fas fa-eye me-1"></i>Ver Detalles
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });
        
        ordersList.innerHTML = html;
    }

    async viewOrderDetails(orderId) {
        try {
            const response = await this.apiRequest(`${this.API_BASE}/orders/${orderId}`);
            const data = await response.json();
            
            if (data.order) {
                this.showOrderDetailsModal(data.order);
            }
        } catch (error) {
            console.error('Error loading order details:', error);
            this.showNotification('Error al cargar detalles del pedido', 'danger');
        }
    }

    showOrderDetailsModal(order) {
        const total = parseFloat(order.total);
        const ivaTotal = parseFloat(order.iva_total);
        const date = new Date(order.fecha_pedido);
        
        let detailsHtml = '';
        order.details.forEach(detail => {
            const price = parseFloat(detail.precio_unitario);
            const subtotal = parseFloat(detail.subtotal);
            
            detailsHtml += `
                <div class="row mb-3 p-3 border rounded">
                    <div class="col-md-6">
                        <h6 class="mb-1">${detail.producto_nombre}</h6>
                        <small class="text-muted">Cantidad: ${detail.cantidad}</small>
                    </div>
                    <div class="col-md-3 text-end">
                        <span>${price.toLocaleString()}</span>
                        <br><small class="text-muted">c/u</small>
                    </div>
                    <div class="col-md-3 text-end">
                        <strong>${subtotal.toLocaleString()}</strong>
                    </div>
                </div>
            `;
        });
        
        const modalHtml = `
            <div class="modal fade" id="orderDetailsModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content modern-modal">
                        <div class="modal-header modern-modal-header">
                            <div class="modal-title-wrapper">
                                <h5 class="modal-title">
                                    <i class="fas fa-receipt me-2"></i>
                                    Detalles del Pedido #${order.id}
                                </h5>
                            </div>
                            <button type="button" class="btn-close modern-btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="row mb-4">
                                <div class="col-md-6">
                                    <h6><i class="fas fa-info-circle me-2"></i>Información del Pedido</h6>
                                    <p class="mb-1"><strong>Fecha:</strong> ${date.toLocaleDateString()}</p>
                                    <p class="mb-1"><strong>Hora:</strong> ${date.toLocaleTimeString()}</p>
                                    <p class="mb-1"><strong>Estado:</strong> 
                                        <span class="badge bg-primary">${order.estado.toUpperCase()}</span>
                                    </p>
                                    ${order.cliente_nombre ? `<p class="mb-0"><strong>Cliente:</strong> ${order.cliente_nombre}</p>` : ''}
                                </div>
                                <div class="col-md-6">
                                    <h6><i class="fas fa-calculator me-2"></i>Resumen de Costos</h6>
                                    <div class="d-flex justify-content-between mb-2">
                                        <span>Subtotal:</span>
                                        <span>${(total - ivaTotal).toLocaleString()}</span>
                                    </div>
                                    <div class="d-flex justify-content-between mb-2">
                                        <span>IVA:</span>
                                        <span>${ivaTotal.toLocaleString()}</span>
                                    </div>
                                    <hr>
                                    <div class="d-flex justify-content-between">
                                        <strong>Total:</strong>
                                        <strong class="text-success">${total.toLocaleString()}</strong>
                                    </div>
                                </div>
                            </div>
                            <h6><i class="fas fa-box-open me-2"></i>Productos</h6>
                            ${detailsHtml}
                        </div>
                        <div class="modal-footer modern-modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cerrar</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if any
        const existingModal = document.getElementById('orderDetailsModal');
        if (existingModal) existingModal.remove();
        
        // Add new modal to body
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('orderDetailsModal'));
        modal.show();
    }

    // Search functionality
    searchProducts() {
        const searchTerm = document.getElementById('searchInput')?.value.toLowerCase().trim();
        if (!searchTerm) {
            this.displayProducts(this.currentProducts);
            return;
        }
        
        const filteredProducts = this.currentProducts.filter(product => {
            const nameMatch = product.nombre.toLowerCase().includes(searchTerm);
            const descMatch = product.descripcion && product.descripcion.toLowerCase().includes(searchTerm);
            const categoryMatch = product.categoria_nombre && product.categoria_nombre.toLowerCase().includes(searchTerm);
            
            return nameMatch || descMatch || categoryMatch;
        });
        
        this.displayProducts(filteredProducts);
        
        if (filteredProducts.length === 0) {
            this.showNotification(`No se encontraron productos para "${searchTerm}"`, 'info');
        }
    }

    // Admin functionality
    async loadAdminProducts() {
        try {
            this.showLoading(true);
            const response = await fetch(`${this.API_BASE}/products`);
            const data = await response.json();
            
            if (data.products) {
                this.displayAdminProducts(data.products);
            }
        } catch (error) {
            console.error('Error loading admin products:', error);
            this.showNotification('Error al cargar productos', 'danger');
        } finally {
            this.showLoading(false);
        }
    }

    displayAdminProducts(products) {
        const adminProductsList = document.getElementById('adminProductsList');
        if (!adminProductsList) return;
        
        if (products.length === 0) {
            adminProductsList.innerHTML = `
                <div class="alert alert-info text-center">
                    <i class="fas fa-box fa-3x mb-3 text-muted"></i>
                    <h5>No hay productos registrados</h5>
                    <button class="btn btn-primary mt-3" onclick="app.showProductForm()">
                        <i class="fas fa-plus me-2"></i>Crear primer producto
                    </button>
                </div>
            `;
            return;
        }
        
        let html = `
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th><i class="fas fa-hashtag me-1"></i>ID</th>
                            <th><i class="fas fa-tag me-1"></i>Nombre</th>
                            <th><i class="fas fa-list me-1"></i>Categoría</th>
                            <th><i class="fas fa-dollar-sign me-1"></i>Precio</th>
                            <th><i class="fas fa-boxes me-1"></i>Stock</th>
                            <th><i class="fas fa-cog me-1"></i>Acciones</th>
                        </tr>
                    </thead>
                    <tbody>
        `;
        
        products.forEach(product => {
            const price = parseFloat(product.precio_con_iva || 0);
            const stockClass = product.stock === 0 ? 'text-danger' : product.stock < 10 ? 'text-warning' : 'text-success';
            
            html += `
                <tr>
                    <td><span class="badge bg-light text-dark">${product.id}</span></td>
                    <td>
                        <div class="d-flex align-items-center">
                            <img src="${product.foto || 'https://via.placeholder.com/40x40'}" 
                                 class="rounded me-2" width="40" height="40" 
                                 style="object-fit: cover;"
                                 onerror="this.src='https://via.placeholder.com/40x40?text=P'">
                            <div>
                                <div class="fw-bold">${product.nombre}</div>
                                ${product.descripcion ? `<small class="text-muted">${product.descripcion.substring(0, 50)}${product.descripcion.length > 50 ? '...' : ''}</small>` : ''}
                            </div>
                        </div>
                    </td>
                    <td>
                        <span class="badge bg-secondary">${product.categoria_nombre || 'Sin categoría'}</span>
                    </td>
                    <td><strong class="text-success">${price.toLocaleString()}</strong></td>
                    <td><span class="${stockClass} fw-bold">${product.stock}</span></td>
                    <td>
                        <div class="btn-group">
                            <button class="btn btn-sm btn-outline-primary" 
                                    onclick="app.editProduct(${product.id})"
                                    title="Editar producto">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-danger" 
                                    onclick="app.deleteProduct(${product.id})"
                                    title="Eliminar producto">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        });
        
        html += `
                    </tbody>
                </table>
            </div>
        `;
        
        adminProductsList.innerHTML = html;
    }

    showProductForm(product = null) {
        // Load categories first
        this.updateProductCategorySelect();
        
        // Fill form fields
        document.getElementById('productId').value = product ? product.id : '';
        document.getElementById('productName').value = product ? product.nombre : '';
        document.getElementById('productDescription').value = product ? product.descripcion : '';
        document.getElementById('productPrice').value = product ? product.precio_unitario : '';
        document.getElementById('productIva').value = product ? product.iva : 19;
        document.getElementById('productStock').value = product ? product.stock : 0;
        document.getElementById('productCategory').value = product ? product.categoria_id : '';
        document.getElementById('productWeight').value = product ? product.peso : '';
        document.getElementById('productSize').value = product ? product.talla : '';
        document.getElementById('productPhoto').value = product ? product.foto : '';
        
        const modal = new bootstrap.Modal(document.getElementById('productModal'));
        modal.show();
    }

    async editProduct(productId) {
        try {
            const response = await fetch(`${this.API_BASE}/products/${productId}`);
            const data = await response.json();
            
            if (data.product) {
                this.showProductForm(data.product);
            }
        } catch (error) {
            console.error('Error loading product:', error);
            this.showNotification('Error al cargar producto', 'danger');
        }
    }

    async saveProduct() {
        const productId = document.getElementById('productId').value;
        const isEdit = productId !== '';
        
        // Validate required fields
        const name = document.getElementById('productName').value.trim();
        const price = document.getElementById('productPrice').value;
        
        if (!name || !price) {
            this.showNotification('Por favor completa los campos requeridos', 'warning');
            return;
        }
        
        const productData = {
            nombre: name,
            descripcion: document.getElementById('productDescription').value.trim(),
            precio_unitario: parseFloat(price),
            iva: parseFloat(document.getElementById('productIva').value) || 19,
            stock: parseInt(document.getElementById('productStock').value) || 0,
            categoria_id: document.getElementById('productCategory').value || null,
            peso: document.getElementById('productWeight').value ? parseFloat(document.getElementById('productWeight').value) : null,
            talla: document.getElementById('productSize').value.trim() || null,
            foto: document.getElementById('productPhoto').value.trim() || null
        };
        
        const url = isEdit ? `${this.API_BASE}/products/${productId}` : `${this.API_BASE}/products`;
        const method = isEdit ? 'PUT' : 'POST';
        
        try {
            const response = await this.apiRequest(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(productData)
            });
            
            const data = await response.json();
            
            if (data.message || data.product_id) {
                this.showNotification(
                    isEdit ? 'Producto actualizado exitosamente' : 'Producto creado exitosamente', 
                    'success'
                );
                bootstrap.Modal.getInstance(document.getElementById('productModal')).hide();
                await Promise.all([
                    this.loadAdminProducts(),
                    this.loadProducts()
                ]);
            } else {
                this.showNotification(data.error || 'Error al guardar producto', 'danger');
            }
        } catch (error) {
            console.error('Error saving product:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    async deleteProduct(productId) {
        if (!confirm('¿Eliminar este producto? Esta acción no se puede deshacer.')) return;
        
        try {
            const response = await this.apiRequest(`${this.API_BASE}/products/${productId}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.message) {
                this.showNotification('Producto eliminado exitosamente', 'success');
                await Promise.all([
                    this.loadAdminProducts(),
                    this.loadProducts()
                ]);
            } else {
                this.showNotification(data.error || 'Error al eliminar producto', 'danger');
            }
        } catch (error) {
            console.error('Error deleting product:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    updateProductCategorySelect() {
        const select = document.getElementById('productCategory');
        if (!select) return;
        
        let html = '<option value="">Seleccionar categoría</option>';
        
        this.currentCategories.forEach(category => {
            html += `<option value="${category.id}">${category.nombre}</option>`;
        });
        
        select.innerHTML = html;
    }

    // Category admin functions
    async loadAdminCategories() {
        try {
            this.showLoading(true);
            const response = await fetch(`${this.API_BASE}/categories`);
            const data = await response.json();
            
            if (data.categories) {
                this.displayAdminCategories(data.categories);
            }
        } catch (error) {
            console.error('Error loading admin categories:', error);
            this.showNotification('Error al cargar categorías', 'danger');
        } finally {
            this.showLoading(false);
        }
    }

    displayAdminCategories(categories) {
        const adminCategoriesList = document.getElementById('adminCategoriesList');
        if (!adminCategoriesList) return;
        
        if (categories.length === 0) {
            adminCategoriesList.innerHTML = `
                <div class="alert alert-info text-center">
                    <i class="fas fa-tags fa-3x mb-3 text-muted"></i>
                    <h5>No hay categorías registradas</h5>
                    <button class="btn btn-primary mt-3" onclick="app.showCategoryForm()">
                        <i class="fas fa-plus me-2"></i>Crear primera categoría
                    </button>
                </div>
            `;
            return;
        }
        
        let html = `
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th><i class="fas fa-hashtag me-1"></i>ID</th>
                            <th><i class="fas fa-tag me-1"></i>Nombre</th>
                            <th><i class="fas fa-align-left me-1"></i>Descripción</th>
                            <th><i class="fas fa-calendar me-1"></i>Fecha Creación</th>
                            <th><i class="fas fa-cog me-1"></i>Acciones</th>
                        </tr>
                    </thead>
                    <tbody>
        `;
        
        categories.forEach(category => {
            const date = new Date(category.fecha_creacion);
            
            html += `
                <tr>
                    <td><span class="badge bg-light text-dark">${category.id}</span></td>
                    <td>
                        <div class="fw-bold">${category.nombre}</div>
                    </td>
                    <td>
                        <span class="text-muted">${category.descripcion || '-'}</span>
                    </td>
                    <td>
                        <small class="text-muted">
                            <i class="fas fa-calendar-alt me-1"></i>
                            ${date.toLocaleDateString()}
                        </small>
                    </td>
                    <td>
                        <div class="btn-group">
                            <button class="btn btn-sm btn-outline-primary" 
                                    onclick="app.editCategory(${category.id})"
                                    title="Editar categoría">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-danger" 
                                    onclick="app.deleteCategory(${category.id})"
                                    title="Eliminar categoría">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        });
        
        html += `
                    </tbody>
                </table>
            </div>
        `;
        
        adminCategoriesList.innerHTML = html;
    }

    showCategoryForm(category = null) {
        document.getElementById('categoryId').value = category ? category.id : '';
        document.getElementById('categoryName').value = category ? category.nombre : '';
        document.getElementById('categoryDescription').value = category ? category.descripcion : '';
        
        const modal = new bootstrap.Modal(document.getElementById('categoryModal'));
        modal.show();
    }

    editCategory(categoryId) {
        const category = this.currentCategories.find(c => c.id === categoryId);
        if (category) {
            this.showCategoryForm(category);
        }
    }

    async saveCategory() {
        const categoryId = document.getElementById('categoryId').value;
        const isEdit = categoryId !== '';
        
        // Validate required fields
        const name = document.getElementById('categoryName').value.trim();
        
        if (!name) {
            this.showNotification('Por favor ingresa el nombre de la categoría', 'warning');
            return;
        }
        
        const categoryData = {
            nombre: name,
            descripcion: document.getElementById('categoryDescription').value.trim()
        };
        
        const url = isEdit ? `${this.API_BASE}/categories/${categoryId}` : `${this.API_BASE}/categories`;
        const method = isEdit ? 'PUT' : 'POST';
        
        try {
            const response = await this.apiRequest(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(categoryData)
            });
            
            const data = await response.json();
            
            if (data.message || data.category_id) {
                this.showNotification(
                    isEdit ? 'Categoría actualizada exitosamente' : 'Categoría creada exitosamente', 
                    'success'
                );
                bootstrap.Modal.getInstance(document.getElementById('categoryModal')).hide();
                await Promise.all([
                    this.loadAdminCategories(),
                    this.loadCategories()
                ]);
            } else {
                this.showNotification(data.error || 'Error al guardar categoría', 'danger');
            }
        } catch (error) {
            console.error('Error saving category:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    async deleteCategory(categoryId) {
        if (!confirm('¿Eliminar esta categoría? Los productos de esta categoría quedarán sin categoría.')) return;
        
        try {
            const response = await this.apiRequest(`${this.API_BASE}/categories/${categoryId}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.message) {
                this.showNotification('Categoría eliminada exitosamente', 'success');
                await Promise.all([
                    this.loadAdminCategories(),
                    this.loadCategories()
                ]);
            } else {
                this.showNotification(data.error || 'Error al eliminar categoría', 'danger');
            }
        } catch (error) {
            console.error('Error deleting category:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }

    // Admin orders
    async loadAdminOrders() {
        try {
            this.showLoading(true);
            const response = await this.apiRequest(`${this.API_BASE}/orders`);
            const data = await response.json();
            
            if (data.orders) {
                this.displayAdminOrders(data.orders);
            }
        } catch (error) {
            console.error('Error loading admin orders:', error);
            this.showNotification('Error al cargar pedidos', 'danger');
        } finally {
            this.showLoading(false);
        }
    }

    displayAdminOrders(orders) {
        const adminOrdersList = document.getElementById('adminOrdersList');
        if (!adminOrdersList) return;
        
        if (orders.length === 0) {
            adminOrdersList.innerHTML = `
                <div class="alert alert-info text-center">
                    <i class="fas fa-clipboard-list fa-3x mb-3 text-muted"></i>
                    <h5>No hay pedidos registrados</h5>
                    <p class="mb-0">Los pedidos aparecerán aquí cuando los clientes realicen compras.</p>
                </div>
            `;
            return;
        }
        
        const statusConfig = {
            'pendiente': { class: 'warning', icon: 'fa-clock' },
            'confirmado': { class: 'info', icon: 'fa-check' },
            'enviado': { class: 'primary', icon: 'fa-truck' },
            'entregado': { class: 'success', icon: 'fa-check-circle' },
            'cancelado': { class: 'danger', icon: 'fa-times-circle' }
        };
        
        let html = `
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th><i class="fas fa-hashtag me-1"></i>ID</th>
                            <th><i class="fas fa-user me-1"></i>Cliente</th>
                            <th><i class="fas fa-dollar-sign me-1"></i>Total</th>
                            <th><i class="fas fa-info-circle me-1"></i>Estado</th>
                            <th><i class="fas fa-calendar me-1"></i>Fecha</th>
                            <th><i class="fas fa-cog me-1"></i>Acciones</th>
                        </tr>
                    </thead>
                    <tbody>
        `;
        
        orders.forEach(order => {
            const status = statusConfig[order.estado] || { class: 'secondary', icon: 'fa-question' };
            const total = parseFloat(order.total);
            const date = new Date(order.fecha_pedido);
            
            html += `
                <tr>
                    <td><span class="badge bg-light text-dark">${order.id}</span></td>
                    <td>
                        <div class="d-flex align-items-center">
                            <div class="user-avatar-sm me-2">
                                <i class="fas fa-user"></i>
                            </div>
                            <span>${order.cliente_nombre || 'N/A'}</span>
                        </div>
                    </td>
                    <td><strong class="text-success">${total.toLocaleString()}</strong></td>
                    <td>
                        <span class="badge bg-${status.class} d-flex align-items-center" style="width: fit-content;">
                            <i class="fas ${status.icon} me-1"></i>
                            ${order.estado.toUpperCase()}
                        </span>
                    </td>
                    <td>
                        <small class="text-muted">
                            <div><i class="fas fa-calendar-alt me-1"></i>${date.toLocaleDateString()}</div>
                            <div><i class="fas fa-clock me-1"></i>${date.toLocaleTimeString()}</div>
                        </small>
                    </td>
                    <td>
                        <div class="btn-group">
                            <button class="btn btn-sm btn-outline-primary" 
                                    onclick="app.viewOrderDetails(${order.id})"
                                    title="Ver detalles">
                                <i class="fas fa-eye"></i>
                            </button>
                            <div class="btn-group">
                                <button class="btn btn-sm btn-outline-secondary dropdown-toggle" 
                                        data-bs-toggle="dropdown" title="Cambiar estado">
                                    <i class="fas fa-edit"></i>
                                </button>
                                <ul class="dropdown-menu">
                                    <li><a class="dropdown-item" href="#" onclick="app.updateOrderStatus(${order.id}, 'pendiente')">
                                        <i class="fas fa-clock me-2 text-warning"></i>Pendiente
                                    </a></li>
                                    <li><a class="dropdown-item" href="#" onclick="app.updateOrderStatus(${order.id}, 'confirmado')">
                                        <i class="fas fa-check me-2 text-info"></i>Confirmado
                                    </a></li>
                                    <li><a class="dropdown-item" href="#" onclick="app.updateOrderStatus(${order.id}, 'enviado')">
                                        <i class="fas fa-truck me-2 text-primary"></i>Enviado
                                    </a></li>
                                    <li><a class="dropdown-item" href="#" onclick="app.updateOrderStatus(${order.id}, 'entregado')">
                                        <i class="fas fa-check-circle me-2 text-success"></i>Entregado
                                    </a></li>
                                    <li><hr class="dropdown-divider"></li>
                                    <li><a class="dropdown-item text-danger" href="#" onclick="app.updateOrderStatus(${order.id}, 'cancelado')">
                                        <i class="fas fa-times-circle me-2"></i>Cancelado
                                    </a></li>
                                </ul>
                            </div>
                        </div>
                    </td>
                </tr>
            `;
        });
        
        html += `
                    </tbody>
                </table>
            </div>
        `;
        
        adminOrdersList.innerHTML = html;
    }

    async updateOrderStatus(orderId, newStatus) {
        const statusNames = {
            'pendiente': 'PENDIENTE',
            'confirmado': 'CONFIRMADO',
            'enviado': 'ENVIADO',
            'entregado': 'ENTREGADO',
            'cancelado': 'CANCELADO'
        };
        
        if (!confirm(`¿Cambiar estado del pedido a "${statusNames[newStatus]}"?`)) return;
        
        try {
            const response = await this.apiRequest(`${this.API_BASE}/orders/${orderId}/status`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ estado: newStatus })
            });
            
            const data = await response.json();
            
            if (data.message) {
                this.showNotification(`Estado actualizado a ${statusNames[newStatus]}`, 'success');
                await this.loadAdminOrders();
            } else {
                this.showNotification(data.error || 'Error al actualizar estado', 'danger');
            }
        } catch (error) {
            console.error('Error updating order status:', error);
            this.showNotification('Error de conexión', 'danger');
        }
    }
}

// Global functions for backward compatibility
let app;

function login(event) {
    app.login(event);
}

function logout() {
    app.logout();
}

function showHome() {
    app.showHome();
}

function showCart() {
    app.showCart();
}

function showOrders() {
    app.showOrders();
}

function showAdminProducts() {
    app.showAdminProducts();
}

function showAdminCategories() {
    app.showAdminCategories();
}

function showAdminOrders() {
    app.showAdminOrders();
}

function filterByCategory(categoryId) {
    app.filterByCategory(categoryId);
}

function changeQuantity(productId, change) {
    app.changeQuantity(productId, change);
}

function addToCart(productId) {
    app.addToCart(productId);
}

function updateCartQuantity(itemId, newQuantity) {
    app.updateCartQuantity(itemId, newQuantity);
}

function removeFromCart(itemId) {
    app.removeFromCart(itemId);
}

function clearCart() {
    app.clearCart();
}

function createOrder() {
    app.createOrder();
}

function viewOrderDetails(orderId) {
    app.viewOrderDetails(orderId);
}

function searchProducts() {
    app.searchProducts();
}

function showProductForm(product = null) {
    app.showProductForm(product);
}

function editProduct(productId) {
    app.editProduct(productId);
}

function saveProduct() {
    app.saveProduct();
}

function deleteProduct(productId) {
    app.deleteProduct(productId);
}

function showCategoryForm(category = null) {
    app.showCategoryForm(category);
}

function editCategory(categoryId) {
    app.editCategory(categoryId);
}

function saveCategory() {
    app.saveCategory();
}

function deleteCategory(categoryId) {
    app.deleteCategory(categoryId);
}

function updateOrderStatus(orderId, newStatus) {
    app.updateOrderStatus(orderId, newStatus);
}

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    app = new ECommerceApp();
});

// Add custom animations CSS
const customAnimations = `
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(100%);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideOutRight {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100%);
        }
    }
    
    @keyframes bounce {
        0%, 20%, 53%, 80%, 100% {
            transform: translate3d(0, 0, 0);
        }
        40%, 43% {
            transform: translate3d(0, -8px, 0);
        }
        70% {
            transform: translate3d(0, -4px, 0);
        }
        90% {
            transform: translate3d(0, -2px, 0);
        }
    }
    
    .user-avatar-sm {
        width: 24px;
        height: 24px;
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 0.7rem;
    }
`;

// Inject custom animations
const styleSheet = document.createElement('style');
styleSheet.textContent = customAnimations;
document.head.appendChild(styleSheet);