from django import forms


class CartAddProductForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        max_value=99,
        initial=1,
        label='تعداد',
        widget=forms.NumberInput(attrs={'min': 1, 'max': 99, 'class': 'qty-input'})
    )
    override_quantity = forms.BooleanField(required=False, initial=False, widget=forms.HiddenInput)
