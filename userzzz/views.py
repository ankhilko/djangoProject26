from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponseForbidden, HttpResponse
from .forms import (CustomUserCreationForm, CustomUserChangeForm,
                    CustomPasswordChangeForm, AdminUserEditForm, ArticleForm)
from .models import CustomUser, Article
from django.db.models import Q


@login_required
def article_list(request):
    articles = Article.objects.filter(
        Q(is_published=True) | Q(author=request.user)
    ).order_by('-created_at')
    return render(request, 'articles/list.html', {'articles': articles})


@login_required
def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            return redirect('article_list')
    else:
        form = ArticleForm()
    return render(request, 'articles/form.html', {'form': form})


@login_required
def article_detail(request, pk):
    article = get_object_or_404(Article, Q(pk=pk) & (Q(is_published=True) | Q(author=request.user)))
    return render(request, 'articles/detail.html', {'article': article})


@login_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk, author=request.user)
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect('article_detail', pk=article.pk)
    else:
        form = ArticleForm(instance=article)
    return render(request, 'articles/form.html', {'form': form})


@login_required
def article_toggle_publish(request, pk):
    article = get_object_or_404(Article, pk=pk, author=request.user)
    article.is_published = not article.is_published
    article.save()
    return redirect('article_list')


def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('index')


@login_required
def index_view(request):
    users = CustomUser.objects.filter(is_active=True)
    return render(request, 'index.html', {'users': users})


@login_required
def user_detail_view(request, pk):
    user = CustomUser.objects.get(pk=pk)
    if request.user == user or request.user.is_superuser:
        return render(request, 'userdetail.html', {'user_detail': user})
    return HttpResponseForbidden(render(request, '403.html'))


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('user_detail', pk=request.user.pk)
    else:
        form = CustomUserChangeForm(instance=request.user)
    return render(request, 'edit_profile.html', {'form': form})


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect('user_detail', pk=request.user.pk)
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, 'change_password.html', {'form': form})


@login_required
def delete_account_view(request):
    if request.method == 'POST':
        user = request.user
        user.is_active = False
        user.save()
        logout(request)
        return redirect('index')
    return render(request, 'delete_account.html')


def unauthorized_view(request, exception=None):
    return HttpResponse(render(request, '401.html'), status=401)


def forbidden_view(request, exception=None):
    return HttpResponseForbidden(render(request, '403.html'))


def is_admin(user):
    return user.is_superuser


@login_required
def user_detail_view(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    if request.user == user or request.user.is_superuser or (request.user.can_view_profiles and user.is_active):
        return render(request, 'userdetail.html', {
            'user_detail': user,
            'is_admin': request.user.is_superuser
        })
    return HttpResponseForbidden(render(request, '403.html'))


@user_passes_test(is_admin)
@login_required
def admin_edit_user_view(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        form = AdminUserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f"User {user.username} updated successfully")
            return redirect('user_detail', pk=user.pk)
    else:
        form = AdminUserEditForm(instance=user)
    return render(request, 'admin_edit_user.html', {
        'form': form,
        'edited_user': user
    })
