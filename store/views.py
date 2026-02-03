from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils.encoding import force_str, force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.http import JsonResponse
from .models import Product, Category, Review, Cart, User
from .forms import (
    UserRegistrationForm, 
    UserLoginForm, 
    ProfileUpdateForm,
    ProductForm,
    ReviewForm,
    CartAddForm
)
from .tokens import email_verification_token, account_activation_token

def home(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    return render(request, 'store/home.html', {
        'products': products,
        #-------------------
        'categories': categories,
    })

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.all()
    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
    })

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()

            current_site = get_current_site(request)
            mail_subject = 'Activate your account'
            message = render_to_string('store/activation_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': account_activation_token.make_token(user),
            })
            send_mail(
                mail_subject,
                message,
                'noreply@yourdomain.com',
                [user.email],
                fail_silently=False,
            )

            messages.success(request, 'Account created successfully! Please check your email to activate your account.')
            return redirect('store:login')
    else:
        form = UserRegistrationForm()
    return render(request, 'store/register.html', {'form': form})

def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'Your account has been activated successfully! You can now login.')
        return redirect('store:login')
    else:
        messages.error(request, 'Invalid activation link!')
        return redirect('store:home')

def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    if user is not None and email_verification_token.check_token(user, token):
        user.email_verified = True
        user.save()
        messages.success(request, 'Your account has been verified successfully! You can now login.')
        return redirect('store:login')
    else:
        messages.error(request, 'Invalid or expired verification link!')
        return redirect('store:home')

def user_login(request):
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, f'Welcome {username}!')
                    return redirect('store:home')
                else:
                    messages.error(request, 'Account is not active! Please activate your account via email.')
            else:
                messages.error(request, 'Invalid username or password!')
    else:
        form = UserLoginForm()
    return render(request, 'store/login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('store:home')

@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('store:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    
    user_products = Product.objects.filter(created_by=request.user)
    return render(request, 'store/profile.html', {
        'form': form,
        'user_products': user_products,
    })

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.save()
            return redirect('store:profile')
    else:
        form = ProductForm()
    return render(request, 'store/product_form.html', {'form': form})

@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, created_by=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('store:profile')
    else:
        form = ProductForm(instance=product)
    return render(request, 'store/product_form.html', {'form': form})

@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, created_by=request.user)
    if request.method == 'POST':
        product.delete()
        return redirect('store:profile')
    return render(request, 'store/product_confirm_delete.html', {'product': product})

@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    existing_review = Review.objects.filter(user=request.user, product=product).first()
    
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=existing_review)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.product = product
            review.save()
            messages.success(request, 'Thank you for reviewing this product!')
            return redirect('store:product_detail', pk=product.id)
    else:
        form = ReviewForm(instance=existing_review)
    
    return render(request, 'store/review_form.html', {
        'form': form,
        'product': product,
        'existing_review': existing_review,
    })

@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    product_id = review.product.id
    review.delete()
    messages.success(request, 'Review deleted successfully.')
    return redirect('store:product_detail', pk=product_id)

@login_required
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    messages.success(request, 'Product added to cart successfully')
    return redirect('store:product_detail', pk=product_id)

@login_required
def cart_remove(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Product removed from cart successfully')
    return redirect('store:cart_detail')

@login_required
def cart_detail(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    total = sum(item.total_price() for item in cart_items)
    return render(request, 'store/cart_detail.html', {
        'cart_items': cart_items,
        'total': total,
    })

@login_required
def cart_update(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    if request.method == 'POST':
        form = CartAddForm(request.POST, instance=cart_item)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True})
    return JsonResponse({'success': False})