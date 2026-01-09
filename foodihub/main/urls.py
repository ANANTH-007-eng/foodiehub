from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    path('menu/', views.menu, name='menu'),
    path('cart/', views.cart, name='cart'),
    path('contact/', views.contact_view, name='contact'),
    path('addres/',views.addres,name='addres'),
    path('add-to-cart/<int:food_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart, name='cart'),
    path('update-cart/<int:food_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('remove-from-cart/<int:food_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('payment/', views.payment_view, name='payment'),


]
