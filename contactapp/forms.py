from django import forms
from contactapp.models import Contact
class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['first_name', 'last_name', 'phone_number','message']

class CSVImportForm(forms.Form):
    csv_file = forms.FileField()