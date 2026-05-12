from django import forms
from .models import GalleryImage


class GalleryImageForm(forms.ModelForm):
    class Meta:
        model = GalleryImage
        fields = ('title', 'description', 'image', 'category', 'is_public')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'is_public': '¿Hacer pública esta imagen?',
        }
        help_texts = {
            'is_public': 'Si la marcas, será visible para todos. Si no, solo para motociclistas aprobados y admin.',
        }

    def __init__(self, *args, **kwargs):
        # Ya no se filtra por rol: tanto bikers como admin eligen.
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        for n, f in self.fields.items():
            if isinstance(f.widget, forms.ClearableFileInput):
                f.widget.attrs.setdefault('class', 'form-file')
            elif isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs.setdefault('class', 'form-check')
            else:
                f.widget.attrs.setdefault('class', 'form-control')