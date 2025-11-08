from django import forms


class TrackingForm(forms.Form):
    tracking_id = forms.CharField(
        max_length=50,
        required=True,
        label='Tracking ID',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your Tracking ID',
            'aria-label': 'Tracking ID',
        })
    )
