from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.

class Book(models.Model):
    title = models.CharField(max_length=50)
    description = models.TextField(blank=True)

    author = models.CharField(max_length=25)
    publisher = models.CharField(max_length=25, blank=True)

    cover = models.ImageField(upload_to='covers/', null=True)

    editor_recom = models.BooleanField()

    user_rating = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ]
    )
