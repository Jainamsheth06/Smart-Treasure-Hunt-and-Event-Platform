from django import forms
from .models import Event

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title',
            'category',
            'description',
            'location_name',
            'venue_address',
            'banner_url',
            'start_time',
            'end_time',
            'is_paid',
            'price',
            'capacity',
            'is_active',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Event Title (e.g., Cyber Treasure Quest 2026)'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Detailed description of the event, rules, and rewards...'}),
            'location_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Central Amphitheatre / Online Tech Hub'}),
            'venue_address': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Full street address or building details'}),
            'banner_url': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://images.unsplash.com/...'}),
            'start_time': forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
            'is_paid': forms.CheckboxInput(attrs={'class': 'form-checkbox', 'id': 'id_is_paid'}),
            'price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'min': '0', 'placeholder': '0.00'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-input', 'min': '1', 'placeholder': '100'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-checkbox', 'checked': True}),
        }
        help_texts = {
            'price': 'Set ticket price in USD / INR. If FREE, check remains unchecked and price will be 0.00.',
            'category': 'Organizers can categorize events into Hackathons, Treasure Hunts, Workshops, etc.',
        }

    def clean(self):
        cleaned_data = super().clean()
        is_paid = cleaned_data.get('is_paid')
        price = cleaned_data.get('price')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if not is_paid:
            cleaned_data['price'] = 0.00
        elif is_paid and (price is None or price <= 0):
            raise forms.ValidationError("For paid events, ticket price must be greater than 0.00.")

        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError("Event end time must be after start time.")

        return cleaned_data
