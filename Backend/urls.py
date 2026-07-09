from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    # Admin Panel
    path('admin/', admin.site.urls),

    # Frontend Assets Serving
    path('', views.serve_index, name='index'),
    path('index.html', views.serve_index, name='index_html'),
    path('hotels.html', views.serve_hotels, name='serve_hotels'),
    path('rooms.html', views.serve_rooms, name='serve_rooms'),
    path('booking.html', views.serve_booking, name='serve_booking'),
    path('payment.html', views.serve_payment, name='serve_payment'),
    path('dashboard.html', views.serve_dashboard, name='serve_dashboard'),
    path('style.css', views.serve_css, name='serve_style_css'),
    path('script.js', views.serve_js, name='serve_script_js'),
    path('images/<str:filename>', views.serve_image, name='serve_image'),

    # --- Hotel CRUD APIs ---
    path('hotels/add/', views.add_hotel, name='add_hotel'),
    path('hotels/', views.get_hotels, name='get_hotels'),
    path('hotels/update/<int:hotel_id>/', views.update_hotel, name='update_hotel'),
    path('hotels/delete/<int:hotel_id>/', views.delete_hotel, name='delete_hotel'),

    # --- Room CRUD APIs ---
    path('rooms/add/', views.add_room, name='add_room'),
    path('rooms/', views.get_rooms, name='get_rooms'),
    path('rooms/update/<int:room_id>/', views.update_room, name='update_room'),
    path('rooms/delete/<int:room_id>/', views.delete_room, name='delete_room'),

    # --- Customer CRUD APIs ---
    path('customers/add/', views.add_customer, name='add_customer'),
    path('customers/', views.get_customers, name='get_customers'),
    path('customers/update/<int:customer_id>/', views.update_customer, name='update_customer'),
    path('customers/delete/<int:customer_id>/', views.delete_customer, name='delete_customer'),

    # --- Booking CRUD APIs ---
    path('bookings/add/', views.add_booking, name='add_booking'),
    path('bookings/', views.get_bookings, name='get_bookings'),
    path('bookings/update/<int:booking_id>/', views.update_booking, name='update_booking'),
    path('bookings/delete/<int:booking_id>/', views.delete_booking, name='delete_booking'),

    # --- Payment CRUD APIs ---
    path('payments/add/', views.add_payment, name='add_payment'),
    path('payments/', views.get_payments, name='get_payments'),
    path('payments/update/<int:payment_id>/', views.update_payment, name='update_payment'),
    path('payments/delete/<int:payment_id>/', views.delete_payment, name='delete_payment'),
]
