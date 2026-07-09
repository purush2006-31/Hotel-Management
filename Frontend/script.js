// Grand Stay Hotel Booking System Frontend JavaScript

// Global API Base Path
const API_BASE = ""; // Relative to host (since Django is serving them directly)

// Global State Cache
let state = {
    hotels: [],
    rooms: [],
    customers: [],
    bookings: [],
    payments: [],
    activeDashboardTab: "hotels"
};

// ==========================================
// TOAST NOTIFICATIONS
// ==========================================
function showToast(message, type = "success") {
    const toast = document.getElementById("app-toast");
    if (!toast) return;
    
    toast.className = `toast active ${type}`;
    const icon = toast.querySelector("i");
    const textSpan = document.getElementById("toast-message");
    
    if (textSpan) textSpan.innerText = message;
    
    if (icon) {
        if (type === "success") {
            icon.className = "fa-solid fa-circle-check";
        } else {
            icon.className = "fa-solid fa-circle-xmark";
        }
    }
    
    setTimeout(() => {
        toast.classList.remove("active");
    }, 4000);
}

// ==========================================
// COMMON DATA FETCHING
// ==========================================
async function fetchAllData() {
    try {
        const [hotelsRes, roomsRes, customersRes, bookingsRes, paymentsRes] = await Promise.all([
            fetch(`${API_BASE}/hotels/`),
            fetch(`${API_BASE}/rooms/`),
            fetch(`${API_BASE}/customers/`),
            fetch(`${API_BASE}/bookings/`),
            fetch(`${API_BASE}/payments/`)
        ]);

        if (hotelsRes.ok) state.hotels = await hotelsRes.json();
        if (roomsRes.ok) state.rooms = await roomsRes.json();
        if (customersRes.ok) state.customers = await customersRes.json();
        if (bookingsRes.ok) state.bookings = await bookingsRes.json();
        if (paymentsRes.ok) state.payments = await paymentsRes.json();
    } catch (err) {
        console.error("Error fetching data:", err);
        showToast("Error connecting to server. Using cached/mock database.", "error");
    }
}

// ==========================================
// DYNAMIC PAGE IDENTIFICATION AND BOOTSTRAP
// ==========================================
document.addEventListener("DOMContentLoaded", async () => {
    // 1. Fetch data initially
    await fetchAllData();

    // 2. Identify the active page by element detection
    if (document.getElementById("featured-hotels-grid")) {
        initHomePage();
    } else if (document.getElementById("hotels-list-grid")) {
        initHotelsPage();
    } else if (document.getElementById("rooms-list-grid")) {
        initRoomsPage();
    } else if (document.getElementById("form-room-booking")) {
        initBookingPage();
    } else if (document.getElementById("form-payment")) {
        initPaymentPage();
    } else if (document.getElementById("dashboard-tabs")) {
        initDashboardPage();
    }
});

// ==========================================
// 1. HOME PAGE LOGIC (index.html)
// ==========================================
function initHomePage() {
    // Render featured hotels (first 3 with high ratings)
    const featuredGrid = document.getElementById("featured-hotels-grid");
    featuredGrid.innerHTML = "";
    
    // Sort by rating descending and take top 3
    const featured = [...state.hotels]
        .sort((a, b) => b.rating - a.rating)
        .slice(0, 3);
        
    if (featured.length === 0) {
        featuredGrid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-muted);">No hotels found.</div>`;
        return;
    }

    featured.forEach(hotel => {
        featuredGrid.appendChild(createHotelCardElement(hotel));
    });

    // Home Search submit listener
    const searchBtn = document.getElementById("btn-search-submit");
    searchBtn.addEventListener("click", () => {
        const city = document.getElementById("search-city").value;
        const rating = document.getElementById("search-rating").value;
        
        // Redirect to hotels page with search params
        window.location.href = `hotels.html?city=${encodeURIComponent(city)}&rating=${encodeURIComponent(rating)}`;
    });
}

