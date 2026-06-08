from django.contrib import admin
from .models import Chaivarity, ChaiReview, Store, Payment

# Register your models here.
class chai_review_inline(admin.TabularInline):
    model = ChaiReview
    extra = 2

class chai_varaity_admin(admin.ModelAdmin):
    list_display = ('name', 'chai_type', 'price', 'date_added')
    inlines = [chai_review_inline]

class store_admin(admin.ModelAdmin):
    list_display = ('name','location')
    filter_horizontal = ('chaivarities',)

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'chai', 'amount', 'status', 'payment_date', 'payment_intent_id')
    list_filter = ('status',)
    search_fields = ('user__username', 'chai__name', 'payment_intent_id', 'stripe_session_id')
    readonly_fields = ('stripe_session_id', 'payment_intent_id', 'payment_date')


admin.site.register(Chaivarity, chai_varaity_admin)
admin.site.register(Store, store_admin)