from django import forms
from .models import SalesDataFile

class UploadFileForm(forms.ModelForm):
    class Meta:
        model = SalesDataFile
        fields = ['file']