// Helper to create a hotel card element
function createHotelCardElement(hotel) {
    const card = document.createElement("div");
    card.className = "hotel-card";
    
    // Image mapping matching generated images
    const hotelImages = {
        "Grand Palace": "images/hotel_grand_palace.png",
        "Sea Breeze Resort": "images/hotel_sea_breeze.png",
        "Himalayan Retreat": "images/hotel_himalayan.png",
        "Royal Palace": "images/hotel_grand_palace.png",
        "Gateway Hotel": "images/hotel_sea_breeze.png",
        "Tech Park Inn": "images/hotel_room_generic.png",
        "Green Valley Resort": "images/hotel_himalayan.png",
        "Grand Hyatt": "images/hotel_grand_palace.png"
    };
    const imgUrl = hotelImages[hotel.hotel_name] || "images/hotel_room_generic.png";
    
    card.innerHTML = `
        <div style="height: 200px; overflow: hidden; position: relative;">
            <img src="${imgUrl}" alt="${hotel.hotel_name}" style="width: 100%; height: 100%; object-fit: cover; transition: var(--transition);">
            <div class="hotel-rating-badge">
                <i class="fa-solid fa-star"></i> ${hotel.rating.toFixed(1)}
            </div>
        </div>
        <div class="card-body">
            <h3 class="card-title">${hotel.hotel_name}</h3>
            <div class="card-meta">
                <i class="fa-solid fa-location-dot"></i> ${hotel.location}, ${hotel.city}
            </div>
            <div class="card-info-list">
                <div class="card-info-item">
                    <span class="card-info-label">Contact:</span>
                    <span class="card-info-val">${hotel.contact}</span>
                </div>
                <div class="card-info-item">
                    <span class="card-info-label">Email:</span>
                    <span class="card-info-val">${hotel.email}</span>
                </div>
            </div>
        </div>
        <div class="card-footer">
            <div class="price-box">
                <div class="price-unit">Rates From</div>
                <div class="price-amount">Rs. 2000<span>/night</span></div>
            </div>
            <button class="btn-book" onclick="redirectToRooms('${encodeURIComponent(hotel.hotel_name)}')">View Rooms</button>
        </div>
    `;
    return card;
}

// Global action handles
window.redirectToRooms = function(hotelName) {
    window.location.href = `rooms.html?hotel=${hotelName}`;
};

// ==========================================
// 2. HOTELS BROWSE PAGE LOGIC (hotels.html)
// ==========================================
function initHotelsPage() {
    // Parse query params (if redirected from home search)
    const urlParams = new URLSearchParams(window.location.search);
    const qCity = urlParams.get("city") || "";
    const qRating = parseFloat(urlParams.get("rating")) || 0;

    const filterCitySelect = document.getElementById("filter-city");
    const filterRatingSelect = document.getElementById("filter-rating");

    if (qCity) filterCitySelect.value = qCity;
    if (qRating) filterRatingSelect.value = qRating;

    // Initial render
    applyHotelsFilters();

    // Event listener
    document.getElementById("btn-apply-filters").addEventListener("click", applyHotelsFilters);
    
    // Live filter on select change
    filterCitySelect.addEventListener("change", applyHotelsFilters);
    filterRatingSelect.addEventListener("change", applyHotelsFilters);
}

function applyHotelsFilters() {
    const city = document.getElementById("filter-city").value;
    const minRating = parseFloat(document.getElementById("filter-rating").value) || 0;
    
    const hotelsGrid = document.getElementById("hotels-list-grid");
    hotelsGrid.innerHTML = "";
    
    const filtered = state.hotels.filter(hotel => {
        const matchesCity = city === "" || hotel.city.toLowerCase() === city.toLowerCase();
        const matchesRating = hotel.rating >= minRating;
        return matchesCity && matchesRating;
    });

    if (filtered.length === 0) {
        hotelsGrid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-muted); padding: 3rem;">No hotels match your filters.</div>`;
        return;
    }

    filtered.forEach(hotel => {
        hotelsGrid.appendChild(createHotelCardElement(hotel));
    });
}

// ==========================================
// 3. ROOMS BROWSE PAGE LOGIC (rooms.html)
// ==========================================
function initRoomsPage() {
    const filterHotel = document.getElementById("filter-hotel");
    const filterType = document.getElementById("filter-room-type");
    const filterStatus = document.getElementById("filter-room-status");

    // Populate Hotels Select option list
    filterHotel.innerHTML = `<option value="">All Hotels</option>`;
    state.hotels.forEach(h => {
        filterHotel.innerHTML += `<option value="${h.hotel_name}">${h.hotel_name}</option>`;
    });

    // Parse query parameters
    const urlParams = new URLSearchParams(window.location.search);
    const qHotel = urlParams.get("hotel") || "";
    if (qHotel) filterHotel.value = decodeURIComponent(qHotel);

    // Initial render
    applyRoomsFilters();

    // Event listeners
    document.getElementById("btn-apply-room-filters").addEventListener("click", applyRoomsFilters);
    filterHotel.addEventListener("change", applyRoomsFilters);
    filterType.addEventListener("change", applyRoomsFilters);
    filterStatus.addEventListener("change", applyRoomsFilters);
}

