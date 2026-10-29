from django import forms
from .models import Book


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        # control_no 는 seed 도서 식별용이므로 사용자 입력에서 제외
        fields = ('title', 'author', 'publisher', 'user_rating', 'description', 'cover')
        labels = {
            'title': '도서 제목',
            'author': '저자',
            'publisher': '출판사',
            'user_rating': '나의 평점',
            'description': '포스트 내용',
            'cover': '표지 이미지',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '읽은 책의 제목'}),
            'author': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '저자 이름'}),
            'publisher': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '(선택) 출판사'}),
            'user_rating': forms.Select(
                choices=[(i, '★' * i + '☆' * (5 - i)) for i in range(5, 0, -1)],
                attrs={'class': 'form-select'},
            ),
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 8, 'placeholder': '이 책에 대한 생각을 자유롭게 남겨 보세요'},
            ),
            'cover': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
