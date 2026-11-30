# accounts/views.py
from django.http import HttpResponse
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
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash, logout
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from .forms import ProfileEditForm
from django.contrib.auth.decorators import login_required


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

@login_required
def profile_view(request):
    """Личный кабинет: просмотр данных и истории заказов."""
    # Получаем заказы текущего пользователя, сортируем от новых к старым
    orders = request.user.orders.all().order_by('-created_at')
    return render(request, 'accounts/profile.html', {
        'user': request.user,
        'orders': orders,
    })


@login_required
def profile_edit_view(request):
    """Редактирование телефона и адреса."""
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные профиля обновлены.')
            return redirect('accounts:profile')
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'accounts/profile_edit.html', {'form': form})


@login_required
def password_change_view(request):
    """Смена пароля из личного кабинета."""
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # чтобы не разлогинило
            messages.success(request, 'Пароль успешно изменён.')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'accounts/password_change.html', {'form': form})


@login_required
def account_delete_request_view(request):
    """Отправляет письмо со ссылкой для удаления аккаунта."""
    uidb64 = urlsafe_base64_encode(force_bytes(request.user.pk))
    token = email_verification_token.make_token(request.user)
    delete_url = request.build_absolute_uri(
        reverse('accounts:account_delete_confirm', kwargs={'uidb64': uidb64, 'token': token})
    )
    send_mail(
        subject='Подтверждение удаления аккаунта',
        message=f'Здравствуйте!\n\nДля удаления аккаунта перейдите по ссылке:\n{delete_url}\n\nЕсли вы не запрашивали удаление — проигнорируйте письмо.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[request.user.email],
    )
    messages.info(request, 'На ваш email отправлена ссылка для подтверждения удаления аккаунта.')
    return redirect('accounts:profile')


def account_delete_confirm_view(request, uidb64, token):
    """Удаляет аккаунт по ссылке из письма."""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = CustomUser.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
        user = None

    if user is not None and email_verification_token.check_token(user, token):
        user.delete()
        messages.success(request, 'Аккаунт удалён.')
        return redirect('accounts:login')
    else:
        messages.error(request, 'Ссылка недействительна или устарела.')
        return redirect('accounts:login')

def home_view(request):
    return render(request, 'home.html')

@login_required
def profile_redirect(request):
    # Перенаправляем на профиль (можно просто использовать redirect в urls)
    from django.shortcuts import redirect
    return redirect('accounts:profile')
