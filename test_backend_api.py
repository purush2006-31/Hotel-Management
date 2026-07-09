import requests
import sys

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    print("==================================================")
    print("Starting Hotel Booking Management System API Tests")
    print("==================================================")

    # ------------------------------------------------
    # Cleanup Test Records (if they exist)
    # ------------------------------------------------
    print("\n[Prep] Cleaning up any leftover test data...")
    try: requests.delete(f"{BASE_URL}/payments/delete/9901/")
    except: pass
    try: requests.delete(f"{BASE_URL}/bookings/delete/9901/")
    except: pass
    try: requests.delete(f"{BASE_URL}/customers/delete/9901/")
    except: pass
    try: requests.delete(f"{BASE_URL}/rooms/delete/9901/")
    except: pass
    try: requests.delete(f"{BASE_URL}/hotels/delete/9901/")
    except: pass

    # ------------------------------------------------
    # 1. HOTEL CRUD TESTS
    # ------------------------------------------------
    print("\n--- Testing Hotel CRUD ---")
    
    # POST (Add Hotel)
    test_hotel = {
        "hotel_id": 9901,
        "hotel_name": "API Test Grand Palace",
        "location": "Central Plaza",
        "city": "Mumbai",
        "rating": 4.6,
        "contact": "9000000001",
        "email": "apitest@grandpalace.com"
    }
    r = requests.post(f"{BASE_URL}/hotels/add/", json=test_hotel)
    assert r.status_code == 201, f"POST /hotels/add/ failed: {r.status_code} {r.text}"
    print("SUCCESS: POST /hotels/add/ (201 Created)")

    # POST Duplicate (Should fail with 409)
    r = requests.post(f"{BASE_URL}/hotels/add/", json=test_hotel)
    assert r.status_code == 409, f"POST duplicate hotel should fail: {r.status_code} {r.text}"
    print("SUCCESS: POST duplicate hotel failed with 409 Conflict")

    # GET (View All Hotels)
    r = requests.get(f"{BASE_URL}/hotels/")
    assert r.status_code == 200, f"GET /hotels/ failed: {r.status_code}"
    hotels_list = r.json()
    assert any(h["hotel_id"] == 9901 for h in hotels_list), "Test hotel not found in GET response"
    print(f"SUCCESS: GET /hotels/ returned {len(hotels_list)} hotels")

    # PUT (Update Hotel)
    update_hotel = {
        "rating": 4.9,
        "location": "North Plaza"
    }
    r = requests.put(f"{BASE_URL}/hotels/update/9901/", json=update_hotel)
    assert r.status_code == 200, f"PUT /hotels/update/ failed: {r.status_code}"
    updated_h = r.json()["hotel"]
    assert updated_h["rating"] == 4.9 and updated_h["location"] == "North Plaza", "Updated values mismatch"
    print("SUCCESS: PUT /hotels/update/ (200 OK)")


    # ------------------------------------------------
    # 2. ROOM CRUD TESTS
    # ------------------------------------------------
    print("\n--- Testing Room CRUD ---")
    
    # POST (Add Room)
    test_room = {
        "room_id": 9901,
        "hotel_name": "API Test Grand Palace",
        "room_number": 901,
        "room_type": "Suite",
        "price": 7500.0,
        "capacity": 3,
        "status": "Available"
    }
    r = requests.post(f"{BASE_URL}/rooms/add/", json=test_room)
    assert r.status_code == 201, f"POST /rooms/add/ failed: {r.status_code} {r.text}"
    print("SUCCESS: POST /rooms/add/ (201 Created)")

    # GET (View All Rooms)
    r = requests.get(f"{BASE_URL}/rooms/")
    assert r.status_code == 200, f"GET /rooms/ failed: {r.status_code}"
    rooms_list = r.json()
    assert any(rm["room_id"] == 9901 for rm in rooms_list), "Test room not found in GET response"
    print(f"SUCCESS: GET /rooms/ returned {len(rooms_list)} rooms")

    # PUT (Update Room)
    update_room = {
        "price": 8000.0,
        "status": "Booked"
    }
    r = requests.put(f"{BASE_URL}/rooms/update/9901/", json=update_room)
    assert r.status_code == 200, f"PUT /rooms/update/ failed: {r.status_code}"
    updated_rm = r.json()["room"]
    assert updated_rm["price"] == 8000.0 and updated_rm["status"] == "Booked", "Updated room mismatch"
    print("SUCCESS: PUT /rooms/update/ (200 OK)")


    # ------------------------------------------------
    # 3. CUSTOMER CRUD TESTS
    # ------------------------------------------------
    print("\n--- Testing Customer CRUD ---")

    # POST (Add Customer)
    test_customer = {
        "customer_id": 9901,
        "full_name": "API Test Customer",
        "email": "testcust@gmail.com",
        "phone": "9999999901",
        "city": "Mumbai",
        "address": "Bandra Road"
    }
    r = requests.post(f"{BASE_URL}/customers/add/", json=test_customer)
    assert r.status_code == 201, f"POST /customers/add/ failed: {r.status_code} {r.text}"
    print("SUCCESS: POST /customers/add/ (201 Created)")

    # GET (View All Customers)
    r = requests.get(f"{BASE_URL}/customers/")
    assert r.status_code == 200, f"GET /customers/ failed: {r.status_code}"
    customers_list = r.json()
    assert any(c["customer_id"] == 9901 for c in customers_list), "Test customer not found in GET response"
    print(f"SUCCESS: GET /customers/ returned {len(customers_list)} customers")

    # PUT (Update Customer)
    update_customer = {
        "city": "Pune",
        "address": "Deccan Gymkhana"
    }
    r = requests.put(f"{BASE_URL}/customers/update/9901/", json=update_customer)
    assert r.status_code == 200, f"PUT /customers/update/ failed: {r.status_code}"
    updated_c = r.json()["customer"]
    assert updated_c["city"] == "Pune" and updated_c["address"] == "Deccan Gymkhana", "Updated customer mismatch"
    print("SUCCESS: PUT /customers/update/ (200 OK)")


    # ------------------------------------------------
    # 4. BOOKING CRUD TESTS
    # ------------------------------------------------
    print("\n--- Testing Booking CRUD ---")

    # POST (Add Booking)
    test_booking = {
        "booking_id": 9901,
        "customer_name": "API Test Customer",
        "hotel_name": "API Test Grand Palace",
        "room_number": 901,
        "check_in": "2026-08-10",
        "check_out": "2026-08-15",
        "total_amount": 40000.0,
        "booking_status": "Pending"
    }
    r = requests.post(f"{BASE_URL}/bookings/add/", json=test_booking)
    assert r.status_code == 201, f"POST /bookings/add/ failed: {r.status_code} {r.text}"
    print("SUCCESS: POST /bookings/add/ (201 Created)")

    # GET (View All Bookings)
    r = requests.get(f"{BASE_URL}/bookings/")
    assert r.status_code == 200, f"GET /bookings/ failed: {r.status_code}"
    bookings_list = r.json()
    assert any(b["booking_id"] == 9901 for b in bookings_list), "Test booking not found in GET response"
    print(f"SUCCESS: GET /bookings/ returned {len(bookings_list)} bookings")

    # PUT (Update Booking)
    update_booking = {
        "booking_status": "Confirmed"
    }
    r = requests.put(f"{BASE_URL}/bookings/update/9901/", json=update_booking)
    assert r.status_code == 200, f"PUT /bookings/update/ failed: {r.status_code}"
    updated_b = r.json()["booking"]
    assert updated_b["booking_status"] == "Confirmed", "Updated booking mismatch"
    print("SUCCESS: PUT /bookings/update/ (200 OK)")


    # ------------------------------------------------
    # 5. PAYMENT CRUD TESTS
    # ------------------------------------------------
    print("\n--- Testing Payment CRUD ---")

    # POST (Add Payment)
    test_payment = {
        "payment_id": 9901,
        "booking_id": 9901,
        "customer_name": "API Test Customer",
        "amount": 40000.0,
        "payment_method": "Credit Card",
        "payment_status": "Pending"
    }
    r = requests.post(f"{BASE_URL}/payments/add/", json=test_payment)
    assert r.status_code == 201, f"POST /payments/add/ failed: {r.status_code} {r.text}"
    print("SUCCESS: POST /payments/add/ (201 Created)")

    # GET (View All Payments)
    r = requests.get(f"{BASE_URL}/payments/")
    assert r.status_code == 200, f"GET /payments/ failed: {r.status_code}"
    payments_list = r.json()
    assert any(p["payment_id"] == 9901 for p in payments_list), "Test payment not found in GET response"
    print(f"SUCCESS: GET /payments/ returned {len(payments_list)} payments")

    # PUT (Update Payment)
    update_payment = {
        "payment_status": "Success"
    }
    r = requests.put(f"{BASE_URL}/payments/update/9901/", json=update_payment)
    assert r.status_code == 200, f"PUT /payments/update/ failed: {r.status_code}"
    updated_p = r.json()["payment"]
    assert updated_p["payment_status"] == "Success", "Updated payment mismatch"
    print("SUCCESS: PUT /payments/update/ (200 OK)")


    # ------------------------------------------------
    # 6. DELETE & TEARDOWN TESTS (Completing CRUD)
    # ------------------------------------------------
    print("\n--- Testing Deletion (Completing CRUD) ---")

    # DELETE Payment
    r = requests.delete(f"{BASE_URL}/payments/delete/9901/")
    assert r.status_code == 200, f"DELETE /payments/delete/ failed: {r.status_code}"
    print("SUCCESS: DELETE /payments/delete/ (200 OK)")

    # DELETE Booking
    r = requests.delete(f"{BASE_URL}/bookings/delete/9901/")
    assert r.status_code == 200, f"DELETE /bookings/delete/ failed: {r.status_code}"
    print("SUCCESS: DELETE /bookings/delete/ (200 OK)")

    # DELETE Customer
    r = requests.delete(f"{BASE_URL}/customers/delete/9901/")
    assert r.status_code == 200, f"DELETE /customers/delete/ failed: {r.status_code}"
    print("SUCCESS: DELETE /customers/delete/ (200 OK)")

    # DELETE Room
    r = requests.delete(f"{BASE_URL}/rooms/delete/9901/")
    assert r.status_code == 200, f"DELETE /rooms/delete/ failed: {r.status_code}"
    print("SUCCESS: DELETE /rooms/delete/ (200 OK)")

    # DELETE Hotel
    r = requests.delete(f"{BASE_URL}/hotels/delete/9901/")
    assert r.status_code == 200, f"DELETE /hotels/delete/ failed: {r.status_code}"
    print("SUCCESS: DELETE /hotels/delete/ (200 OK)")


    # ------------------------------------------------
    # final verification check (make sure deleted items no longer exist)
    # ------------------------------------------------
    print("\n--- Verifying deletions... ---")
    
    # Confirm 404s for update on deleted elements
    r = requests.put(f"{BASE_URL}/hotels/update/9901/", json={"rating": 1.0})
    assert r.status_code == 404, "Updated deleted hotel did not return 404"
    r = requests.put(f"{BASE_URL}/rooms/update/9901/", json={"price": 100})
    assert r.status_code == 404, "Updated deleted room did not return 404"
    r = requests.put(f"{BASE_URL}/customers/update/9901/", json={"city": "Nowhere"})
    assert r.status_code == 404, "Updated deleted customer did not return 404"
    r = requests.put(f"{BASE_URL}/bookings/update/9901/", json={"booking_status": "Cancelled"})
    assert r.status_code == 404, "Updated deleted booking did not return 404"
    r = requests.put(f"{BASE_URL}/payments/update/9901/", json={"payment_status": "Failed"})
    assert r.status_code == 404, "Updated deleted payment did not return 404"
    
    print("SUCCESS: Verification checks confirmed deleted elements are gone.")
    print("\n==============================================")
    print("ALL 20 CRUD API ENDPOINTS TESTED AND PASSED!")
    print("==============================================")

if __name__ == "__main__":
    run_tests()
