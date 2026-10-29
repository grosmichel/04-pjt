from django.shortcuts import render,redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login as log_in, logout as log_out

home = '/'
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
    return render(request,'login.html',context)
