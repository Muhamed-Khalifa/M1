from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.home, name='home'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('register/', views.register, name='register'),
    #----------------------------------
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    #----------------------------------
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('verify-email/<uidb64>/<token>/', views.verify_email, name='verify_email'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),
    #--------------------------
    path('product/<int:product_id>/review/', views.add_review, name='add_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    #--------------------------
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:cart_id>/', views.cart_remove, name='cart_remove'),
    path('cart/update/<int:cart_id>/', views.cart_update, name='cart_update'),
    path('cart/', views.cart_detail, name='cart_detail'),
    
]