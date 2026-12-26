from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from .forms import ProfileUpdateForm, SignUpForm, UserUpdateForm


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def form_invalid(self, form):
        form.add_error(None, 'نام کاربری یا گذرواژه اشتباه است.')
        return super().form_invalid(form)

    def get_success_url(self):
        redirect_to = self.get_redirect_url()
        if redirect_to:
            return redirect_to
        if self.request.user.is_authenticated and self.request.user.is_staff:
            return reverse('dashboard:home')
        return reverse_lazy('accounts:profile')


class CustomLogoutView(LogoutView):
    pass


def register(request):
    if request.user.is_authenticated:
        return redirect('accounts:profile')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'حساب کاربری شما با موفقیت ایجاد شد.')
            return redirect('accounts:profile')
        messages.error(request, 'لطفاً اطلاعات فرم ثبت‌نام را بررسی کنید.')
    else:
        form = SignUpForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    profile_obj = request.user.profile
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile_obj)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'اطلاعات پروفایل با موفقیت ذخیره شد.')
            return redirect('accounts:profile')
        messages.error(request, 'لطفاً خطاهای فرم را بررسی کنید.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile_obj)

    recent_orders = request.user.orders.prefetch_related('items')[:5]
    return render(request, 'accounts/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'recent_orders': recent_orders,
    })