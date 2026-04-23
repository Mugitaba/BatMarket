document.addEventListener('DOMContentLoaded', function() {
    const storeNameDict = {
        'shufersal': 'שופרסל',
        'carfur': 'קרפור',
        'wolt': 'וולט מרקט',
        'victory': 'ויקטורי'
    };

    const searchForm = document.querySelector(".js-search-box").closest('form') || document.querySelector('form');
    let CurrentlyDisplayedOptions = [];
    const loadSpinner = document.querySelector('.js-loading-image');
    let shoppingList = JSON.parse(localStorage.getItem('shoppingList')) || [];

    // Update UI with loaded shopping list
    updateShoppingListDisplay();
    updateTotalPrice();

    // Search input event listeners
    const searchBox = document.querySelector(".js-search-box");
    searchBox.addEventListener("input", function(event) {
        const nameValue = event.target.value;
        if (nameValue.length > 2) {
            getListOfProducts(nameValue);
        }
    });

    searchBox.addEventListener("keydown", function(event) {
        if (event.key === 'Enter') {
            event.preventDefault();
            runSearch();
        }
    });

    // Form submission
    searchForm.addEventListener("submit", function(event) {
        event.preventDefault();
        runSearch();
    });

    // Event delegation for all interactive elements
    document.addEventListener('click', function(event) {
        const target = event.target.closest('.js-add-to-cart, .js-remove-from-cart, .js-view-shopping-list, .js-view-optimal-cart, .js-submit-search-button');
        if (!target) return;

        if (target.classList.contains('js-add-to-cart')) {
            handleAddToCart(target);
        } else if (target.classList.contains('js-remove-from-cart')) {
            handleRemoveFromCart(target);
        } else if (target.classList.contains('js-view-shopping-list')) {
            window.location.href = '/list-prices';
        } else if (target.classList.contains('js-view-optimal-cart')) {
            window.location.href = '/optimal-cart';
        } else if (target.classList.contains('js-submit-search-button')) {
            runSearch();
        }
    });

    async function getListOfProducts(queryValue) {
        const query = queryValue || searchBox.value;
        const res = await fetch(`/name-search?q=${encodeURIComponent(query)}`);
        const data = await res.json();
        const productSuggestions = document.querySelector('.js-possible-products');
        productSuggestions.innerHTML = "";
        CurrentlyDisplayedOptions = [];

        for (const [productName, barcode] of Object.entries(data)) {
            const option = document.createElement('option');
            option.value = productName;
            productSuggestions.appendChild(option);
            CurrentlyDisplayedOptions.push(productName);
        }
    }

    function updateShoppingListIcons() {
        document.querySelectorAll('.js-items-qty').forEach((tableItem) => {
            const productId = tableItem.dataset.productId;
            const item = shoppingList.find(item => item.barCode === productId);
            tableItem.textContent = item ? item.qty : '0';
        });
    }

    function updateShoppingListDisplay() {
        const sidebarList = document.getElementById('shopping-list');
        if (!sidebarList) return;

        // Clear existing items except the empty message
        const existingItems = sidebarList.querySelectorAll('.shopping-item');
        existingItems.forEach(item => item.remove());

        if (shoppingList.length === 0) {
            const emptyMessage = sidebarList.querySelector('.text-muted');
            if (emptyMessage) emptyMessage.style.display = 'block';
            return;
        }

        const emptyMessage = sidebarList.querySelector('.text-muted');
        if (emptyMessage) emptyMessage.style.display = 'none';

        const fragment = document.createDocumentFragment();
        shoppingList.forEach((itemInList, index) => {
            const li = document.createElement('li');
            li.className = 'list-group-item shopping-item d-flex justify-content-between align-items-center';
            li.innerHTML = `
                <div class="flex-grow-1">
                    <strong>${itemInList.itemName.split(' ', 3).join(' ')}</strong>
                    <br>
                    <small class="text-muted">כמות: ${itemInList.qty}</small>
                </div>
                <button class="btn btn-sm btn-outline-danger js-remove-from-cart"
                        data-index="${index}"
                        title="הסר מהרשימה">
                    <i class="fas fa-trash"></i>
                </button>
            `;
            fragment.appendChild(li);
        });
        sidebarList.appendChild(fragment);
        updateTotalPrice();
    }

    function updateTotalPrice() {
        const totalElement = document.getElementById('total-price');
        if (!totalElement) return;

        // This is a simplified calculation - in a real app you'd fetch current prices
        const estimatedTotal = shoppingList.length * 10; // Placeholder
        totalElement.textContent = `₪${estimatedTotal.toFixed(2)}`;
    }

    function handleAddToCart(btn) {
        const barcodeValue = btn.dataset.productCode;
        const productName = btn.dataset.productName;

        const existingItem = shoppingList.find(item => item.barCode === barcodeValue);

        if (existingItem) {
            existingItem.qty += 1;
        } else {
            shoppingList.push({
                barCode: barcodeValue,
                itemName: productName,
                qty: 1
            });
        }

        localStorage.setItem('shoppingList', JSON.stringify(shoppingList));
        updateShoppingListDisplay();
        updateShoppingListIcons();
    }

    function handleRemoveFromCart(btn) {
        const barcodeValue = btn.dataset.productCode;

        const existingItem = shoppingList.find(item => item.barCode === barcodeValue);

        if (existingItem) {
            if (existingItem.qty > 1) {
                existingItem.qty -= 1;
            } else {
                shoppingList = shoppingList.filter(item => item.barCode !== barcodeValue);
            }
        }

        localStorage.setItem('shoppingList', JSON.stringify(shoppingList));
        updateShoppingListDisplay();
        updateShoppingListIcons();
    }

    function runSearch(queryValue) {
        if (loadSpinner) {
            loadSpinner.classList.remove('d-none');
        }
        makeRunSearch(queryValue);
    }

    async function makeRunSearch(queryValue) {
        const query = queryValue || searchBox.value;
        try {
            const res = await fetch(`/search?q=${encodeURIComponent(query)}`);
            const data = await res.json();
            const tableBody = document.querySelector('.js-prices-table tbody');

            const fragment = document.createDocumentFragment();

            data.forEach((product) => {
                const productCode = product.productCode;
                const productName = product.productName;
                const lowPrice = product.lowPrice;
                const highPrice = product.highPrice;
                const lowDiscount = product.lowDiscount;
                const highDiscount = product.highDiscount;
                let itemUnit = product.itemUnit;
                let unitPrice = product.unitPrice;

                if (unitPrice == null || itemUnit == null || unitPrice === 0) {
                    unitPrice = 0;
                    itemUnit = 'יחידה';
                }

                if (productName) {
                    const tr = document.createElement('tr');
                    tr.className = 'fade-in';

                    // Check if item is in shopping list
                    const inList = shoppingList.find(item => item.barCode === productCode);
                    const quantity = inList ? inList.qty : 0;

                    tr.innerHTML = `
                        <td>
                            <div class="d-flex gap-2">
                                <button class="btn btn-warning btn-sm js-add-to-cart"
                                        data-product-code="${productCode}"
                                        data-product-name="${productName}"
                                        title="הוסף לרשימה">
                                    <i class="fas fa-cart-plus"></i>
                                </button>
                                ${quantity > 0 ? `
                                    <button class="btn btn-outline-light btn-sm js-remove-from-cart"
                                            data-product-code="${productCode}"
                                            title="הסר מהרשימה">
                                        <i class="fas fa-minus"></i>
                                    </button>
                                    <span class="badge bg-primary">${quantity}</span>
                                ` : ''}
                            </div>
                        </td>
                        <td>
                            <span class="price-low fw-bold">₪${lowDiscount || lowPrice}</span>
                            ${lowDiscount ? `<br><small class="text-muted">הנחה</small>` : ''}
                        </td>
                        <td>
                            <span class="price-high">₪${highPrice}</span>
                            ${highDiscount ? `<br><small class="text-muted">₪${highDiscount} הנחה</small>` : ''}
                        </td>
                        <td>
                            <div>
                                <strong>${productName}</strong>
                                <br>
                                <small class="text-muted">קוד: ${productCode}</small>
                                ${unitPrice > 0 ? `<br><small class="text-info">₪${unitPrice.toFixed(2)} ל${itemUnit}</small>` : ''}
                            </div>
                        </td>
                    `;
                    fragment.appendChild(tr);
                }
            });

            tableBody.innerHTML = '';
            tableBody.appendChild(fragment);

            // Show success message
            showToast('החיפוש הושלם בהצלחה!', 'success');

        } catch (error) {
            console.error('Search error:', error);
            showToast('שגיאה בחיפוש. אנא נסה שוב.', 'error');
        } finally {
            if (loadSpinner) {
                loadSpinner.classList.add('d-none');
            }
        }
    }
                    <td>
                        <div class="add-remove-item">
                            <button class="js-remove-from-cart add-to-cart-button" data-product-code="${productCode}" data-product-name="${productName}">
                                <img class="add-to-cart-image" src="/static/minus.png">
                            </button>
                            <div class="js-items-qty" data-product-id="${productCode}">0</div>
                            <button class="js-add-to-cart add-to-cart-button" data-product-code="${productCode}" data-product-name="${productName}">
                                <img class="add-to-cart-image" src="/static/plus.png">
                            </button>
                        </div>
                    </td>
                    <td>${lowDiscount.toFixed(2)} - ${highDiscount.toFixed(2)}</td>
                    <td>${lowPrice.toFixed(2)} - ${highPrice.toFixed(2)}<br> ${unitPrice.toFixed(2)} עבור ${itemUnit}</td>
                    <td>
                        <button class="product-button" data-product-code="${productCode}">
                            ${productName}
                        </button>
                    </td>
                `;

                fragment.appendChild(tr);
            }
        });

        tableBody.innerHTML = '';
        tableBody.appendChild(fragment);

        getImageForCode();
        updateShoppingListIcons();
        loadImage.classList.remove('on');
    }

    document.querySelector('.js-view-shopping-list').addEventListener('click', () => {
        if (shoppingList.length === 0) {
            alert('לא הוספת עדיין מוצרים לעגלה. רשימת הקניות ריקה.');
        } else {
            window.location.href = '/shopping-list';
        }
    });

    // Handle view optimal cart
    document.addEventListener('click', function(event) {
        if (event.target.closest('.js-view-optimal-cart')) {
            if (shoppingList.length === 0) {
                showToast('רשימת הקניות ריקה. הוסף מוצרים לחיפוש.', 'warning');
            } else {
                window.location.href = '/optimal-cart';
            }
        }
    });

    // Toast notification function
    function showToast(message, type = 'info') {
        const toastContainer = document.getElementById('toast-container') || createToastContainer();

        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-dark bg-warning border-0`;
        toast.setAttribute('role', 'alert');
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">
                    <i class="fas ${type === 'success' ? 'fa-check-circle' : type === 'error' ? 'fa-exclamation-triangle' : 'fa-info-circle'} me-2"></i>
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;

        toastContainer.appendChild(toast);

        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();

        // Remove toast after it's hidden
        toast.addEventListener('hidden.bs.toast', () => {
            toast.remove();
        });
    }

    function createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
        return container;
    }

});

async function getImageForCode() {
   const listOfProductNames = document.querySelectorAll('.product-button');

    for (const product of listOfProductNames) {
       console.log('im running, im running')
       const productId = product.dataset.productCode;

       const res = await fetch(`/get-image?q=${productId}`);
       const data = await res.json();

       const full_element = `<img src=${data.image}>`
       product.innerHTML += full_element;
       console.log(data)

   };
}