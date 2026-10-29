from django.shortcuts import render,redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login as log_in, logout as log_out
from .forms import CstmCreate, CstmChange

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