function applyRoomsFilters() {
    const hotelName = document.getElementById("filter-hotel").value;
    const roomType = document.getElementById("filter-room-type").value;
    const status = document.getElementById("filter-room-status").value;

    const roomsGrid = document.getElementById("rooms-list-grid");
    roomsGrid.innerHTML = "";

    const filtered = state.rooms.filter(room => {
        const matchesHotel = hotelName === "" || room.hotel_name === hotelName;
        const matchesType = roomType === "" || room.room_type === roomType;
        const matchesStatus = status === "" || room.status === status;
        return matchesHotel && matchesType && matchesStatus;
    });

    if (filtered.length === 0) {
        roomsGrid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-muted); padding: 3rem;">No rooms match your filters.</div>`;
        return;
    }

    filtered.forEach(room => {
        const card = document.createElement("div");
        card.className = "room-card";
        
        const isAvailable = room.status === "Available";
        const statusBadge = `<span class="badge-status ${room.status.toLowerCase()}">${room.status}</span>`;

        card.innerHTML = `
            <div style="height: 180px; overflow: hidden; position: relative;">
                <img src="images/hotel_room_generic.png" alt="Room Room" style="width: 100%; height: 100%; object-fit: cover;">
                <div style="position: absolute; top: 1rem; left: 1rem;">
                    ${statusBadge}
                </div>
            </div>
            <div class="card-body">
                <div class="card-meta" style="margin-bottom: 0.2rem;">
                    <i class="fa-solid fa-hotel"></i> ${room.hotel_name}
                </div>
                <h3 class="card-title">Room #${room.room_number}</h3>
                <div class="card-info-list" style="margin-bottom: 1rem;">
                    <div class="card-info-item">
                        <span class="card-info-label">Room Type:</span>
                        <span class="card-info-val">${room.room_type}</span>
                    </div>
                    <div class="card-info-item">
                        <span class="card-info-label">Capacity:</span>
                        <span class="card-info-val">${room.capacity} Persons</span>
                    </div>
                </div>
            </div>
            <div class="card-footer">
                <div class="price-box">
                    <div class="price-unit">Per Night</div>
                    <div class="price-amount">Rs. ${room.price}</div>
                </div>
                ${isAvailable 
                    ? `<button class="btn-book" onclick="redirectToBooking('${encodeURIComponent(room.hotel_name)}', ${room.room_number})">Book Room</button>`
                    : `<button class="btn-book" style="background: var(--border-color); cursor: not-allowed; opacity: 0.6;" disabled>Not Available</button>`
                }
            </div>
        `;
        roomsGrid.appendChild(card);
    });
}

window.redirectToBooking = function(hotelName, roomNumber) {
    window.location.href = `booking.html?hotel=${hotelName}&room=${roomNumber}`;
};

