from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
# Create your models here.
class Chaivarity(models.Model):
    CHAI_TYPE_CHOICE = [
        ('masala','Masala'),
        ('ginger','Ginger'),
        ('plain','Plain'),
        ('cardamom','Cardamom'),
    ]
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to = 'chais/')
    date_added = models.DateTimeField(default=timezone.now)
    chai_type = models.CharField(max_length=8, choices = CHAI_TYPE_CHOICE)
    description = models.TextField(default='')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=199.00)

    def __str__(self):
        return self.name

#one to many relationship
class ChaiReview(models.Model):
    chai = models.ForeignKey(Chaivarity, on_delete=models.CASCADE,related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    reviews = models.TextField()
    RATING_CHOICES = [
    ('1', '1'),
    ('2', '2'),
    ('3', '3'),
    ('4', '4'),
    ('5', '5'),
]

    rating = models.CharField(max_length=1, choices=RATING_CHOICES)
    comment = models.TextField()
    date_added = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.user.username} review for {self.chai.name} '

#many to many
class Store(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    chaivarities = models.ManyToManyField(Chaivarity,related_name='stores')

    def __Str__(self):
        return self.name


class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    chai = models.ForeignKey(Chaivarity, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    stripe_session_id = models.CharField(max_length=255, unique=True)
    payment_intent_id = models.CharField(max_length=255, blank=True, default='')
    payment_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-payment_date']

    def __str__(self):
        return f'{self.user.username} - {self.chai.name} ({self.status})'

