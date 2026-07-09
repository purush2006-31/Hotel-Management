import os
import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# Use MONGO_URI environment variable if available, otherwise fallback to local MongoDB
# Standard local MongoDB or Atlas URL
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")

client = None
db = None

# Global references for Collections
hotels_collection = None
rooms_collection = None
customers_collection = None
bookings_collection = None
payments_collection = None

# Sample Initial Data
initial_hotels = [
    {
        "hotel_id": 101,
        "hotel_name": "Grand Palace",
        "location": "MG Road",
        "city": "Bangalore",
        "rating": 4.5,
        "contact": "9876543210",
        "email": "grand@gmail.com"
    },
    {
        "hotel_id": 102,
        "hotel_name": "Sea Breeze Resort",
        "location": "Beach Road",
        "city": "Goa",
        "rating": 4.8,
        "contact": "9876543211",
        "email": "seabreeze@gmail.com"
    },
    {
        "hotel_id": 103,
        "hotel_name": "Himalayan Retreat",
        "location": "Mall Road",
        "city": "Manali",
        "rating": 4.2,
        "contact": "9876543212",
        "email": "himalayan@gmail.com"
    },
    {
        "hotel_id": 104,
        "hotel_name": "Royal Palace",
        "location": "Amber Road",
        "city": "Jaipur",
        "rating": 4.7,
        "contact": "9876543213",
        "email": "royaljaipur@gmail.com"
    },
    {
        "hotel_id": 105,
        "hotel_name": "Gateway Hotel",
        "location": "Marine Drive",
        "city": "Mumbai",
        "rating": 4.6,
        "contact": "9876543214",
        "email": "gatewaymumbai@gmail.com"
    },
    {
        "hotel_id": 106,
        "hotel_name": "Tech Park Inn",
        "location": "HITEC City",
        "city": "Hyderabad",
        "rating": 4.4,
        "contact": "9876543215",
        "email": "techpark@gmail.com"
    },
    {
        "hotel_id": 107,
        "hotel_name": "Green Valley Resort",
        "location": "Forest Hills",
        "city": "Ooty",
        "rating": 4.5,
        "contact": "9876543216",
        "email": "greenvalley@gmail.com"
    },
    {
        "hotel_id": 108,
        "hotel_name": "Grand Hyatt",
        "location": "Vasant Kunj",
        "city": "Delhi",
        "rating": 4.9,
        "contact": "9876543217",
        "email": "hyattdelhi@gmail.com"
    }
]

initial_rooms = [
    {
        "room_id": 201,
        "hotel_name": "Grand Palace",
        "room_number": 301,
        "room_type": "Deluxe",
        "price": 3500.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 202,
        "hotel_name": "Grand Palace",
        "room_number": 302,
        "room_type": "Suite",
        "price": 6000.0,
        "capacity": 4,
        "status": "Booked"
    },
    {
        "room_id": 203,
        "hotel_name": "Sea Breeze Resort",
        "room_number": 101,
        "room_type": "Standard",
        "price": 2500.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 204,
        "hotel_name": "Sea Breeze Resort",
        "room_number": 102,
        "room_type": "Deluxe",
        "price": 4500.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 205,
        "hotel_name": "Himalayan Retreat",
        "room_number": 201,
        "room_type": "Standard",
        "price": 2000.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 206,
        "hotel_name": "Royal Palace",
        "room_number": 101,
        "room_type": "Deluxe",
        "price": 4000.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 207,
        "hotel_name": "Royal Palace",
        "room_number": 102,
        "room_type": "Suite",
        "price": 7000.0,
        "capacity": 4,
        "status": "Available"
    },
    {
        "room_id": 208,
        "hotel_name": "Gateway Hotel",
        "room_number": 501,
        "room_type": "Deluxe",
        "price": 5000.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 209,
        "hotel_name": "Tech Park Inn",
        "room_number": 401,
        "room_type": "Standard",
        "price": 3000.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 210,
        "hotel_name": "Green Valley Resort",
        "room_number": 101,
        "room_type": "Standard",
        "price": 2800.0,
        "capacity": 2,
        "status": "Available"
    },
    {
        "room_id": 211,
        "hotel_name": "Grand Hyatt",
        "room_number": 701,
        "room_type": "Suite",
        "price": 9500.0,
        "capacity": 4,
        "status": "Available"
    }
]

