from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

# Create your models here.
class User(AbstractUser):
    class Gender(models.TextChoices):
        MALE = 'M', '남성'
        FEMALE = 'F', '여성'
        OTHER = 'O', '기타'

    gender = models.CharField('성별', max_length=1, choices=Gender.choices, blank=True)
    age = models.PositiveSmallIntegerField('나이', null=True, blank=True)
    weekly_reading_hours = models.DecimalField(
        '주간 평균 독서 시간', max_digits=4, decimal_places=1,
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(168)],
        help_text='일주일에 책을 읽는 시간을 입력하세요. (0~168시간)',
    )
    annual_reading_count = models.PositiveIntegerField('연간 독서량', null=True, blank=True)
    favorite_genre = models.CharField(
        '관심 장르', max_length=100, blank=True,
        help_text='예: 소설/시/희곡',
    )
