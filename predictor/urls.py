# predictor/urls.py (create app with python manage.py startapp predictor)
from django.urls import path
from . import views

urlpatterns = [
    path("", views.predict_view, name="predict"),
]