// ==========================================
// 4. BOOKING & CUSTOMER PAGE LOGIC (booking.html)
// ==========================================
function initBookingPage() {
    const customerSelect = document.getElementById("book-customer");
    const hotelSelect = document.getElementById("book-hotel");
    const roomSelect = document.getElementById("book-room");
    
    const checkinInput = document.getElementById("book-checkin");
    const checkoutInput = document.getElementById("book-checkout");
    
    // 1. Populate Dropdowns
    populateCustomerDropdown(customerSelect);
    populateHotelDropdown(hotelSelect);

    // Parse URL params
    const urlParams = new URLSearchParams(window.location.search);
    const qHotel = urlParams.get("hotel") || "";
    const qRoom = parseInt(urlParams.get("room")) || 0;

    if (qHotel) {
        hotelSelect.value = decodeURIComponent(qHotel);
        triggerHotelRoomsPopulate(decodeURIComponent(qHotel), roomSelect, qRoom);
    }

    // 2. Change Event Listeners
    hotelSelect.addEventListener("change", (e) => {
        triggerHotelRoomsPopulate(e.target.value, roomSelect, 0);
    });

    roomSelect.addEventListener("change", recalculateBookingCost);
    checkinInput.addEventListener("change", recalculateBookingCost);
    checkoutInput.addEventListener("change", recalculateBookingCost);

    // 3. Customer Form Submit
    document.getElementById("form-customer-register").addEventListener("submit", async (e) => {
        e.preventDefault();
        
        const payload = {
            customer_id: parseInt(document.getElementById("reg-id").value),
            full_name: document.getElementById("reg-name").value,
            email: document.getElementById("reg-email").value,
            phone: document.getElementById("reg-phone").value,
            city: document.getElementById("reg-city").value,
            address: document.getElementById("reg-address").value
        };

        try {
            const res = await fetch(`${API_BASE}/customers/add/`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await res.json();
            if (res.ok) {
                showToast("Customer registered successfully!", "success");
                // Refresh local database and dropdowns
                await fetchAllData();
                populateCustomerDropdown(customerSelect);
                customerSelect.value = payload.full_name; // Select the registered customer
                document.getElementById("form-customer-register").reset();
            } else {
                showToast(data.error || "Failed to register customer.", "error");
            }
        } catch (err) {
            showToast("Connection error occurred.", "error");
        }
    });

    // 4. Booking Form Submit
    document.getElementById("form-room-booking").addEventListener("submit", async (e) => {
        e.preventDefault();

        // Find active room pricing
        const selectedRoomNum = parseInt(roomSelect.value);
        const selectedHotel = hotelSelect.value;
        const room = state.rooms.find(r => r.hotel_name === selectedHotel && r.room_number === selectedRoomNum);
        
        if (!room) {
            showToast("Selected room is invalid.", "error");
            return;
        }

        const totalAmountText = document.getElementById("summary-total").innerText.replace("Rs. ", "");
        const totalAmount = parseFloat(totalAmountText) || 0;

        if (totalAmount <= 0) {
            showToast("Check-out date must be after check-in date to compute total price.", "error");
            return;
        }

        const payload = {
            booking_id: parseInt(document.getElementById("book-id").value),
            customer_name: customerSelect.value,
            hotel_name: selectedHotel,
            room_number: selectedRoomNum,
            check_in: checkinInput.value,
            check_out: checkoutInput.value,
            total_amount: totalAmount,
            booking_status: "Confirmed" // Confirm booking initially (or Pending until payment)
        };

        try {
            const res = await fetch(`${API_BASE}/bookings/add/`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await res.json();
            if (res.ok) {
                showToast("Room booked successfully! Redirecting to payment...", "success");
                setTimeout(() => {
                    window.location.href = `payment.html?booking_id=${payload.booking_id}`;
                }, 1500);
            } else {
                showToast(data.error || "Failed to submit booking.", "error");
            }
        } catch (err) {
            showToast("Connection error occurred.", "error");
        }
    });
}

function populateCustomerDropdown(selectElem) {
    const currentVal = selectElem.value;
    selectElem.innerHTML = `<option value="">Select registered customer</option>`;
    state.customers.forEach(c => {
        selectElem.innerHTML += `<option value="${c.full_name}">${c.full_name} (ID: ${c.customer_id})</option>`;
    });
    if (currentVal) selectElem.value = currentVal;
}

function populateHotelDropdown(selectElem) {
    selectElem.innerHTML = `<option value="">Select Hotel</option>`;
    state.hotels.forEach(h => {
        selectElem.innerHTML += `<option value="${h.hotel_name}">${h.hotel_name}</option>`;
    });
}

function triggerHotelRoomsPopulate(hotelName, roomSelect, preselectRoomNum = 0) {
    roomSelect.innerHTML = `<option value="">Select Room</option>`;
    if (!hotelName) return;

    const matchedRooms = state.rooms.filter(r => r.hotel_name === hotelName && r.status === "Available");
    
    if (matchedRooms.length === 0) {
        roomSelect.innerHTML = `<option value="">No rooms available</option>`;
        return;
    }

    matchedRooms.forEach(r => {
        roomSelect.innerHTML += `<option value="${r.room_number}">Room #${r.room_number} (${r.room_type} - Rs. ${r.price})</option>`;
    });

    if (preselectRoomNum && matchedRooms.some(r => r.room_number === preselectRoomNum)) {
        roomSelect.value = preselectRoomNum;
        recalculateBookingCost();
    }
}

function recalculateBookingCost() {
    const hotelSelect = document.getElementById("book-hotel");
    const roomSelect = document.getElementById("book-room");
    const checkin = document.getElementById("book-checkin").value;
    const checkout = document.getElementById("book-checkout").value;

    const rateSpan = document.getElementById("summary-rate");
    const nightsSpan = document.getElementById("summary-nights");
    const totalSpan = document.getElementById("summary-total");

    const hotelName = hotelSelect.value;
    const roomNum = parseInt(roomSelect.value);

    if (!hotelName || !roomNum || !checkin || !checkout) {
        rateSpan.innerText = "Rs. 0";
        nightsSpan.innerText = "0";
        totalSpan.innerText = "Rs. 0";
        return;
    }

    const room = state.rooms.find(r => r.hotel_name === hotelName && r.room_number === roomNum);
    if (!room) return;

    rateSpan.innerText = `Rs. ${room.price}`;

    const dateIn = new Date(checkin);
    const dateOut = new Date(checkout);
    const diffTime = dateOut - dateIn;
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays > 0) {
        nightsSpan.innerText = diffDays;
        totalSpan.innerText = `Rs. ${diffDays * room.price}`;
    } else {
        nightsSpan.innerText = "0 (Invalid Dates)";
        totalSpan.innerText = "Rs. 0";
    }
}


// ==========================================
// 5. PAYMENT GATEWAY PAGE LOGIC (payment.html)
// ==========================================
function initPaymentPage() {
    const bookingSelect = document.getElementById("pay-booking-select");
    const customerInput = document.getElementById("pay-customer-name");
    const amountInput = document.getElementById("pay-amount");

    // Populate Booking Dropdown
    bookingSelect.innerHTML = `<option value="">Choose your booking...</option>`;
    state.bookings.forEach(b => {
        bookingSelect.innerHTML += `<option value="${b.booking_id}">Booking ID: ${b.booking_id} (${b.hotel_name} - Room #${b.room_number})</option>`;
    });

    // Parse URL params
    const urlParams = new URLSearchParams(window.location.search);
    const qBooking = parseInt(urlParams.get("booking_id")) || 0;
    if (qBooking) {
        bookingSelect.value = qBooking;
        autoFillPaymentFields(qBooking, customerInput, amountInput);
    }

    // Auto load data on booking change
    bookingSelect.addEventListener("change", (e) => {
        autoFillPaymentFields(parseInt(e.target.value), customerInput, amountInput);
    });

    // Form submit listener
    document.getElementById("form-payment").addEventListener("submit", async (e) => {
        e.preventDefault();

        const payload = {
            payment_id: parseInt(document.getElementById("pay-id").value),
            booking_id: parseInt(bookingSelect.value),
            customer_name: customerInput.value,
            amount: parseFloat(amountInput.value),
            payment_method: document.getElementById("pay-method").value,
            payment_status: document.getElementById("pay-status").value
        };

        try {
            const res = await fetch(`${API_BASE}/payments/add/`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await res.json();
            if (res.ok) {
                showToast("Payment processed successfully! Confirmed your booking.", "success");
                setTimeout(() => {
                    window.location.href = "dashboard.html";
                }, 1500);
            } else {
                showToast(data.error || "Payment transaction failed.", "error");
            }
        } catch (err) {
            showToast("Connection error occurred.", "error");
        }
    });
}

function autoFillPaymentFields(bookingId, customerInput, amountInput) {
    if (!bookingId) {
        customerInput.value = "";
        amountInput.value = "";
        return;
    }

    const booking = state.bookings.find(b => b.booking_id === bookingId);
    if (booking) {
        customerInput.value = booking.customer_name;
        amountInput.value = booking.total_amount;
    }
}


// ==========================================
// 6. ADMIN DASHBOARD PAGE LOGIC (dashboard.html)
// ==========================================
function initDashboardPage() {
    // 1. Tab switches
    const tabContainer = document.getElementById("dashboard-tabs");
    const tabs = tabContainer.querySelectorAll(".tab-btn");

    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            tab.classList.add("active");
            state.activeDashboardTab = tab.dataset.tab;
            renderDashboardTable();
        });
    });

    // 2. Search filtering
    const searchInput = document.getElementById("dashboard-search");
    searchInput.addEventListener("input", () => {
        renderDashboardTable(searchInput.value.toLowerCase());
    });

    // 3. Modal close handlers
    document.getElementById("btn-close-modal").addEventListener("click", closeCrudModal);
    
    // Close modal when clicking backdrop
    const modal = document.getElementById("crud-modal");
    modal.addEventListener("click", (e) => {
        if (e.target === modal) closeCrudModal();
    });

    // 4. Modal Open handler (ADD NEW)
    document.getElementById("btn-dashboard-add").addEventListener("click", () => {
        openCrudModalForAdd();
    });

    // 5. Submit Form (Save Changes - ADD/EDIT)
    document.getElementById("crud-form").addEventListener("submit", handleCrudFormSubmit);

    // Initial table render
    renderDashboardTable();
}

