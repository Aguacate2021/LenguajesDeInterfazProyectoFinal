"""Template filters/tags para el formulario de inscripción."""
from django import template

register = template.Library()


@register.filter(name='attr')
def attr(field, args):
    """
    Añade atributos HTML a un widget de Django form.
    Uso: {{ field|attr:"data-required:true" }}
    Múltiples: {{ field|attr:"data-required:true,placeholder:Hola" }}
    """
    pairs = args.split(',')
    attrs = {}
    for pair in pairs:
        if ':' in pair:
            k, v = pair.split(':', 1)
            attrs[k.strip()] = v.strip()
    return field.as_widget(attrs={**field.field.widget.attrs, **attrs})


@register.filter(name='split')
def split_str(value, sep):
    return value.split(sep)


@register.filter(name='get_field')
def get_field(form, name):
    """Obtener un BoundField por nombre desde una plantilla."""
    return form[name]


@register.filter(name='get_dict')
def get_dict(d, key):
    """Acceso a dict por clave desde template."""
    if not d:
        return ''
    return d.get(key, '')
