"""
Script de seed: pobla la BD con datos demo.
Uso: python manage.py shell < seed.py
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rocky_point_raiders.settings')
django.setup()

from django.utils import timezone
from datetime import timedelta
from users.models import CustomUser
from events.models import Event
from gallery.models import GalleryImage
from members.models import Member
from core.models import ClubHistory

print("\n🏍 Sembrando datos del club...\n")

# --- Superusuario admin ---
if not CustomUser.objects.filter(username='admin').exists():
    admin = CustomUser.objects.create_superuser(
        username='admin', email='admin@rprmc.com', password='admin123',
        first_name='El', last_name='Presidente',
    )
    admin.role = CustomUser.Role.ADMIN
    admin.is_approved = True
    admin.city = 'Puerto Peñasco, Sonora'
    admin.motorcycle = 'Harley-Davidson Street Glide'
    admin.displacement = '1868 cc'
    admin.years_in_club = 14
    admin.bio = 'Fundador del club. Carretera desde 1990.'
    admin.save()
    print(f"✔ Admin creado: admin / admin123")

# --- Bikers de demo ---
demo_bikers = [
    {'username': 'lobo', 'first_name': 'Carlos', 'last_name': 'Mendoza',
     'email': 'lobo@rprmc.com', 'motorcycle': 'Indian Chief Dark Horse',
     'displacement': '1890 cc', 'city': 'Hermosillo, Sonora', 'years_in_club': 10,
     'bio': 'Road Captain. La carretera es mi templo.'},
    {'username': 'cuervo', 'first_name': 'Ricardo', 'last_name': 'Vargas',
     'email': 'cuervo@rprmc.com', 'motorcycle': 'Harley-Davidson Fat Boy',
     'displacement': '1923 cc', 'city': 'Caborca, Sonora', 'years_in_club': 8,
     'bio': 'Mecánico oficial del club. Sé qué hacer con cualquier motor.'},
    {'username': 'tormenta', 'first_name': 'Sofía', 'last_name': 'Ruiz',
     'email': 'tormenta@rprmc.com', 'motorcycle': 'Triumph Bonneville Bobber',
     'displacement': '1200 cc', 'city': 'Ciudad Obregón, Sonora', 'years_in_club': 5,
     'bio': 'Primera mujer del club. Y no la última.'},
    {'username': 'sombra', 'first_name': 'Miguel', 'last_name': 'Torres',
     'email': 'sombra@rprmc.com', 'motorcycle': 'Yamaha Bolt R-Spec',
     'displacement': '942 cc', 'city': 'Nogales, Sonora', 'years_in_club': 6,
     'bio': 'Veterano del desierto.'},
]

for data in demo_bikers:
    if not CustomUser.objects.filter(username=data['username']).exists():
        u = CustomUser.objects.create_user(
            username=data['username'], email=data['email'],
            password='biker123',
            first_name=data['first_name'], last_name=data['last_name'],
        )
        u.role = CustomUser.Role.BIKER
        u.is_approved = True
        u.motorcycle = data['motorcycle']
        u.displacement = data['displacement']
        u.city = data['city']
        u.years_in_club = data['years_in_club']
        u.bio = data['bio']
        u.save()
        print(f"✔ Biker: {u.username}")

# --- Usuario regular ---
if not CustomUser.objects.filter(username='visitante').exists():
    CustomUser.objects.create_user(
        username='visitante', email='visitante@example.com', password='user1234',
        first_name='Juan', last_name='Pérez', city='Hermosillo'
    )
    print("✔ Usuario regular: visitante / user1234")

# --- Bloques de historia ---
ClubHistory.objects.all().delete()
history_blocks = [
    {'title': '2010 · La Fundación', 'order': 1, 'content': (
        'Una noche calurosa de octubre del 2010, seis motociclistas se reunieron en una cantina '
        'de Puerto Peñasco con una idea simple: crear un club donde la palabra dada valiera más '
        'que cualquier contrato. Esa noche, entre cervezas y planos dibujados en una servilleta, '
        'nacieron los Rocky Point Raiders.')},
    {'title': '2013 · Primera Gran Rodada', 'order': 2, 'content': (
        'Cruzamos por primera vez el desierto sonorense rumbo a Baja California. '
        'Quince motocicletas, mil doscientos kilómetros, una sola misión: dejar huella. '
        'Desde entonces, esa ruta lleva nuestro nombre.')},
    {'title': 'Filosofía Biker', 'order': 3, 'content': (
        'No somos una marca, no somos una moda, no somos una empresa. Somos un club. '
        'Para nosotros la motocicleta no es transporte: es libertad. Y la libertad, como el '
        'respeto, se gana.')},
    {'title': 'Valores del Club', 'order': 4, 'content': (
        'LEALTAD: primero el hermano, siempre.\n'
        'RESPETO: para el club, para la carretera, para el motor.\n'
        'LIBERTAD: porque sin ella nada de esto tiene sentido.\n'
        'HONOR: la palabra de un raider vale más que un contrato firmado.')},
    {'title': 'Hermandad', 'order': 5, 'content': (
        'No somos amigos que ruedan juntos. Somos hermanos. El día que entras a este club '
        'entiendes que "uno para todos" no es una frase: es una forma de vivir.')},
]
for block in history_blocks:
    ClubHistory.objects.create(**block)
print(f"✔ {len(history_blocks)} bloques de historia")

# --- Miembros ---
Member.objects.all().delete()
members = [
    {'name': 'Carlos "Lobo" Mendoza', 'nickname': 'Lobo',
     'motorcycle': 'Indian Chief Dark Horse', 'displacement': '1890 cc',
     'city': 'Hermosillo', 'years_in_club': 10, 'role_in_club': 'Presidente',
     'bio': 'Líder del club. La carretera es su templo.'},
    {'name': 'Ricardo "Cuervo" Vargas', 'nickname': 'Cuervo',
     'motorcycle': 'Harley-Davidson Fat Boy', 'displacement': '1923 cc',
     'city': 'Caborca', 'years_in_club': 8, 'role_in_club': 'Vicepresidente'},
    {'name': 'Sofía "Tormenta" Ruiz', 'nickname': 'Tormenta',
     'motorcycle': 'Triumph Bonneville Bobber', 'displacement': '1200 cc',
     'city': 'Ciudad Obregón', 'years_in_club': 5, 'role_in_club': 'Road Captain'},
    {'name': 'Miguel "Sombra" Torres', 'nickname': 'Sombra',
     'motorcycle': 'Yamaha Bolt R-Spec', 'displacement': '942 cc',
     'city': 'Nogales', 'years_in_club': 6, 'role_in_club': 'Sargento de Armas'},
    {'name': 'Jorge "Tigre" Castillo', 'nickname': 'Tigre',
     'motorcycle': 'Harley-Davidson Road King', 'displacement': '1746 cc',
     'city': 'Guaymas', 'years_in_club': 7, 'role_in_club': 'Tesorero'},
    {'name': 'Andrés "Halcón" Reyes', 'nickname': 'Halcón',
     'motorcycle': 'Kawasaki Vulcan S', 'displacement': '649 cc',
     'city': 'San Luis Río Colorado', 'years_in_club': 3, 'role_in_club': 'Miembro'},
]
for m in members:
    Member.objects.create(**m)
print(f"✔ {len(members)} miembros oficiales")

# --- Eventos ---
Event.objects.all().delete()
now = timezone.now()
admin_user = CustomUser.objects.get(username='admin')
events = [
    {'title': 'Rodada al Desierto del Pinacate', 'days': 14, 'is_public': True,
     'location': 'Reserva del Pinacate, Sonora',
     'description': 'Rodada anual al cráter El Elegante. Salida 6:00 AM desde Puerto Peñasco. Lleva agua, casco integral y ganas. Trayecto de ida y vuelta: 320 km por terreno mixto.'},
    {'title': 'Reunión Mensual del Club', 'days': 7, 'is_public': False,
     'location': 'Sede RPR, Puerto Peñasco',
     'description': 'Reunión interna. Asuntos del club, planeación de rodadas y votaciones. Solo miembros oficiales.'},
    {'title': 'Bike Night · Malecón', 'days': 21, 'is_public': True,
     'location': 'Malecón de Puerto Peñasco',
     'description': 'Noche de motos en el malecón. Exhibición de máquinas, música y comida. Abierto al público y a clubes invitados.'},
    {'title': 'Ruta a Baja California', 'days': 45, 'is_public': False,
     'location': 'San Felipe, Baja California',
     'description': 'Ruta de tres días cruzando hasta San Felipe. Pernoctación en campamento. Evento privado para miembros con más de un año.'},
    {'title': 'Aniversario del Club · 16 años', 'days': -30, 'is_public': True,
     'location': 'Sede RPR, Puerto Peñasco',
     'description': 'Celebración del aniversario número 16. Rodada conmemorativa, parrillada y música en vivo. Bikers invitados de todo el noroeste.'},
]
for e in events:
    Event.objects.create(
        title=e['title'], description=e['description'], location=e['location'],
        date=now + timedelta(days=e['days']),
        is_public=e['is_public'], created_by=admin_user,
    )
print(f"✔ {len(events)} eventos")

print(f"\n✓ Total usuarios: {CustomUser.objects.count()}")
print(f"✓ Total bikers aprobados: {CustomUser.objects.filter(role='biker', is_approved=True).count()}")
print(f"✓ Total miembros: {Member.objects.count()}")
print(f"✓ Total eventos: {Event.objects.count()}")
print("\n🏁 Seed completado.\n")
print("Credenciales:")
print("  Admin    : admin / admin123")
print("  Biker    : lobo, cuervo, tormenta, sombra / biker123")
print("  Usuario  : visitante / user1234")