function renderDashboardTable(filterQuery = "") {
    const tab = state.activeDashboardTab;
    const thead = document.getElementById("table-head");
    const tbody = document.getElementById("table-body");

    tbody.innerHTML = "";
    thead.innerHTML = "";

    // Columns mapping
    const cols = {
        hotels: ["Hotel ID", "Hotel Name", "Location", "City", "Rating", "Contact", "Email", "Actions"],
        rooms: ["Room ID", "Hotel Name", "Room Number", "Room Type", "Price", "Capacity", "Status", "Actions"],
        customers: ["Customer ID", "Full Name", "Email", "Phone", "City", "Address", "Actions"],
        bookings: ["Booking ID", "Customer Name", "Hotel Name", "Room Number", "Check In", "Check Out", "Total Amount", "Status", "Actions"],
        payments: ["Payment ID", "Booking ID", "Customer Name", "Amount", "Method", "Status", "Actions"]
    };

    // Construct headers
    const trHead = document.createElement("tr");
    cols[tab].forEach(col => {
        const th = document.createElement("th");
        th.innerText = col;
        trHead.appendChild(th);
    });
    thead.appendChild(trHead);

    // Filter items
    const records = state[tab] || [];
    const filtered = records.filter(item => {
        if (!filterQuery) return true;
        // Search matches any field text
        return Object.values(item).some(val => 
            String(val).toLowerCase().includes(filterQuery)
        );
    });

    if (filtered.length === 0) {
        tbody.innerHTML = `<tr><td colspan="${cols[tab].length}" style="text-align: center; color: var(--text-muted);">No records found.</td></tr>`;
        return;
    }

    // Populate rows
    filtered.forEach(item => {
        const tr = document.createElement("tr");

        if (tab === "hotels") {
            tr.innerHTML = `
                <td>${item.hotel_id}</td>
                <td style="font-weight: 600; color: var(--text-main);">${item.hotel_name}</td>
                <td>${item.location}</td>
                <td>${item.city}</td>
                <td><i class="fa-solid fa-star" style="color:var(--secondary)"></i> ${item.rating.toFixed(1)}</td>
                <td>${item.contact}</td>
                <td>${item.email}</td>
                <td>
                    <div class="table-actions">
                        <button class="btn-table-edit" onclick="openCrudModalForEdit('hotels', ${item.hotel_id})">Edit</button>
                        <button class="btn-table-delete" onclick="deleteRecord('hotels', ${item.hotel_id})">Delete</button>
                    </div>
                </td>
            `;
        } else if (tab === "rooms") {
            const statusBadge = `<span class="badge-status ${item.status.toLowerCase()}">${item.status}</span>`;
            tr.innerHTML = `
                <td>${item.room_id}</td>
                <td>${item.hotel_name}</td>
                <td style="font-weight: 600; color: var(--text-main);">#${item.room_number}</td>
                <td>${item.room_type}</td>
                <td style="font-weight:600; color:var(--text-main)">Rs. ${item.price}</td>
                <td>${item.capacity} Persons</td>
                <td>${statusBadge}</td>
                <td>
                    <div class="table-actions">
                        <button class="btn-table-edit" onclick="openCrudModalForEdit('rooms', ${item.room_id})">Edit</button>
                        <button class="btn-table-delete" onclick="deleteRecord('rooms', ${item.room_id})">Delete</button>
                    </div>
                </td>
            `;
        } else if (tab === "customers") {
            tr.innerHTML = `
                <td>${item.customer_id}</td>
                <td style="font-weight: 600; color: var(--text-main);">${item.full_name}</td>
                <td>${item.email}</td>
                <td>${item.phone}</td>
                <td>${item.city}</td>
                <td>${item.address}</td>
                <td>
                    <div class="table-actions">
                        <button class="btn-table-edit" onclick="openCrudModalForEdit('customers', ${item.customer_id})">Edit</button>
                        <button class="btn-table-delete" onclick="deleteRecord('customers', ${item.customer_id})">Delete</button>
                    </div>
                </td>
            `;
        } else if (tab === "bookings") {
            const statusBadge = `<span class="badge-status ${item.booking_status.toLowerCase()}">${item.booking_status}</span>`;
            tr.innerHTML = `
                <td>${item.booking_id}</td>
                <td>${item.customer_name}</td>
                <td>${item.hotel_name}</td>
                <td>#${item.room_number}</td>
                <td>${item.check_in}</td>
                <td>${item.check_out}</td>
                <td style="font-weight:600; color:var(--text-main)">Rs. ${item.total_amount}</td>
                <td>${statusBadge}</td>
                <td>
                    <div class="table-actions">
                        <button class="btn-table-edit" onclick="openCrudModalForEdit('bookings', ${item.booking_id})">Edit</button>
                        <button class="btn-table-delete" onclick="deleteRecord('bookings', ${item.booking_id})">Delete</button>
                    </div>
                </td>
            `;
        } else if (tab === "payments") {
            const statusBadge = `<span class="badge-status ${item.payment_status.toLowerCase()}">${item.payment_status}</span>`;
            tr.innerHTML = `
                <td>${item.payment_id}</td>
                <td>Booking #${item.booking_id}</td>
                <td>${item.customer_name}</td>
                <td style="font-weight:600; color:var(--text-main)">Rs. ${item.amount}</td>
                <td>${item.payment_method}</td>
                <td>${statusBadge}</td>
                <td>
                    <div class="table-actions">
                        <button class="btn-table-edit" onclick="openCrudModalForEdit('payments', ${item.payment_id})">Edit</button>
                        <button class="btn-table-delete" onclick="deleteRecord('payments', ${item.payment_id})">Delete</button>
                    </div>
                </td>
            `;
        }
        
        tbody.appendChild(tr);
    });
}

