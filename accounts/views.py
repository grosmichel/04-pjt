from django.shortcuts import render,redirect
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth import login as log_in, logout as log_out, update_session_auth_hash
from .forms import CstmCreate, CstmChange
from django.contrib.auth.decorators import login_required

# url
home = '/admin'

# Create your views here.
def login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request,request.POST)
        if form.is_valid():
            log_in(request,form.get_user())
            return redirect(home)
    else:
        form = AuthenticationForm()

    context = {
        'form':form
    }
    return render(request,'accounts/login.html',context)

@login_required
def logout(request):
    log_out(request)
    return redirect(home)

def signup(request):
    if request.method == 'POST':
        form = CstmCreate(request.POST)
        if form.is_valid():
            log_in(request,form.save())
            return redirect(home)
    else:
        form = CstmCreate()

    context = {
        'form':form
    }
    return render(request,'accounts/signup.html',context)

@login_required
def my_page(request):
    # base.html의 기존 MY PAGE 링크를 유지하면서 상세 페이지로 이동한다.
    if request.method == 'POST':
        return update(request)
    return redirect('accounts:profile')

@login_required
def profile(request):
    return render(request, 'accounts/profile.html', {'member': request.user})

@login_required
def update(request):
    if request.method == 'POST':
        form = CstmChange(request.POST,instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('accounts:profile')
    else:
        form = CstmChange(instance=request.user)

    context = {
        'form':form
    }
    return render(request,'accounts/update.html',context)

@login_required
def delete(request):
    request.user.delete()
    return redirect(home)

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user,request.POST)
        if form.is_valid():
            update_session_auth_hash(request,form.save())
            return redirect(home)
    else:
        form = PasswordChangeForm(request.user)

    context = {
        'form':form
    }
    return render(request,'accounts/password.html',context)
