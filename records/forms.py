from django import forms
from .models import Record

class UploadForm(forms.ModelForm):
    class Meta:
        model = Record
        fields = ('title','audio_file','patient_identifier')