// DELETE Operations
window.deleteRecord = async function(tab, recordId) {
    if (!confirm(`Are you sure you want to delete this ${tab.slice(0, -1)}?`)) return;

    try {
        const res = await fetch(`${API_BASE}/${tab}/delete/${recordId}/`, {
            method: "DELETE"
        });

        const data = await res.json();
        if (res.ok) {
            showToast(data.success || "Record deleted.", "success");
            await fetchAllData();
            renderDashboardTable();
        } else {
            showToast(data.error || "Failed to delete record.", "error");
        }
    } catch (err) {
        showToast("Error deleting record.", "error");
    }
};

// Modals Management
function openCrudModal() {
    const modal = document.getElementById("crud-modal");
    modal.classList.add("active");
    
    // Hide all modal forms initially
    document.querySelectorAll(".crud-fields-group").forEach(el => el.style.display = "none");
    
    // Show active tab form fields
    const tab = state.activeDashboardTab;
    document.getElementById(`fields-${tab}`).style.display = "block";
}

function closeCrudModal() {
    document.getElementById("crud-modal").classList.remove("active");
    document.getElementById("crud-form").reset();
}

function openCrudModalForAdd() {
    const tab = state.activeDashboardTab;
    document.getElementById("modal-title").innerText = `Add New ${tab.slice(0, -1).toUpperCase()}`;
    document.getElementById("form-action-mode").value = "ADD";
    
    openCrudModal();

    // Enable ID inputs (since adding a new entity needs ID input)
    enableIdField(tab, true);

    // Setup helper dropdown options
    setupDashboardFormDropdowns();
}

