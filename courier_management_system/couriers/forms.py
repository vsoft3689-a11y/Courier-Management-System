from django import forms
from .models import Courier, CourierStatusHistory


class CourierCreateForm(forms.ModelForm):
    class Meta:
        model = Courier
        fields = [
            'product_name', 'product_price', 'product_weight',
            'sender_name',
            'receiver_name', 'receiver_email', 'receiver_phone',
            'origin', 'destination', 'status', 'expected_delivery_date', 'remarks'
        ]
        widgets = {
            'product_name': forms.TextInput(attrs={'class': 'form-control'}),
            'product_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'product_weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'sender_name': forms.TextInput(attrs={'class': 'form-control'}),
            'receiver_name': forms.TextInput(attrs={'class': 'form-control'}),
            'receiver_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'receiver_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'origin': forms.TextInput(attrs={'class': 'form-control'}),
            'destination': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'expected_delivery_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class StatusUpdateForm(forms.ModelForm):
    class Meta:
        model = CourierStatusHistory
        fields = ['status', 'timestamp', 'remarks']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'timestamp': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