initial_customers = [
    {
        "customer_id": 501,
        "full_name": "Rahul Sharma",
        "email": "rahul@gmail.com",
        "phone": "9876543210",
        "city": "Hyderabad",
        "address": "KPHB Colony"
    },
    {
        "customer_id": 502,
        "full_name": "Priya Patel",
        "email": "priya@gmail.com",
        "phone": "9988776655",
        "city": "Mumbai",
        "address": "Andheri West"
    }
]

initial_bookings = [
    {
        "booking_id": 9001,
        "customer_name": "Rahul Sharma",
        "hotel_name": "Grand Palace",
        "room_number": 302,
        "check_in": "2026-08-01",
        "check_out": "2026-08-03",
        "total_amount": 12000.0,
        "booking_status": "Confirmed"
    }
]

initial_payments = [
    {
        "payment_id": 7001,
        "booking_id": 9001,
        "customer_name": "Rahul Sharma",
        "amount": 12000.0,
        "payment_method": "UPI",
        "payment_status": "Success"
    }
]

try:
    # Set a 2-second selection timeout to fail fast if MongoDB is unavailable
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    # Check connection
    client.admin.command('ping')
    
    db = client["hotel_booking_db"]
    hotels_collection = db["hotels"]
    rooms_collection = db["rooms"]
    customers_collection = db["customers"]
    bookings_collection = db["bookings"]
    payments_collection = db["payments"]
    
    # Pre-populate empty DB with initial test data to match project specifications
    if hotels_collection.count_documents({}) == 0:
        hotels_collection.insert_many(initial_hotels)
    if rooms_collection.count_documents({}) == 0:
        rooms_collection.insert_many(initial_rooms)
    if customers_collection.count_documents({}) == 0:
        customers_collection.insert_many(initial_customers)
    if bookings_collection.count_documents({}) == 0:
        bookings_collection.insert_many(initial_bookings)
    if payments_collection.count_documents({}) == 0:
        payments_collection.insert_many(initial_payments)
        
    print("\n" + "=" * 60)
    print(">>> DATABASE STATUS: Successfully connected to MongoDB.")
    print(">>> URI:", MONGO_URI)
    print("=" * 60 + "\n")
except Exception as e:
    print("\n" + "!" * 60)
    print(">>> DATABASE STATUS: Could not connect to MongoDB.")
    print(">>> Error:", str(e))
    print(">>> Falling back to an in-memory Mock Database for testing.")
    print("!" * 60 + "\n")
    
    class MockCursor(list):
        """Mock cursor to support PyMongo sort method chaining."""
        def sort(self, field, direction=1):
            super().sort(key=lambda x: x.get(field) or 0, reverse=(direction == -1))
            return self

    class MockCollection:
        def __init__(self, data, key_field):
            self.data = data
            self.key_field = key_field

        def find(self, query=None, projection=None):
            results = []
            for doc in self.data:
                match = True
                if query:
                    for k, v in query.items():
                        # Basic filtering
                        if doc.get(k) != v:
                            match = False
                            break
                if match:
                    results.append(dict(doc))
            return MockCursor(results)

        def find_one(self, query, projection=None):
            for doc in self.data:
                match = True
                for k, v in query.items():
                    if doc.get(k) != v:
                        match = False
                        break
                if match:
                    return dict(doc)
            return None

        def insert_one(self, doc):
            self.data.append(dict(doc))
            return type('InsertResult', (), {'inserted_id': doc.get(self.key_field)})()

        def update_one(self, query, update):
            for idx, doc in enumerate(self.data):
                match = True
                for k, v in query.items():
                    if doc.get(k) != v:
                        match = False
                        break
                if match:
                    for k, v in update.get('$set', {}).items():
                        self.data[idx][k] = v
                    return type('UpdateResult', (), {'modified_count': 1})()
            return type('UpdateResult', (), {'modified_count': 0})()

        def delete_one(self, query):
            for idx, doc in enumerate(self.data):
                match = True
                for k, v in query.items():
                    if doc.get(k) != v:
                        match = False
                        break
                if match:
                    self.data.pop(idx)
                    return type('DeleteResult', (), {'deleted_count': 1})()
            return type('DeleteResult', (), {'deleted_count': 0})()

    hotels_collection = MockCollection(initial_hotels, "hotel_id")
    rooms_collection = MockCollection(initial_rooms, "room_id")
    customers_collection = MockCollection(initial_customers, "customer_id")
    bookings_collection = MockCollection(initial_bookings, "booking_id")
    payments_collection = MockCollection(initial_payments, "payment_id")