function enableIdField(tab, status) {
    const ids = {
        hotels: "hotel-id",
        rooms: "room-id",
        customers: "cust-id",
        bookings: "booking-id",
        payments: "payment-id"
    };
    const input = document.getElementById(ids[tab]);
    if (input) {
        input.readOnly = !status;
        input.style.background = status ? "transparent" : "rgba(0,0,0,0.1)";
        input.style.cursor = status ? "text" : "not-allowed";
    }
}

function setupDashboardFormDropdowns() {
    // Populate hotel dropdown in Room form
    const roomHotel = document.getElementById("room-hotel-name");
    roomHotel.innerHTML = `<option value="">Select Hotel</option>`;
    state.hotels.forEach(h => {
        roomHotel.innerHTML += `<option value="${h.hotel_name}">${h.hotel_name}</option>`;
    });

    // Populate customer in Booking form
    const bookingCust = document.getElementById("booking-customer-name");
    bookingCust.innerHTML = `<option value="">Select Customer</option>`;
    state.customers.forEach(c => {
        bookingCust.innerHTML += `<option value="${c.full_name}">${c.full_name}</option>`;
    });

    // Populate hotel in Booking form
    const bookingHotel = document.getElementById("booking-hotel-name");
    bookingHotel.innerHTML = `<option value="">Select Hotel</option>`;
    state.hotels.forEach(h => {
        bookingHotel.innerHTML += `<option value="${h.hotel_name}">${h.hotel_name}</option>`;
    });

    // Booking Room auto selector changes
    const bookingRoom = document.getElementById("booking-room-number");
    bookingRoom.innerHTML = `<option value="">Select Room</option>`;
    bookingHotel.addEventListener("change", (e) => {
        const hotel = e.target.value;
        bookingRoom.innerHTML = `<option value="">Select Room</option>`;
        state.rooms.filter(r => r.hotel_name === hotel).forEach(r => {
            bookingRoom.innerHTML += `<option value="${r.room_number}">Room #${r.room_number} (${r.room_type})</option>`;
        });
    });

    // Populate bookings in Payment form
    const payBookId = document.getElementById("payment-booking-id");
    payBookId.innerHTML = `<option value="">Select Booking</option>`;
    state.bookings.forEach(b => {
        payBookId.innerHTML += `<option value="${b.booking_id}">Booking ID: ${b.booking_id}</option>`;
    });

    // Populate customer & amount automatically in Payment Form
    payBookId.addEventListener("change", (e) => {
        const bId = parseInt(e.target.value);
        const booking = state.bookings.find(b => b.booking_id === bId);
        if (booking) {
            document.getElementById("payment-customer-name").value = booking.customer_name;
            document.getElementById("payment-amount").value = booking.total_amount;
        } else {
            document.getElementById("payment-customer-name").value = "";
            document.getElementById("payment-amount").value = "";
        }
    });
}

// EDIT Operations
window.openCrudModalForEdit = function(tab, recordId) {
    document.getElementById("modal-title").innerText = `Update ${tab.slice(0, -1).toUpperCase()}`;
    document.getElementById("form-action-mode").value = "EDIT";
    
    openCrudModal();
    enableIdField(tab, false); // Lock ID when editing
    
    // Fill specific fields
    const record = state[tab].find(item => {
        if (tab === "hotels") return item.hotel_id === recordId;
        if (tab === "rooms") return item.room_id === recordId;
        if (tab === "customers") return item.customer_id === recordId;
        if (tab === "bookings") return item.booking_id === recordId;
        if (tab === "payments") return item.payment_id === recordId;
    });

    if (!record) return;

    setupDashboardFormDropdowns();

    if (tab === "hotels") {
        document.getElementById("hotel-id").value = record.hotel_id;
        document.getElementById("hotel-name").value = record.hotel_name;
        document.getElementById("hotel-location").value = record.location;
        document.getElementById("hotel-city").value = record.city;
        document.getElementById("hotel-rating").value = record.rating;
        document.getElementById("hotel-contact").value = record.contact;
        document.getElementById("hotel-email").value = record.email;
    } else if (tab === "rooms") {
        document.getElementById("room-id").value = record.room_id;
        document.getElementById("room-hotel-name").value = record.hotel_name;
        document.getElementById("room-number").value = record.room_number;
        document.getElementById("room-type").value = record.room_type;
        document.getElementById("room-price").value = record.price;
        document.getElementById("room-capacity").value = record.capacity;
        document.getElementById("room-status").value = record.status;
    } else if (tab === "customers") {
        document.getElementById("cust-id").value = record.customer_id;
        document.getElementById("cust-name").value = record.full_name;
        document.getElementById("cust-email").value = record.email;
        document.getElementById("cust-phone").value = record.phone;
        document.getElementById("cust-city").value = record.city;
        document.getElementById("cust-address").value = record.address;
    } else if (tab === "bookings") {
        document.getElementById("booking-id").value = record.booking_id;
        document.getElementById("booking-customer-name").value = record.customer_name;
        document.getElementById("booking-hotel-name").value = record.hotel_name;
        
        // Populate room number options based on selected hotel
        const bookingRoom = document.getElementById("booking-room-number");
        bookingRoom.innerHTML = `<option value="">Select Room</option>`;
        state.rooms.filter(r => r.hotel_name === record.hotel_name).forEach(r => {
            bookingRoom.innerHTML += `<option value="${r.room_number}">Room #${r.room_number}</option>`;
        });
        
        document.getElementById("booking-room-number").value = record.room_number;
        document.getElementById("booking-check-in").value = record.check_in;
        document.getElementById("booking-check-out").value = record.check_out;
        document.getElementById("booking-total-amount").value = record.total_amount;
        document.getElementById("booking-status-val").value = record.booking_status;
    } else if (tab === "payments") {
        document.getElementById("payment-id").value = record.payment_id;
        document.getElementById("payment-booking-id").value = record.booking_id;
        document.getElementById("payment-customer-name").value = record.customer_name;
        document.getElementById("payment-amount").value = record.amount;
        document.getElementById("payment-method").value = record.payment_method;
        document.getElementById("payment-status-val").value = record.payment_status;
    }
};

