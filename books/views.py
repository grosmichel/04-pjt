from django.shortcuts import render
from .models import Book

# Create your views here.
def index(request):
    render(request, 'books/index.html')

def detail(request):
    pass

def create(request):
    pass

def update(request):
    pass

def delete(request):
    pass