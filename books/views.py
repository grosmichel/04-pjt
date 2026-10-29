from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .forms import BookForm
from .models import Book

RECOMMENDATION_COUNT = 8    # 추천 도서로 노출할 seed 도서 수
BOOKS_PER_SLIDE = 4         # 캐러셀 한 슬라이드에 들어가는 도서 수
POSTS_PER_PAGE = 6          # 사용자 포스트 한 페이지당 카드 수
EMPTY_POST_SLOTS = 3        # 포스트가 없을 때 보여줄 빈 카드 수


# Create your views here.
def index(request):
    # 추천 도서: load_seed 로 등록된 기본 도서 (control_no 가 있음)
    recommendations = list(
        Book.objects.exclude(control_no=None).order_by('pk')[:RECOMMENDATION_COUNT]
    )
    recommendation_slides = [
        recommendations[i:i + BOOKS_PER_SLIDE]
        for i in range(0, len(recommendations), BOOKS_PER_SLIDE)
    ]

    # 사용자 포스트: 사용자가 직접 등록한 도서 (control_no 가 없음)
    posts = Book.objects.filter(control_no=None).order_by('-pk')
    page_obj = Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get('page'))

    context = {
        'recommendation_slides': recommendation_slides,
        'page_obj': page_obj,
        'empty_slots': range(EMPTY_POST_SLOTS),
    }
    return render(request, 'books/index.html', context)

def detail(request, pk):

    book = get_object_or_404(Book, id=pk)
    context = {'book' : book}

    return render(request, 'books/detail.html', context)

@login_required
def create(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save()
            return redirect("books:detail", book.pk)
    else:
        form = BookForm()

    context = {'form': form}
    return render(request, 'books/form.html', context)

@login_required
def update(request, pk):
    # 추천 도서(seed)는 수정할 수 없도록 사용자 포스트만 조회
    book = get_object_or_404(Book, pk=pk, control_no=None)

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            return redirect('books:detail', book.pk)
    else:
        form = BookForm(instance=book)

    context = {'form': form, 'book': book}
    return render(request, 'books/form.html', context)

@login_required
@require_POST
def delete(request, pk):
    book = get_object_or_404(Book, pk=pk, control_no=None)
    book.delete()
    return redirect('books:index')
