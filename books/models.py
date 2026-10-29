from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.

class Book(models.Model):
    control_no = models.CharField(max_length=20, unique=True, null=True, blank=True)

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    author = models.CharField(max_length=100)
    publisher = models.CharField(max_length=50, blank=True)

    cover = models.ImageField(upload_to='covers/', null=True, blank=True)

    user_rating = models.IntegerField(
        default=3,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ]
    )
