from django import forms
from .models import Chaivarity

class Chai_form(forms.Form):
    chai_varity = forms.ModelChoiceField(queryset = Chaivarity.objects.all(),label='select chai variety')
    