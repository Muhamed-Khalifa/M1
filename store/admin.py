from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Category, Product, Review, Cart, User

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Review)
admin.site.register(Cart)
admin.site.register(User, UserAdmin)