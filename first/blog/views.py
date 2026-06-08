import json
import stripe
from django.conf import settings
from django.db.models import Q
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from elastic_transport import ConnectionError as ElasticsearchConnectionError
from .models import Chaivarity, Store, Payment
from .forms import Chai_form
from .documents import ChaivarityDocument
from .stripe_utils import create_checkout_session, fulfill_payment_from_session

stripe.api_key = settings.STRIPE_SECRET_KEY


def _database_search(query):
    return Chaivarity.objects.filter(
        Q(name__icontains=query)
        | Q(description__icontains=query)
        | Q(chai_type__icontains=query)
    )


def search(request):
    query = request.GET.get('q', '').strip()
    chais = []
    es_unavailable = False

    if query:
        try:
            search_result = (
                ChaivarityDocument.search()
                .query('multi_match', query=query, fields=['name', 'description', 'chai_type'])
            )
            chais = search_result.execute()
        except ElasticsearchConnectionError:
            es_unavailable = True
            chais = _database_search(query)

    return render(request, 'blog/search_results.html', {
        'chais': chais,
        'query': query,
        'es_unavailable': es_unavailable,
    })


def blog(request):
    chais = Chaivarity.objects.all()
    return render(request, 'blog/blog.html', {
        'chais': chais,
        'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY,
    })


def chai_detail(request, chai_id):
    chai = get_object_or_404(Chaivarity, pk=chai_id)
    return render(request, 'blog/chai_detail.html', {'chai': chai})


def chai_store_view(request):
    stores = None
    if request.method == 'POST':
        form = Chai_form(request.POST)
        if form.is_valid():
            chai_variety = form.cleaned_data['chai_varity']
            stores = Store.objects.filter(chaivarities=chai_variety)
    else:
        form = Chai_form()
    return render(request, 'blog/chai_store.html', {'stores': stores, 'form': form})


@csrf_exempt
def create_checkout_session_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Please login first to buy chai.'}, status=401)
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        chai = Chaivarity.objects.get(id=product_id)
        if chai.price <= 0:
            return JsonResponse({'error': 'Set a valid price for this chai in admin.'})
        session = create_checkout_session(request, chai)
        return JsonResponse({'sessionId': session.id})
    except Chaivarity.DoesNotExist:
        return JsonResponse({'error': 'Chai not found'})
    except stripe.error.StripeError as e:
        return JsonResponse({'error': str(e.user_message if hasattr(e, 'user_message') else e)})
    except Exception as e:
        return JsonResponse({'error': str(e)})


def payment_success(request):
    session_id = request.GET.get('session_id')
    payment = None
    if session_id:
        try:
            session = stripe.checkout.Session.retrieve(
                session_id,
                expand=['payment_intent'],
            )
            if session.payment_status == 'paid':
                payment = fulfill_payment_from_session(session)
        except stripe.error.StripeError:
            payment = Payment.objects.filter(stripe_session_id=session_id).first()

    return render(request, 'blog/payment_success.html', {'payment': payment, 'session_id': session_id})


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    webhook_secret = settings.STRIPE_WEBHOOK_SECRET

    if not webhook_secret:
        return HttpResponse(status=400)

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)

    if event['type'] == 'checkout.session.completed':
        fulfill_payment_from_session(event['data']['object'])

    return HttpResponse(status=200)
