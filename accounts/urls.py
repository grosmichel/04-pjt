from django.urls import path
from accounts import views

app_name = 'accounts'
urlpatterns = [
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('signup/', views.signup, name='signup'),
    path('update/', views.my_page, name='update'),
    path('profile/', views.profile, name='profile'),
    path('edit/', views.update, name='edit'),
    path('delete/', views.delete, name='delete'),
    path('password/', views.change_password, name='password'),
]
