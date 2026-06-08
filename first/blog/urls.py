
from django.urls import path
from . import views

#localhost:8000\blog
urlpatterns = [
    path("", views.blog, name='blog'),
    path("search/", views.search, name='search'),
    path("payment/success/", views.payment_success, name='payment_success'),
    path("create-checkout-session/", views.create_checkout_session_view, name='create-checkout-session'),
    path("webhook/stripe/", views.stripe_webhook, name='stripe_webhook'),
    path("chai_store/", views.chai_store_view, name='chai_stores'),
    path("<int:chai_id>/", views.chai_detail, name='chai_detail'),
]

