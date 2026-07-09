import json
import os
from django.conf import settings
from django.http import JsonResponse, FileResponse, HttpResponse, HttpResponseNotFound
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .db import (
    hotels_collection,
    rooms_collection,
    customers_collection,
    bookings_collection,
    payments_collection
)

# --- Frontend Serving Views ---

def serve_file_from_frontend(filename, content_type):
    frontend_dir = os.path.join(settings.BASE_DIR, 'Frontend')
    file_path = os.path.join(frontend_dir, filename)
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), content_type=content_type)
    return HttpResponseNotFound(f"{filename} not found in Frontend directory.")

def serve_index(request):
    return serve_file_from_frontend('index.html', 'text/html')

def serve_hotels(request):
    return serve_file_from_frontend('hotels.html', 'text/html')

def serve_rooms(request):
    return serve_file_from_frontend('rooms.html', 'text/html')

def serve_booking(request):
    return serve_file_from_frontend('booking.html', 'text/html')

def serve_payment(request):
    return serve_file_from_frontend('payment.html', 'text/html')

def serve_dashboard(request):
    return serve_file_from_frontend('dashboard.html', 'text/html')

def serve_css(request):
    return serve_file_from_frontend('style.css', 'text/css')

def serve_js(request):
    return serve_file_from_frontend('script.js', 'application/javascript')

def serve_image(request, filename):
    return serve_file_from_frontend(os.path.join('images', filename), 'image/png')


# --- HELPERS ---
def get_json_payload(request):
    if not request.body:
        return None, "Empty request body"
    try:
        return json.loads(request.body), None
    except json.JSONDecodeError:
        return None, "Invalid JSON structure"


# ==========================================
# MODULE 1: HOTEL MANAGEMENT API VIEW
# ==========================================

