from django import forms
from .models import GalleryImage


class GalleryImageForm(forms.ModelForm):
    class Meta:
        model = GalleryImage
        fields = ('title', 'description', 'image', 'category', 'is_public')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        # bikers no pueden controlar is_public - los admin sí
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        for n, f in self.fields.items():
            if isinstance(f.widget, forms.ClearableFileInput):
                f.widget.attrs.setdefault('class', 'form-file')
            elif isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs.setdefault('class', 'form-check')
            else:
                f.widget.attrs.setdefault('class', 'form-control')
        if self.user and not self.user.is_admin_role:
            # bikers solo suben a galería privada (interna)
            self.fields['is_public'].initial = False
            self.fields['is_public'].widget = forms.HiddenInput()
