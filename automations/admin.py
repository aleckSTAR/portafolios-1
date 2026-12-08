from django.contrib import admin
from .models import Profile, SkillCategory, Skill, Project, ProjectCapture, Education, ContactMessage


# Registrar Profile con camposets personalizados
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Administrador para el perfil de usuario."""
    list_display = ["nombre_completo", "titulo_especialidad", "correo_electronico", "creado_en"]
    search_fields = ["nombre_completo", "titulo_especialidad", "correo_electronico"]
    readonly_fields = ["creado_en"]
    fieldsets = (
        (None, {"fields": ("usuario", "nombre_completo", "titulo_especialidad")}),
        ("Presentación", {"fields": ("frase_presentacion", "descripcion_sobre_mi")}),
        ("Intereses y objetivos", {"fields": ("intereses_tecnologicos", "objetivos_profesionales")}),
        ("Contacto y perfiles", {"fields": ("correo_electronico", "github", "linkedin", "enlace_extra")}),
        ("Archivos", {"fields": ("foto_perfil", "archivo_cv")}),
        ("Metadatos", {"fields": ("creado_en",), "classes": ("collapse",)}),
    )


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    """Administrador para categorías de habilidades."""
    list_display = ["nombre", "orden"]
    list_editable = ["orden"]
    search_fields = ["nombre"]


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    """Administrador para habilidades individuales."""
    list_display = ["nombre", "categoria", "nivel", "orden"]
    list_filter = ["categoria", "nivel"]
    list_editable = ["orden", "nivel"]
    search_fields = ["nombre", "categoria__nombre"]


class ProjectCaptureInline(admin.TabularInline):
    """Capturas asociadas a un proyecto dentro de su carpeta."""
    model = ProjectCapture
    extra = 1
    fields = ["orden", "titulo", "descripcion", "imagen"]


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Administrador para proyectos del portafolio."""
    list_display = ["titulo", "carpeta", "tecnologias_mostrar", "fecha", "is_placeholder", "orden"]
    list_filter = ["is_placeholder", "fecha"]
    list_editable = ["orden"]
    search_fields = ["titulo", "carpeta", "tecnologias"]
    inlines = [ProjectCaptureInline]
    fieldsets = (
        (None, {"fields": ("titulo", "carpeta", "descripcion", "is_placeholder")}),
        ("Contenido", {"fields": ("imagen", "tecnologias", "enlace_github", "enlace_demo")}),
        ("Fechas y orden", {"fields": ("fecha", "orden")}),
    )

    def tecnologias_mostrar(self, obj):
        """Muestra las tecnologías en la lista de admin."""
        tecnologias = obj.tecnologias_lista()
        return ", ".join(tecnologias[:3]) + ("..." if len(tecnologias) > 3 else "")
    tecnologias_mostrar.short_description = "Tecnologías"


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    """Administrador para formación académica."""
    list_display = ["institucion", "carrera_especialidad", "fecha_inicio", "fecha_fin", "orden"]
    list_editable = ["orden"]
    search_fields = ["institucion", "carrera_especialidad"]
    ordering = ["orden"]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    """Administrador para mensajes de contacto."""
    list_display = ["nombre", "correo_electronico", "asunto", "fecha_creacion", "leido"]
    list_filter = ["leido", "fecha_creacion"]
    search_fields = ["nombre", "correo_electronico", "asunto"]
    readonly_fields = ["fecha_creacion"]

    actions = ["marcar_como_leido"]

    def marcar_como_leido(self, request, queryset):
        """Acción de administrador para marcar mensajes como leídos."""
        queryset.update(leido=True)
    marcar_como_leido.short_description = "Marcar mensajes seleccionados como leídos"