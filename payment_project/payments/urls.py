from django.urls import path
from .views import initiate_payment, success, fail, cancel, ipn

urlpatterns = [
    path('initiate/', initiate_payment),
    path('success/', success),
    path('fail/', fail),
    path('cancel/', cancel),
    path('ipn/', ipn),
]