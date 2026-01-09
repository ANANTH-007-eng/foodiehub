from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Food, Order, OrderItem
from.models import Contact
from .models import Payment
from django.db.models import Q
from django.contrib import messages


def home(request):
    return render(request, 'home.html')


def login_view(request):
    if request.method == "POST":
        user = authenticate(
            username=request.POST['username'],
            password=request.POST['password']
        )
        if user:
            login(request, user)
            return redirect('menu')
        return render(request, 'login.html', {'error': 'Invalid login'})
    return render(request, 'login.html')
#-----------------------------------------------------------------------------------------------

def register(request):
    if request.method == "POST":
        if request.POST['password'] != request.POST['confirm_password']:
            return render(request, 'register.html', {'error': 'Password mismatch'})

        User.objects.create_user(
            username=request.POST['username'],
            email=request.POST['email'],
            password=request.POST['password']
        )
        return redirect('login')
    return render(request, 'register.html')

#----------------------------------------------------------------------------------------------
def logout_view(request):
    logout(request)
    return redirect('login')
#-----------------------------------------------------------------------------------------

@login_required(login_url='login')
def menu(request):
    foods = Food.objects.filter(available=True)
    return render(request, 'menu.html', {'foods': foods})


# ---------------- CART ---------------- #

@login_required
def add_to_cart(request, food_id):
    food = get_object_or_404(Food, id=food_id)

    cart = request.session.get('cart', {})

    if str(food_id) in cart:
        cart[str(food_id)]['quantity'] += 1
    else:
        cart[str(food_id)] = {
            'name': food.name,
            'price': float(food.price),
            'quantity': 1,
            'image': food.image.url if food.image else ''
        }

    request.session['cart'] = cart
    return redirect('cart')


@login_required
def cart(request):
    cart = request.session.get('cart', {})
    total = 0

    for item in cart.values():
        total += item['price'] * item['quantity']

    return render(request, 'cart.html', {
        'cart': cart,
        'total': total
    })


@login_required
def update_cart(request, food_id, action):
    cart = request.session.get('cart', {})
    food_id = str(food_id)

    if food_id in cart:
        if action == 'increase':
            cart[food_id]['quantity'] += 1
        elif action == 'decrease':
            cart[food_id]['quantity'] -= 1
            if cart[food_id]['quantity'] <= 0:
                del cart[food_id]

    request.session['cart'] = cart
    return redirect('cart')


@login_required
def remove_from_cart(request, food_id):
    cart = request.session.get('cart', {})
    food_id = str(food_id)

    if food_id in cart:
        del cart[food_id]

    request.session['cart'] = cart
    return redirect('cart')

# ---------------- ORDER + PAYMENT ---------------- #

@login_required(login_url='login')
def place_order(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')

    total = sum(item['price'] * item['quantity'] for item in cart.values())

    if request.method == "POST":
        address = request.POST.get('address')

        # ✅ Order create
        order = Order.objects.create(
            user=request.user,
            address=address,
            total_price=total
        )

        # ✅ Order items save
        for food_id, item in cart.items():
            OrderItem.objects.create(
                order=order,
                food_id=food_id,
                price=item['price'],
                quantity=item['quantity']
            )

        request.session['cart'] = {}
        return redirect('payment')

    return render(request, 'place_order.html', {'total': total})


# @login_required(login_url='login')
# def payment(request):
#     return render(request, 'payment.html')


def addres(request):
    return render(request, 'addres.html')


def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')  # correct name

        # Save to database
        Contact.objects.create(
            name=name,
            email=email,
            message=message
        )

        messages.success(request, "Your message has been sent successfully")
        return redirect('contact')

    return render(request, 'contact.html')

@login_required
def payment_view(request):
    if request.method == "POST":
        name = request.POST.get('name')
        address = request.POST.get('address')
        amount = request.POST.get('amount')
        method = request.POST.get('method')

        Payment.objects.create(
            user=request.user,
            name=name,
            address=address,
            amount=amount,
            method=method
        )

        return redirect('home')  # or success page

    return render(request, 'payment.html')

def cart_view(request):
    cart = request.session.get('cart', {})
    total = 0

    for item in cart.values():
        total += item['price'] * item['quantity']

    # store total in session
    request.session['cart_total'] = total

    return render(request, 'cart.html', {
        'cart': cart,
        'total': total
    })

def payment(request):
    total = request.session.get('cart_total', 0)

    if request.method == "POST":
        name = request.POST['name']
        address = request.POST['address']
        method = request.POST['method']

        Order.objects.create(
            name=name,
            address=address,
            amount=total,
            payment_method=method
        )

        # cart clear
        request.session['cart'] = {}
        request.session['cart_total'] = 0

        return redirect('home')

    return render(request, 'payment.html', {'total': total})

# ------search-----------------#

def menu(request):
    query = request.GET.get('q')
    foods = Food.objects.filter(available=True)

    if query:
        foods = foods.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    return render(request, 'menu.html', {
        'foods': foods
    })