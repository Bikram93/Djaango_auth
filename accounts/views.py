import json
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.http import require_http_methods
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.tokens import default_token_generator
from .utils import send_activation_email

User = get_user_model()

# ==========================================
# 1. FRONTEND PAGE RENDERING CONTROLLERS
# ==========================================

@ensure_csrf_cookie
@csrf_exempt
def login_page(request):
    if request.method == 'POST':
        return login_api(request)
    return render(request, 'login.html')

@csrf_exempt
def register_page(request):
    if request.method == 'POST':
        return register_api(request)
    return render(request, 'register.html')

def dashboard_page(request):
    return render(request, 'dashboard.html')

# ==========================================
# 2. FUNCTIONAL AUTHENTICATION API ENDPOINTS
# ==========================================

@csrf_exempt
def register_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed. Use POST.'}, status=405)
    
    try:
        data = json.loads(request.body)
        email = data.get('email', '').strip()
        password = data.get('password', '')
        first_name = data.get('first_name', '').strip()
        role = data.get('role', 'customer')

        if not email or not password:
            return JsonResponse({'error': 'Email and password are required.'}, status=400)

        if User.objects.filter(email=email).exists():
            return JsonResponse({'error': 'Email is already registered.'}, status=400)
            
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            role=role,
            is_active=False  # User must verify via email
        )
        
        try:
            send_activation_email(user, request)
            email_notice = 'Check your email (or Mailtrap inbox) for activation link.'
        except Exception as mail_err:
            email_notice = f'Account created, but email could not be sent: {str(mail_err)}'

        return JsonResponse({
            'message': f'Registration successful! {email_notice}',
            'role': user.role
        }, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def activate_api(request, uidb64, token):
    try:
        user = User.objects.get(pk=uidb64)
        if default_token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            return HttpResponse("""
                <html>
                <body style="font-family: Arial; display:flex; justify-content:center; align-items:center; height:100vh; margin:0; background:#f4f7f6;">
                    <div style="background:#fff; padding:30px; border-radius:8px; box-shadow:0 4px 6px rgba(0,0,0,0.1); text-align:center;">
                        <h2 style="color:#28a745;">Account Activated Successfully!</h2>
                        <p>Your email has been verified. You can now log into your account.</p>
                        <a href="/login/" style="display:inline-block; padding:10px 20px; background:#007bff; color:#fff; text-decoration:none; border-radius:4px;">Go to Login</a>
                    </div>
                </body>
                </html>
            """)
        return JsonResponse({'error': 'Invalid or expired activation link.'}, status=400)
    except User.DoesNotExist:
        return JsonResponse({'error': 'User profile record not found.'}, status=404)

@csrf_exempt
def login_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed. Use POST.'}, status=405)

    try:
        data = json.loads(request.body)
        email = data.get('email', '').strip()
        password = data.get('password', '')

        if not email or not password:
            return JsonResponse({'error': 'Email and password are required.'}, status=400)

        # 1. Check if user exists and is inactive (so we give a clear error)
        existing_user = User.objects.filter(email=email).first()
        if existing_user and existing_user.check_password(password) and not existing_user.is_active:
            return JsonResponse({'error': 'Please activate your account via email before logging in.'}, status=403)

        # 2. Authenticate active user
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return JsonResponse({
                'message': 'Authentication successful.',
                'role': user.role,
                'redirect': '/dashboard/'
            }, status=200)

        return JsonResponse({'error': 'Invalid email or password.'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
def logout_api(request):
    logout(request)
    return JsonResponse({'message': 'Session cleared successfully.'}, status=200)

# ==========================================
# 3. ROLE-PROTECTED DASHBOARD VIEWS
# ==========================================

def api_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Session expired. Access Denied.'}, status=401)
        return view_func(request, *args, **kwargs)
    return wrapper

@api_login_required
def customer_dashboard_api(request):
    return JsonResponse({'message': f'Active Profile: {request.user.email}. Access level: Customer.'})

@api_login_required
def seller_dashboard_api(request):
    if request.user.role != 'seller':
        return JsonResponse({'error': 'Access Denied: Sellers account required.'}, status=403)
    return JsonResponse({'message': f'Active Profile: {request.user.email}. Access level: Vendor/Seller.'})