@csrf_exempt
@require_http_methods(["GET"])
def get_hotels(request):
    try:
        cursor = hotels_collection.find({}, {"_id": 0})
        hotels = list(cursor.sort("hotel_id", 1))
        return JsonResponse(hotels, safe=False)
    except Exception as e:
        return JsonResponse({"error": f"Failed to fetch hotels: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def add_hotel(request):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
    
    required_fields = ["hotel_id", "hotel_name", "location", "city", "rating", "contact", "email"]
    for field in required_fields:
        if field not in payload or payload[field] is None:
            return JsonResponse({"error": f"Field '{field}' is required"}, status=400)
            
    try:
        hotel_id = int(payload["hotel_id"])
        rating = float(payload["rating"])
    except (ValueError, TypeError):
        return JsonResponse({"error": "hotel_id must be integer, rating must be a number"}, status=400)
        
    hotel_name = str(payload["hotel_name"]).strip()
    location = str(payload["location"]).strip()
    city = str(payload["city"]).strip()
    contact = str(payload["contact"]).strip()
    email = str(payload["email"]).strip()
    
    if not hotel_name or not location or not city or not contact or not email:
        return JsonResponse({"error": "Fields cannot be blank"}, status=400)
        
    if hotels_collection.find_one({"hotel_id": hotel_id}):
        return JsonResponse({"error": f"Hotel with ID {hotel_id} already exists"}, status=409)
        
    hotel = {
        "hotel_id": hotel_id,
        "hotel_name": hotel_name,
        "location": location,
        "city": city,
        "rating": rating,
        "contact": contact,
        "email": email
    }
    
    hotels_collection.insert_one(hotel)
    hotel.pop("_id", None)
    return JsonResponse({"success": "Hotel added successfully", "hotel": hotel}, status=201)


@csrf_exempt
@require_http_methods(["PUT"])
def update_hotel(request, hotel_id):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    existing = hotels_collection.find_one({"hotel_id": hotel_id})
    if not existing:
        return JsonResponse({"error": f"Hotel with ID {hotel_id} not found"}, status=404)
        
    update_data = {}
    if "hotel_name" in payload:
        update_data["hotel_name"] = str(payload["hotel_name"]).strip()
    if "location" in payload:
        update_data["location"] = str(payload["location"]).strip()
    if "city" in payload:
        update_data["city"] = str(payload["city"]).strip()
    if "rating" in payload:
        try:
            update_data["rating"] = float(payload["rating"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "rating must be a number"}, status=400)
    if "contact" in payload:
        update_data["contact"] = str(payload["contact"]).strip()
    if "email" in payload:
        update_data["email"] = str(payload["email"]).strip()
        
    if update_data:
        hotels_collection.update_one({"hotel_id": hotel_id}, {"$set": update_data})
        
    updated_hotel = hotels_collection.find_one({"hotel_id": hotel_id}, {"_id": 0})
    return JsonResponse({"success": "Hotel updated successfully", "hotel": updated_hotel}, status=200)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_hotel(request, hotel_id):
    existing = hotels_collection.find_one({"hotel_id": hotel_id})
    if not existing:
        return JsonResponse({"error": f"Hotel with ID {hotel_id} not found"}, status=404)
        
    hotels_collection.delete_one({"hotel_id": hotel_id})
    return JsonResponse({"success": f"Hotel with ID {hotel_id} deleted successfully"}, status=200)


# ==========================================
# MODULE 2: ROOM MANAGEMENT API VIEW
# ==========================================

@csrf_exempt
@require_http_methods(["GET"])
def get_rooms(request):
    try:
        cursor = rooms_collection.find({}, {"_id": 0})
        rooms = list(cursor.sort("room_id", 1))
        return JsonResponse(rooms, safe=False)
    except Exception as e:
        return JsonResponse({"error": f"Failed to fetch rooms: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def add_room(request):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    required_fields = ["room_id", "hotel_name", "room_number", "room_type", "price", "capacity", "status"]
    for field in required_fields:
        if field not in payload or payload[field] is None:
            return JsonResponse({"error": f"Field '{field}' is required"}, status=400)
            
    try:
        room_id = int(payload["room_id"])
        room_number = int(payload["room_number"])
        price = float(payload["price"])
        capacity = int(payload["capacity"])
    except (ValueError, TypeError):
        return JsonResponse({"error": "room_id, room_number, capacity must be integers; price must be a number"}, status=400)
        
    hotel_name = str(payload["hotel_name"]).strip()
    room_type = str(payload["room_type"]).strip()
    status = str(payload["status"]).strip()
    
    if not hotel_name or not room_type or not status:
        return JsonResponse({"error": "Fields cannot be blank"}, status=400)
        
    if rooms_collection.find_one({"room_id": room_id}):
        return JsonResponse({"error": f"Room with ID {room_id} already exists"}, status=409)
        
    room = {
        "room_id": room_id,
        "hotel_name": hotel_name,
        "room_number": room_number,
        "room_type": room_type,
        "price": price,
        "capacity": capacity,
        "status": status
    }
    
    rooms_collection.insert_one(room)
    room.pop("_id", None)
    return JsonResponse({"success": "Room added successfully", "room": room}, status=201)


@csrf_exempt
@require_http_methods(["PUT"])
def update_room(request, room_id):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    existing = rooms_collection.find_one({"room_id": room_id})
    if not existing:
        return JsonResponse({"error": f"Room with ID {room_id} not found"}, status=404)
        
    update_data = {}
    if "hotel_name" in payload:
        update_data["hotel_name"] = str(payload["hotel_name"]).strip()
    if "room_number" in payload:
        try:
            update_data["room_number"] = int(payload["room_number"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "room_number must be integer"}, status=400)
    if "room_type" in payload:
        update_data["room_type"] = str(payload["room_type"]).strip()
    if "price" in payload:
        try:
            update_data["price"] = float(payload["price"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "price must be a number"}, status=400)
    if "capacity" in payload:
        try:
            update_data["capacity"] = int(payload["capacity"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "capacity must be integer"}, status=400)
    if "status" in payload:
        update_data["status"] = str(payload["status"]).strip()
        
    if update_data:
        rooms_collection.update_one({"room_id": room_id}, {"$set": update_data})
        
    updated_room = rooms_collection.find_one({"room_id": room_id}, {"_id": 0})
    return JsonResponse({"success": "Room updated successfully", "room": updated_room}, status=200)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_room(request, room_id):
    existing = rooms_collection.find_one({"room_id": room_id})
    if not existing:
        return JsonResponse({"error": f"Room with ID {room_id} not found"}, status=404)
        
    rooms_collection.delete_one({"room_id": room_id})
    return JsonResponse({"success": f"Room with ID {room_id} deleted successfully"}, status=200)


# ==========================================
# MODULE 3: CUSTOMER MANAGEMENT API VIEW
# ==========================================

@csrf_exempt
@require_http_methods(["GET"])
def get_customers(request):
    try:
        cursor = customers_collection.find({}, {"_id": 0})
        customers = list(cursor.sort("customer_id", 1))
        return JsonResponse(customers, safe=False)
    except Exception as e:
        return JsonResponse({"error": f"Failed to fetch customers: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def add_customer(request):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    required_fields = ["customer_id", "full_name", "email", "phone", "city", "address"]
    for field in required_fields:
        if field not in payload or payload[field] is None:
            return JsonResponse({"error": f"Field '{field}' is required"}, status=400)
            
    try:
        customer_id = int(payload["customer_id"])
    except (ValueError, TypeError):
        return JsonResponse({"error": "customer_id must be an integer"}, status=400)
        
    full_name = str(payload["full_name"]).strip()
    email = str(payload["email"]).strip()
    phone = str(payload["phone"]).strip()
    city = str(payload["city"]).strip()
    address = str(payload["address"]).strip()
    
    if not full_name or not email or not phone or not city or not address:
        return JsonResponse({"error": "Fields cannot be blank"}, status=400)
        
    if customers_collection.find_one({"customer_id": customer_id}):
        return JsonResponse({"error": f"Customer with ID {customer_id} already exists"}, status=409)
        
    customer = {
        "customer_id": customer_id,
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "city": city,
        "address": address
    }
    
    customers_collection.insert_one(customer)
    customer.pop("_id", None)
    return JsonResponse({"success": "Customer added successfully", "customer": customer}, status=201)


@csrf_exempt
@require_http_methods(["PUT"])
def update_customer(request, customer_id):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    existing = customers_collection.find_one({"customer_id": customer_id})
    if not existing:
        return JsonResponse({"error": f"Customer with ID {customer_id} not found"}, status=404)
        
    update_data = {}
    if "full_name" in payload:
        update_data["full_name"] = str(payload["full_name"]).strip()
    if "email" in payload:
        update_data["email"] = str(payload["email"]).strip()
    if "phone" in payload:
        update_data["phone"] = str(payload["phone"]).strip()
    if "city" in payload:
        update_data["city"] = str(payload["city"]).strip()
    if "address" in payload:
        update_data["address"] = str(payload["address"]).strip()
        
    if update_data:
        customers_collection.update_one({"customer_id": customer_id}, {"$set": update_data})
        
    updated_customer = customers_collection.find_one({"customer_id": customer_id}, {"_id": 0})
    return JsonResponse({"success": "Customer updated successfully", "customer": updated_customer}, status=200)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_customer(request, customer_id):
    existing = customers_collection.find_one({"customer_id": customer_id})
    if not existing:
        return JsonResponse({"error": f"Customer with ID {customer_id} not found"}, status=404)
        
    customers_collection.delete_one({"customer_id": customer_id})
    return JsonResponse({"success": f"Customer with ID {customer_id} deleted successfully"}, status=200)


# ==========================================
# MODULE 4: BOOKING MANAGEMENT API VIEW
# ==========================================

@csrf_exempt
@require_http_methods(["GET"])
def get_bookings(request):
    try:
        cursor = bookings_collection.find({}, {"_id": 0})
        bookings = list(cursor.sort("booking_id", 1))
        return JsonResponse(bookings, safe=False)
    except Exception as e:
        return JsonResponse({"error": f"Failed to fetch bookings: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def add_booking(request):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    required_fields = ["booking_id", "customer_name", "hotel_name", "room_number", "check_in", "check_out", "total_amount", "booking_status"]
    for field in required_fields:
        if field not in payload or payload[field] is None:
            return JsonResponse({"error": f"Field '{field}' is required"}, status=400)
            
    try:
        booking_id = int(payload["booking_id"])
        room_number = int(payload["room_number"])
        total_amount = float(payload["total_amount"])
    except (ValueError, TypeError):
        return JsonResponse({"error": "booking_id, room_number must be integers; total_amount must be a number"}, status=400)
        
    customer_name = str(payload["customer_name"]).strip()
    hotel_name = str(payload["hotel_name"]).strip()
    check_in = str(payload["check_in"]).strip()
    check_out = str(payload["check_out"]).strip()
    booking_status = str(payload["booking_status"]).strip()
    
    if not customer_name or not hotel_name or not check_in or not check_out or not booking_status:
        return JsonResponse({"error": "Fields cannot be blank"}, status=400)
        
    if bookings_collection.find_one({"booking_id": booking_id}):
        return JsonResponse({"error": f"Booking with ID {booking_id} already exists"}, status=409)
        
    # Standard Flow Logic: Find room and update status to 'Booked' if booking confirmed
    room = rooms_collection.find_one({"hotel_name": hotel_name, "room_number": room_number})
    if room and booking_status == "Confirmed":
        rooms_collection.update_one({"room_id": room["room_id"]}, {"$set": {"status": "Booked"}})
        
    booking = {
        "booking_id": booking_id,
        "customer_name": customer_name,
        "hotel_name": hotel_name,
        "room_number": room_number,
        "check_in": check_in,
        "check_out": check_out,
        "total_amount": total_amount,
        "booking_status": booking_status
    }
    
    bookings_collection.insert_one(booking)
    booking.pop("_id", None)
    return JsonResponse({"success": "Booking created successfully", "booking": booking}, status=201)


@csrf_exempt
@require_http_methods(["PUT"])
def update_booking(request, booking_id):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    existing = bookings_collection.find_one({"booking_id": booking_id})
    if not existing:
        return JsonResponse({"error": f"Booking with ID {booking_id} not found"}, status=404)
        
    update_data = {}
    if "customer_name" in payload:
        update_data["customer_name"] = str(payload["customer_name"]).strip()
    if "hotel_name" in payload:
        update_data["hotel_name"] = str(payload["hotel_name"]).strip()
    if "room_number" in payload:
        try:
            update_data["room_number"] = int(payload["room_number"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "room_number must be integer"}, status=400)
    if "check_in" in payload:
        update_data["check_in"] = str(payload["check_in"]).strip()
    if "check_out" in payload:
        update_data["check_out"] = str(payload["check_out"]).strip()
    if "total_amount" in payload:
        try:
            update_data["total_amount"] = float(payload["total_amount"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "total_amount must be a number"}, status=400)
    if "booking_status" in payload:
        status_val = str(payload["booking_status"]).strip()
        update_data["booking_status"] = status_val
        
        # If booking status changes, update the room's status
        hotel_name = payload.get("hotel_name", existing["hotel_name"])
        room_number = payload.get("room_number", existing["room_number"])
        room = rooms_collection.find_one({"hotel_name": hotel_name, "room_number": room_number})
        if room:
            if status_val == "Cancelled":
                rooms_collection.update_one({"room_id": room["room_id"]}, {"$set": {"status": "Available"}})
            elif status_val == "Confirmed":
                rooms_collection.update_one({"room_id": room["room_id"]}, {"$set": {"status": "Booked"}})
        
    if update_data:
        bookings_collection.update_one({"booking_id": booking_id}, {"$set": update_data})
        
    updated_booking = bookings_collection.find_one({"booking_id": booking_id}, {"_id": 0})
    return JsonResponse({"success": "Booking updated successfully", "booking": updated_booking}, status=200)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_booking(request, booking_id):
    existing = bookings_collection.find_one({"booking_id": booking_id})
    if not existing:
        return JsonResponse({"error": f"Booking with ID {booking_id} not found"}, status=404)
        
    # Free up room if booking is deleted
    hotel_name = existing.get("hotel_name")
    room_number = existing.get("room_number")
    room = rooms_collection.find_one({"hotel_name": hotel_name, "room_number": room_number})
    if room:
        rooms_collection.update_one({"room_id": room["room_id"]}, {"$set": {"status": "Available"}})
        
    bookings_collection.delete_one({"booking_id": booking_id})
    return JsonResponse({"success": f"Booking with ID {booking_id} deleted successfully"}, status=200)


# ==========================================
# MODULE 5: PAYMENT MANAGEMENT API VIEW
# ==========================================

@csrf_exempt
@require_http_methods(["GET"])
def get_payments(request):
    try:
        cursor = payments_collection.find({}, {"_id": 0})
        payments = list(cursor.sort("payment_id", 1))
        return JsonResponse(payments, safe=False)
    except Exception as e:
        return JsonResponse({"error": f"Failed to fetch payments: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def add_payment(request):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    required_fields = ["payment_id", "booking_id", "customer_name", "amount", "payment_method", "payment_status"]
    for field in required_fields:
        if field not in payload or payload[field] is None:
            return JsonResponse({"error": f"Field '{field}' is required"}, status=400)
            
    try:
        payment_id = int(payload["payment_id"])
        booking_id = int(payload["booking_id"])
        amount = float(payload["amount"])
    except (ValueError, TypeError):
        return JsonResponse({"error": "payment_id, booking_id must be integers; amount must be a number"}, status=400)
        
    customer_name = str(payload["customer_name"]).strip()
    payment_method = str(payload["payment_method"]).strip()
    payment_status = str(payload["payment_status"]).strip()
    
    if not customer_name or not payment_method or not payment_status:
        return JsonResponse({"error": "Fields cannot be blank"}, status=400)
        
    if payments_collection.find_one({"payment_id": payment_id}):
        return JsonResponse({"error": f"Payment with ID {payment_id} already exists"}, status=409)
        
    # Update Booking Status based on payment success
    if payment_status == "Success":
        bookings_collection.update_one({"booking_id": booking_id}, {"$set": {"booking_status": "Confirmed"}})
        
    payment = {
        "payment_id": payment_id,
        "booking_id": booking_id,
        "customer_name": customer_name,
        "amount": amount,
        "payment_method": payment_method,
        "payment_status": payment_status
    }
    
    payments_collection.insert_one(payment)
    payment.pop("_id", None)
    return JsonResponse({"success": "Payment stored successfully", "payment": payment}, status=201)


@csrf_exempt
@require_http_methods(["PUT"])
def update_payment(request, payment_id):
    payload, err = get_json_payload(request)
    if err:
        return JsonResponse({"error": err}, status=400)
        
    existing = payments_collection.find_one({"payment_id": payment_id})
    if not existing:
        return JsonResponse({"error": f"Payment with ID {payment_id} not found"}, status=404)
        
    update_data = {}
    if "booking_id" in payload:
        try:
            update_data["booking_id"] = int(payload["booking_id"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "booking_id must be integer"}, status=400)
    if "customer_name" in payload:
        update_data["customer_name"] = str(payload["customer_name"]).strip()
    if "amount" in payload:
        try:
            update_data["amount"] = float(payload["amount"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "amount must be a number"}, status=400)
    if "payment_method" in payload:
        update_data["payment_method"] = str(payload["payment_method"]).strip()
    if "payment_status" in payload:
        status_val = str(payload["payment_status"]).strip()
        update_data["payment_status"] = status_val
        
        # Reflect payment status updates in booking status
        booking_id = payload.get("booking_id", existing["booking_id"])
        if status_val == "Success":
            bookings_collection.update_one({"booking_id": booking_id}, {"$set": {"booking_status": "Confirmed"}})
        elif status_val == "Failed":
            bookings_collection.update_one({"booking_id": booking_id}, {"$set": {"booking_status": "Cancelled"}})
            
    if update_data:
        payments_collection.update_one({"payment_id": payment_id}, {"$set": update_data})
        
    updated_payment = payments_collection.find_one({"payment_id": payment_id}, {"_id": 0})
    return JsonResponse({"success": "Payment updated successfully", "payment": updated_payment}, status=200)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_payment(request, payment_id):
    existing = payments_collection.find_one({"payment_id": payment_id})
    if not existing:
        return JsonResponse({"error": f"Payment with ID {payment_id} not found"}, status=404)
        
    payments_collection.delete_one({"payment_id": payment_id})
    return JsonResponse({"success": f"Payment with ID {payment_id} deleted successfully"}, status=200)
