from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from .models import Profile, Project, SkillCategory, Skill, Education, ContactMessage
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def landing_page(request):
    """
    Vista principal landing page con navegación fluida por secciones.
    Carga todos los datos necesarios para renderizar el portafolio en una sola página.
    """
    # Obtener perfil - usamos first() para evitar conflictos con OneToOneField
    profile = Profile.objects.first()
    
    # Si no hay perfil, crear uno básico
    if profile is None:
        profile = Profile.objects.create(
            nombre_completo='Tu Nombre',
            titulo_especialidad='Desarrollador de Software',
        )

    # Obtener proyectos publicados con sus capturas en carpeta
    proyectos = (
        Project.objects.filter(is_placeholder=False)
        .prefetch_related('capturas')
        .order_by('orden', '-fecha')
    )

    # Obtener categorías y habilidades reales
    categorias = SkillCategory.objects.prefetch_related('skill_set').all()
    habilidades = Skill.objects.all()

    # Obtener formación académica
    educacion = Education.objects.all()

    if request.method == 'POST':
        # Procesar formulario de contacto
        nombre = request.POST.get('nombre')
        correo = request.POST.get('correo')
        asunto = request.POST.get('asunto')
        mensaje = request.POST.get('mensaje')
        
        if nombre and correo and asunto and mensaje:
            # Guardar mensaje en la base de datos
            ContactMessage.objects.create(
                nombre=nombre,
                correo_electronico=correo,
                asunto=asunto,
                mensaje=mensaje
            )
            
            # Enviar correo electrónico (modo consola por defecto)
            try:
                context = {
                    'nombre': nombre,
                    'correo': correo,
                    'asunto': asunto,
                    'mensaje': mensaje,
                }
                html_message = render_to_string('automations/email_notification.html', context)
                plain_message = strip_tags(html_message)
                
                send_mail(
                    subject=f"Portafolio - {asunto}",
                    message=plain_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.CONTACT_EMAIL],
                    html_message=html_message,
                    fail_silently=False,
                )
                
                messages.success(request, '¡Tu mensaje ha sido enviado correctamente!')
            except Exception as e:
                messages.error(request, 'El mensaje fue guardado pero hubo un error al enviar el correo.')
        else:
            messages.error(request, 'Por favor completa todos los campos del formulario.')
        
        return redirect('landing_page')
    
    context = {
        'profile': profile,
        'proyectos': proyectos,
        'categorias': categorias,
        'habilidades': habilidades,
        'educacion': educacion,
        'contact_email': profile.correo_electronico or getattr(settings, 'CONTACT_EMAIL', ''),
    }

    return render(request, 'automations/landing_page.html', context)