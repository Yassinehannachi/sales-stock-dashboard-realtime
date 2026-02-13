/* ═══════════════════════════════════════════════════════════
   main.js — StockPulse All-in-One Dashboard
   Handles: navigation, API calls, charts, forms, WebSocket
   ═══════════════════════════════════════════════════════════ */

(() => {
    'use strict';

    // ── API base URL ──
    const API = window.location.origin;

    // ── DOM cache ──
    const $ = (sel, root = document) => root.querySelector(sel);
    const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

    const sidebar   = $('#sidebar');
    const overlay   = $('#sidebar-overlay');
    const menuBtn   = $('#menu-toggle');
    const pageTitle = $('#page-title');
    const pageSub   = $('#page-subtitle');
    const liveBadge = $('#live-badge');
    const wsStatus  = $('#ws-status');

    // ── Page definitions ──
    const pageMeta = {
        dashboard: { title: 'Dashboard',          subtitle: 'Real-time sales & stock intelligence' },
        stock:     { title: 'Stock Management',    subtitle: 'Add, update & monitor inventory' },
        sales:     { title: 'Sales Management',    subtitle: 'Record transactions & view history' }
    };

    // ── Chart instances ──
    let salesChart = null;
    let stockChart = null;

    // ── Shared color palette for products ──
    const COLORS = ['#636AFF','#10B981','#F59E0B','#EF4444','#8B5CF6','#06B6D4','#f472b6','#a3e635'];

    // ════════════════════════════════════════════
    //  NAVIGATION
    // ════════════════════════════════════════════

    function switchPage(pageName) {
        // Update nav items
        $$('.nav-item').forEach(n => n.classList.toggle('active', n.dataset.page === pageName));

        // Toggle page sections
        $$('.page').forEach(p => {
            p.classList.toggle('hidden', p.id !== `page-${pageName}`);
        });

        // Update topbar
        const meta = pageMeta[pageName];
        if (meta) {
            pageTitle.textContent = meta.title;
            pageSub.textContent = meta.subtitle;
        }

        // Close mobile sidebar
        sidebar.classList.remove('open');
        overlay.classList.remove('active');

        // Refresh data for the page
        if (pageName === 'dashboard') loadDashboard();
        if (pageName === 'stock')     loadStock();
        if (pageName === 'sales')     loadSales();
    }

    $$('.nav-item').forEach(item => {
        item.addEventListener('click', e => {
            e.preventDefault();
            switchPage(item.dataset.page);
        });
    });

    // Mobile menu
    menuBtn.addEventListener('click', () => {
        sidebar.classList.toggle('open');
        overlay.classList.toggle('active');
    });
    overlay.addEventListener('click', () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('active');
    });

    // ════════════════════════════════════════════
    //  UTILITIES
    // ════════════════════════════════════════════

    function fmt$(n) {
        return '$' + Number(n || 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }

    function fmtDate(d) {
        if (!d) return '—';
        const dt = new Date(d);
        return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
             + ' ' + dt.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    }

    function productColor(index) { return COLORS[index % COLORS.length]; }

    function animateCounter(el, target, prefix = '', suffix = '') {
        const duration = 600;
        const start = performance.now();
        const from = parseFloat(el.textContent.replace(/[^0-9.\-]/g, '')) || 0;
        const isFloat = !Number.isInteger(target);

        function tick(now) {
            const progress = Math.min((now - start) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
            const current = from + (target - from) * eased;
            el.textContent = prefix + (isFloat ? current.toFixed(2) : Math.round(current).toLocaleString()) + suffix;
            if (progress < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
    }

    function showMsg(containerId, text, type = 'success') {
        const el = document.getElementById(containerId);
        el.className = `form-msg ${type}`;
        el.textContent = text;
        setTimeout(() => { el.className = 'form-msg'; el.textContent = ''; }, 4000);
    }

    async function api(path, options = {}) {
        try {
            const res = await fetch(API + path, {
                headers: { 'Content-Type': 'application/json' },
                ...options
            });
            return await res.json();
        } catch (err) {
            console.error('API error:', err);
            return null;
        }
    }

    // ════════════════════════════════════════════
    //  DASHBOARD PAGE
    // ════════════════════════════════════════════

    async function loadDashboard() {
        const [kpi, sales, stock] = await Promise.all([
            api('/api/kpi'),
            api('/api/sales'),
            api('/api/stock')
        ]);

        if (kpi) renderKPIs(kpi);
        if (sales) renderRecentSales(sales);
        if (stock && sales) renderCharts(stock, sales);
        if (kpi) renderAlerts(kpi.low_stock_products || []);
    }

    function renderKPIs(kpi) {
        animateCounter($('#kpi-revenue'), kpi.total_revenue || 0, '$');
        animateCounter($('#kpi-sales-count'), kpi.total_sales_count || 0);

        const topEl = $('#kpi-top-product');
        topEl.textContent = kpi.top_selling_product || '—';

        const lowCount = (kpi.low_stock_products || []).length;
        animateCounter($('#kpi-low-stock-count'), lowCount);
    }

    function renderAlerts(lowStockProducts) {
        const container = $('#low-stock-alerts');
        if (!lowStockProducts.length) {
            container.innerHTML = '<div class="all-good"><i class="ph-fill ph-check-circle"></i> All products sufficiently stocked</div>';
            return;
        }
        container.innerHTML = lowStockProducts.map(p => `
            <div class="alert-item">
                <div class="alert-product"><i class="ph-fill ph-warning-circle"></i> ${p.product_name}</div>
                <span class="alert-qty">${p.quantity} left</span>
            </div>`).join('');
    }

    function renderRecentSales(sales) {
        const tbody = $('#sales-table-body');
        if (!sales.length) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-cell">No sales recorded yet</td></tr>';
            return;
        }
        const recent = sales.slice(0, 10);
        tbody.innerHTML = recent.map((s, i) => {
            const total = (s.quantity * s.unit_price).toFixed(2);
            return `<tr>
                <td class="td-product"><span class="product-pill"><span class="product-dot" style="background:${productColor(i)}"></span>${s.product_name}</span></td>
                <td>${s.quantity}</td>
                <td>${fmt$(s.unit_price)}</td>
                <td class="td-total">${fmt$(total)}</td>
                <td>${fmtDate(s.sale_date)}</td>
            </tr>`;
        }).join('');
    }

    // ── Charts ──
    function renderCharts(stock, sales) {
        renderSalesChart(sales);
        renderStockChart(stock);
    }

    function chartDefaults() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1b1e2b',
                    titleColor: '#fff',
                    bodyColor: '#a0a4b8',
                    borderColor: 'rgba(255,255,255,.08)',
                    borderWidth: 1,
                    cornerRadius: 8,
                    padding: 10,
                    displayColors: false
                }
            },
            scales: {
                x: {
                    ticks: { color: '#9398ab', font: { size: 11 } },
                    grid:  { display: false },
                    border:{ display: false }
                },
                y: {
                    ticks: { color: '#9398ab', font: { size: 11 } },
                    grid:  { color: 'rgba(0,0,0,.04)' },
                    border:{ display: false },
                    beginAtZero: true
                }
            }
        };
    }

    function renderSalesChart(sales) {
        // Aggregate revenue by product
        const revenueMap = {};
        sales.forEach(s => {
            revenueMap[s.product_name] = (revenueMap[s.product_name] || 0) + s.quantity * s.unit_price;
        });
        const labels = Object.keys(revenueMap);
        const data = Object.values(revenueMap);
        const colors = labels.map((_, i) => productColor(i));

        const ctx = document.getElementById('salesChart').getContext('2d');
        if (salesChart) salesChart.destroy();

        salesChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels,
                datasets: [{
                    label: 'Revenue',
                    data,
                    backgroundColor: colors.map(c => c + '22'),
                    borderColor: colors,
                    borderWidth: 2,
                    borderRadius: 8,
                    borderSkipped: false,
                    maxBarThickness: 48
                }]
            },
            options: {
                ...chartDefaults(),
                plugins: {
                    ...chartDefaults().plugins,
                    tooltip: {
                        ...chartDefaults().plugins.tooltip,
                        callbacks: { label: ctx => ' ' + fmt$(ctx.parsed.y) }
                    }
                }
            }
        });
    }

    function renderStockChart(stock) {
        const labels = stock.map(s => s.product_name);
        const data = stock.map(s => s.quantity);
        const colors = labels.map((_, i) => productColor(i));

        const ctx = document.getElementById('stockChart').getContext('2d');
        if (stockChart) stockChart.destroy();

        stockChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels,
                datasets: [{
                    label: 'Quantity',
                    data,
                    backgroundColor: colors.map(c => c + '22'),
                    borderColor: colors,
                    borderWidth: 2,
                    borderRadius: 8,
                    borderSkipped: false,
                    maxBarThickness: 48
                }]
            },
            options: chartDefaults()
        });
    }

    // ════════════════════════════════════════════
    //  STOCK MANAGEMENT PAGE
    // ════════════════════════════════════════════

    async function loadStock() {
        const stock = await api('/api/stock');
        if (!stock) return;
        renderStockTable(stock);
        populateStockDropdown(stock);
    }

    function renderStockTable(stock) {
        const tbody = $('#stock-table-body');
        if (!stock.length) {
            tbody.innerHTML = '<tr><td colspan="4" class="empty-cell">No products in inventory</td></tr>';
            return;
        }
        tbody.innerHTML = stock.map((s, i) => {
            let badge = 'ok', label = 'In Stock';
            if (s.quantity <= 0)       { badge = 'critical'; label = 'Out of Stock'; }
            else if (s.quantity <= 5)  { badge = 'critical'; label = 'Critical'; }
            else if (s.quantity <= 15) { badge = 'low'; label = 'Low'; }
            return `<tr>
                <td>${s.id}</td>
                <td class="td-product"><span class="product-pill"><span class="product-dot" style="background:${productColor(i)}"></span>${s.product_name}</span></td>
                <td>${s.quantity}</td>
                <td><span class="status-badge ${badge}">${label}</span></td>
            </tr>`;
        }).join('');
    }

    function populateStockDropdown(stock) {
        // Populate update stock dropdown
        const updateSelect = $('#stock-update-select');
        const currentVal = updateSelect.value;
        updateSelect.innerHTML = '<option value="">-- Choose a product --</option>' +
            stock.map(s => `<option value="${s.id}">${s.product_name} (qty: ${s.quantity})</option>`).join('');
        if (currentVal) updateSelect.value = currentVal;

        // Populate sale product dropdown
        const saleSelect = $('#sale-product');
        if (saleSelect) {
            const saleVal = saleSelect.value;
            saleSelect.innerHTML = '<option value="">-- Choose a product --</option>' +
                stock.filter(s => s.quantity > 0)
                     .map(s => `<option value="${s.product_name}">${s.product_name} (${s.quantity} avail.)</option>`).join('');
            if (saleVal) saleSelect.value = saleVal;
        }
    }

    // ── Add Stock Form ──
    $('#form-add-stock').addEventListener('submit', async e => {
        e.preventDefault();
        const name = $('#stock-product-name').value.trim();
        const qty = parseInt($('#stock-quantity').value, 10);
        if (!name || !qty) return;

        const res = await api('/api/stock/add', {
            method: 'POST',
            body: JSON.stringify({ product_name: name, quantity: qty })
        });

        if (res && res.stock) {
            showMsg('stock-add-msg', `✓ "${name}" added/updated — ${res.stock.quantity} units`, 'success');
            $('#form-add-stock').reset();
            loadStock();
        } else {
            showMsg('stock-add-msg', res?.error || 'Failed to add stock', 'error');
        }
    });

    // ── Update Stock Form ──
    $('#form-update-stock').addEventListener('submit', async e => {
        e.preventDefault();
        const id = $('#stock-update-select').value;
        const qty = parseInt($('#stock-update-qty').value, 10);
        if (!id) return;

        const res = await api(`/api/stock/update/${id}`, {
            method: 'PUT',
            body: JSON.stringify({ quantity: qty })
        });

        if (res && res.stock) {
            showMsg('stock-update-msg', `✓ Stock updated — ${res.stock.product_name}: ${res.stock.quantity} units`, 'success');
            $('#form-update-stock').reset();
            loadStock();
        } else {
            showMsg('stock-update-msg', res?.error || 'Failed to update', 'error');
        }
    });

    // ════════════════════════════════════════════
    //  SALES MANAGEMENT PAGE
    // ════════════════════════════════════════════

    async function loadSales() {
        const [sales, kpi, stock] = await Promise.all([
            api('/api/sales'),
            api('/api/kpi'),
            api('/api/stock')
        ]);

        if (kpi) renderSaleStats(kpi);
        if (sales) renderAllSalesTable(sales);
        if (stock) populateStockDropdown(stock);
    }

    function renderSaleStats(kpi) {
        $('#stat-revenue').textContent = fmt$(kpi.total_revenue);
        $('#stat-count').textContent = kpi.total_sales_count || 0;
        $('#stat-top').textContent = kpi.top_selling_product || '—';
    }

    function renderAllSalesTable(sales) {
        const tbody = $('#all-sales-table-body');
        if (!sales.length) {
            tbody.innerHTML = '<tr><td colspan="6" class="empty-cell">No sales recorded yet</td></tr>';
            return;
        }
        tbody.innerHTML = sales.map((s, i) => {
            const total = (s.quantity * s.unit_price).toFixed(2);
            return `<tr>
                <td>${s.id}</td>
                <td class="td-product"><span class="product-pill"><span class="product-dot" style="background:${productColor(i % COLORS.length)}"></span>${s.product_name}</span></td>
                <td>${s.quantity}</td>
                <td>${fmt$(s.unit_price)}</td>
                <td class="td-total">${fmt$(total)}</td>
                <td>${fmtDate(s.sale_date)}</td>
            </tr>`;
        }).join('');
    }

    // ── Add Sale Form ──
    $('#form-add-sale').addEventListener('submit', async e => {
        e.preventDefault();
        const product = $('#sale-product').value;
        const qty = parseInt($('#sale-quantity').value, 10);
        const price = parseFloat($('#sale-price').value);
        if (!product || !qty || !price) return;

        const res = await api('/api/sales/add', {
            method: 'POST',
            body: JSON.stringify({ product_name: product, quantity: qty, unit_price: price })
        });

        if (res && res.sale) {
            const total = (res.sale.quantity * res.sale.unit_price).toFixed(2);
            showMsg('sale-add-msg', `✓ Sale recorded — ${res.sale.product_name} x${res.sale.quantity} = $${total}`, 'success');
            $('#form-add-sale').reset();
            loadSales();
        } else {
            showMsg('sale-add-msg', res?.error || 'Failed to record sale', 'error');
        }
    });

    // ════════════════════════════════════════════
    //  WEBSOCKET — Real-time updates
    // ════════════════════════════════════════════

    function initSocket() {
        const socket = io(API, { transports: ['websocket', 'polling'] });

        socket.on('connect', () => {
            wsStatus.className = 'ws-indicator live';
            $('.ws-label', wsStatus).textContent = 'Connected';
            liveBadge.classList.add('active');
        });

        socket.on('disconnect', () => {
            wsStatus.className = 'ws-indicator offline';
            $('.ws-label', wsStatus).textContent = 'Disconnected';
            liveBadge.classList.remove('active');
        });

        // A new sale was recorded
        socket.on('sale_added', data => {
            console.log('[WS] sale_added', data);
            refreshCurrentPage();
            flashCards();
        });

        // Stock was updated
        socket.on('stock_updated', data => {
            console.log('[WS] stock_updated', data);
            refreshCurrentPage();
            flashCards();
        });

        // KPI refresh (on connect)
        socket.on('kpi_refresh', data => {
            console.log('[WS] kpi_refresh', data);
            if (data) renderKPIs(data);
        });
    }

    function refreshCurrentPage() {
        const activePage = $$('.nav-item.active')[0]?.dataset.page || 'dashboard';
        if (activePage === 'dashboard') loadDashboard();
        if (activePage === 'stock')     loadStock();
        if (activePage === 'sales')     loadSales();
    }

    function flashCards() {
        $$('.kpi-inner, .card').forEach(el => {
            el.classList.add('flash');
            setTimeout(() => el.classList.remove('flash'), 800);
        });
    }

    // ════════════════════════════════════════════
    //  INIT
    // ════════════════════════════════════════════

    loadDashboard();
    loadStock();   // pre-populate dropdowns
    initSocket();

})();
