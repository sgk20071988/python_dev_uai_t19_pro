# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.conf import settings
from .models import CustomUser
from .forms import RegistrationForm, LoginForm
from .tokens import email_verification_token


def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Генерируем токен и uid
            uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
            token = email_verification_token.make_token(user)
            # Строим ссылку активации
            activation_url = request.build_absolute_uri(
                reverse('accounts:activate', kwargs={'uidb64': uidb64, 'token': token})
            )
            # Отправляем письмо
            send_mail(
                subject='Подтвердите ваш email',
                message=f'Здравствуйте!\n\nПерейдите по ссылке для активации аккаунта:\n{activation_url}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
            )
            messages.success(request, 'Регистрация успешна! Проверьте почту для подтверждения email.')
            return redirect('accounts:login')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def activate_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = CustomUser.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
        user = None

    if user is not None and email_verification_token.check_token(user, token):
        user.is_email_verified = True
        user.is_active = True
        user.save()
        messages.success(request, 'Email успешно подтвержден! Теперь вы можете войти.')
    else:
        messages.error(request, 'Ссылка активации недействительна или устарела.')
    return redirect('accounts:login')


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            # Аутентификация по email
            user = authenticate(request, username=email, password=password)
            if user is not None:
                if user.is_active and user.is_email_verified:
                    login(request, user)
                    messages.success(request, 'Вы вошли в систему.')
                    return redirect('home')  # Замените на ваш URL
                else:
                    messages.error(request, 'Подтвердите email перед входом.')
            else:
                messages.error(request, 'Неверный email или пароль.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})