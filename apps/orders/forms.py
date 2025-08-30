from django import forms

class CheckoutForm(forms.Form):
    name = forms.CharField(max_length=100, label='Имя')
    email = forms.EmailField(label='Email')
    address = forms.CharField(widget=forms.Textarea, label='Адрес доставки')
    phone = forms.CharField(max_length=25, label="Телефон")
    comments = forms.CharField(widget=forms.Textarea, label='Комментарии', required=False)
