import stripe
from django.conf import settings
from .models import Chaivarity, Payment

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_checkout_session(request, chai):
    domain = request.build_absolute_uri('/')
    amount_paise = int(chai.price * 100)

    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        mode='payment',
        line_items=[{
            'price_data': {
                'currency': 'inr',
                'unit_amount': amount_paise,
                'product_data': {
                    'name': chai.name,
                    'description': chai.description or 'nice tea',
                },
            },
            'quantity': 1,
        }],
        success_url=domain + 'blog/payment/success/?session_id={CHECKOUT_SESSION_ID}',
        cancel_url=domain + 'blog/',
        metadata={
            'chai_id': str(chai.id),
            'user_id': str(request.user.id),
        },
    )

    Payment.objects.update_or_create(
        stripe_session_id=session.id,
        defaults={
            'user': request.user,
            'chai': chai,
            'amount': chai.price,
            'status': 'pending',
            'payment_intent_id': '',
        },
    )
    return session


def _as_dict(obj):
    """Convert Stripe object or dict to plain dict (never call .get on StripeObject)."""
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, 'to_dict_recursive'):
        return obj.to_dict_recursive()
    if hasattr(obj, 'to_dict'):
        return obj.to_dict()
    return {k: getattr(obj, k) for k in dir(obj) if not k.startswith('_') and not callable(getattr(obj, k))}


def fulfill_payment_from_session(session):
    data = _as_dict(session)
    metadata = data.get('metadata') or {}
    if not isinstance(metadata, dict):
        metadata = _as_dict(metadata)

    chai_id = metadata.get('chai_id')
    user_id = metadata.get('user_id')
    if not chai_id or not user_id:
        return None

    payment_intent = data.get('payment_intent')
    if isinstance(payment_intent, dict):
        payment_intent_id = payment_intent.get('id', '')
    elif payment_intent:
        payment_intent_id = str(payment_intent)
    else:
        payment_intent_id = ''

    amount_total = data.get('amount_total') or 0
    amount = amount_total / 100
    if amount == 0:
        chai = Chaivarity.objects.filter(id=chai_id).first()
        amount = chai.price if chai else 0

    payment, _ = Payment.objects.update_or_create(
        stripe_session_id=data.get('id'),
        defaults={
            'user_id': user_id,
            'chai_id': chai_id,
            'amount': amount,
            'status': 'succeeded',
            'payment_intent_id': payment_intent_id or '',
        },
    )
    return payment
