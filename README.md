# 🏍 Rocky Point Raiders MC

Sitio web completo para club motociclista — **Django 6 + SQLite + HTML/CSS/JS**.

Diseño biker minimalista, oscuro, cinematográfico, premium.
Sistema de roles, autenticación, dashboard dinámico, galería pública/privada,
eventos, miembros, panel administrativo, y **módulo completo de inscripción**
con formulario acordeón de 9 secciones, validaciones, subida de documentos
y firma digital.

---

## 🚀 Arranque rápido

```bash
python -m venv venv
source venv/bin/activate           # Linux / Mac
# venv\Scripts\activate            # Windows

pip install -r requirements.txt
python manage.py runserver
```

Abre **http://localhost:8000/**

---

## 🔑 Credenciales demo

| Rol | Usuario | Contraseña |
|---|---|---|
| Admin | `admin` | `admin123` |
| Motociclistas | `lobo`, `cuervo`, `tormenta`, `sombra` | `biker123` |
| Usuario | `visitante` | `user1234` |

---

## 📝 Flujo de inscripción (nuevo)

1. Usuario regular entra a su dashboard → ve "INICIAR INSCRIPCIÓN"
2. Llena formulario acordeón de 9 secciones (datos personales, profesional, contacto, salud, emergencia, vehículo, documentos, consentimientos legales, firma digital)
3. Al enviar, queda como **biker pendiente de aprobación**
4. Admin entra a `/admin-panel/inscripciones/` y revisa la solicitud
5. Al aprobar, el usuario pasa a **biker aprobado** con acceso completo
6. **A partir de ese momento**, otros bikers aprobados y el admin pueden ver toda la información del miembro al visitar su perfil
7. Los usuarios normales o visitantes **NO ven** esa información - les aparece pantalla de "CONTENIDO EXCLUSIVO"

---

**One Road. One Brotherhood.** 🔥