// CRUD Forms Submission Handler
async function handleCrudFormSubmit(e) {
    e.preventDefault();
    
    const tab = state.activeDashboardTab;
    const mode = document.getElementById("form-action-mode").value;
    
    let payload = {};
    let url = "";
    
    if (tab === "hotels") {
        payload = {
            hotel_id: parseInt(document.getElementById("hotel-id").value),
            hotel_name: document.getElementById("hotel-name").value,
            location: document.getElementById("hotel-location").value,
            city: document.getElementById("hotel-city").value,
            rating: parseFloat(document.getElementById("hotel-rating").value),
            contact: document.getElementById("hotel-contact").value,
            email: document.getElementById("hotel-email").value
        };
        url = mode === "ADD" 
            ? `${API_BASE}/hotels/add/` 
            : `${API_BASE}/hotels/update/${payload.hotel_id}/`;
            
    } else if (tab === "rooms") {
        payload = {
            room_id: parseInt(document.getElementById("room-id").value),
            hotel_name: document.getElementById("room-hotel-name").value,
            room_number: parseInt(document.getElementById("room-number").value),
            room_type: document.getElementById("room-type").value,
            price: parseFloat(document.getElementById("room-price").value),
            capacity: parseInt(document.getElementById("room-capacity").value),
            status: document.getElementById("room-status").value
        };
        url = mode === "ADD" 
            ? `${API_BASE}/rooms/add/` 
            : `${API_BASE}/rooms/update/${payload.room_id}/`;
            
    } else if (tab === "customers") {
        payload = {
            customer_id: parseInt(document.getElementById("cust-id").value),
            full_name: document.getElementById("cust-name").value,
            email: document.getElementById("cust-email").value,
            phone: document.getElementById("cust-phone").value,
            city: document.getElementById("cust-city").value,
            address: document.getElementById("cust-address").value
        };
        url = mode === "ADD" 
            ? `${API_BASE}/customers/add/` 
            : `${API_BASE}/customers/update/${payload.customer_id}/`;
            
    } else if (tab === "bookings") {
        payload = {
            booking_id: parseInt(document.getElementById("booking-id").value),
            customer_name: document.getElementById("booking-customer-name").value,
            hotel_name: document.getElementById("booking-hotel-name").value,
            room_number: parseInt(document.getElementById("booking-room-number").value),
            check_in: document.getElementById("booking-check-in").value,
            check_out: document.getElementById("booking-check-out").value,
            total_amount: parseFloat(document.getElementById("booking-total-amount").value),
            booking_status: document.getElementById("booking-status-val").value
        };
        url = mode === "ADD" 
            ? `${API_BASE}/bookings/add/` 
            : `${API_BASE}/bookings/update/${payload.booking_id}/`;
            
    } else if (tab === "payments") {
        payload = {
            payment_id: parseInt(document.getElementById("payment-id").value),
            booking_id: parseInt(document.getElementById("payment-booking-id").value),
            customer_name: document.getElementById("payment-customer-name").value,
            amount: parseFloat(document.getElementById("payment-amount").value),
            payment_method: document.getElementById("payment-method").value,
            payment_status: document.getElementById("payment-status-val").value
        };
        url = mode === "ADD" 
            ? `${API_BASE}/payments/add/` 
            : `${API_BASE}/payments/update/${payload.payment_id}/`;
    }

    try {
        const res = await fetch(url, {
            method: mode === "ADD" ? "POST" : "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (res.ok) {
            showToast(mode === "ADD" ? "Added successfully!" : "Updated successfully!", "success");
            closeCrudModal();
            await fetchAllData();
            renderDashboardTable();
        } else {
            showToast(data.error || "Save action failed.", "error");
        }
    } catch (err) {
        showToast("Error processing request.", "error");
    }
}
