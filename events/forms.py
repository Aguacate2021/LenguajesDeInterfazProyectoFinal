from django import forms
from .models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ('title', 'description', 'date', 'location', 'image', 'is_public')
        widgets = {
            'date': forms.DateTimeInput(
                attrs={'type': 'datetime-local', 'class': 'form-control'}
            ),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, f in self.fields.items():
            if isinstance(f.widget, forms.ClearableFileInput):
                f.widget.attrs.setdefault('class', 'form-file')
            elif isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs.setdefault('class', 'form-check')
            else:
                f.widget.attrs.setdefault('class', 'form-control')
