import datetime
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


def default_fecha():
    return timezone.now()


class Profile(models.Model):
    """Modelo para la información personal del perfil del usuario."""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="usuario")
    nombre_completo = models.CharField("Nombre completo", max_length=100, blank=True)
    titulo_especialidad = models.CharField("Título o especialidad", max_length=100, blank=True)
    frase_presentacion = models.TextField("Frase de presentación", blank=True)
    descripcion_sobre_mi = models.TextField("Descripción sobre mí", blank=True)
    intereses_tecnologicos = models.TextField("Intereses tecnológicos", blank=True)
    objetivos_profesionales = models.TextField("Objetivos profesionales", blank=True)
    foto_perfil = models.ImageField("Foto de perfil", upload_to="profiles/", blank=True, null=True)
    archivo_cv = models.FileField("Archivo CV", upload_to="cv/", blank=True, null=True)
    correo_electronico = models.EmailField("Correo electrónico", max_length=254, blank=True)
    github = models.URLField("Perfil de GitHub", blank=True)
    linkedin = models.URLField("Perfil de LinkedIn", blank=True)
    enlace_extra = models.URLField("Enlace opcional", blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Perfil"
        verbose_name_plural = "Perfiles"

    def __str__(self):
        return self.nombre_completo or "Perfil sin nombre"


class SkillCategory(models.Model):
    """Categoría de habilidades con orden."""
    nombre = models.CharField("Nombre de la categoría", max_length=50)
    orden = models.PositiveIntegerField("Orden", default=0)

    class Meta:
        verbose_name = "Categoría de habilidad"
        verbose_name_plural = "Categorías de habilidad"
        ordering = ["orden"]

    def __str__(self):
        return self.nombre


class Skill(models.Model):
    """Habilidad individual asociada a una categoría."""
    categoria = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, verbose_name="categoría")
    nombre = models.CharField("Nombre de la habilidad", max_length=100)
    nivel = models.CharField("Nivel", max_length=20, default="Intermedio")
    orden = models.PositiveIntegerField("Orden", default=0)

    class Meta:
        verbose_name = "Habilidad"
        verbose_name_plural = "Habilidades"
        ordering = ["categoria", "orden"]

    def __str__(self):
        return f"{self.nombre} ({self.nivel})"


class ProjectManager(models.Manager):
    """Administrador personalizado para proyectos."""
    
    def publicados(self):
        """Devuelve proyectos publicados (no son ejemplos)."""
        return self.get_queryset().filter(is_placeholder=False)


class Project(models.Model):
    """Modelo para proyectos del portafolio."""
    titulo = models.CharField("Título del proyecto", max_length=200)
    carpeta = models.CharField("Nombre de carpeta", max_length=120, blank=True)
    descripcion = models.TextField("Descripción")
    imagen = models.ImageField("Imagen o captura", upload_to="projects/", blank=True, null=True)
    tecnologias = models.CharField("Tecnologías (separadas por comma)", max_length=200)
    fecha = models.DateField("Fecha")
    enlace_github = models.URLField("Enlace GitHub", blank=True)
    enlace_demo = models.URLField("Enlace a demo", blank=True)
    is_placeholder = models.BooleanField("Proyecto de ejemplo", default=False)
    orden = models.PositiveIntegerField("Orden de visualización", default=0)
    
    objects = ProjectManager()
    
    class Meta:
        verbose_name = "Proyecto"
        verbose_name_plural = "Proyectos"
        ordering = ["orden"]

    def tecnologias_lista(self):
        """Devuelve las tecnologías como lista separada por comma."""
        if self.tecnologias:
            return [t.strip() for t in self.tecnologias.split(",")]
        return []

    def carpeta_mostrar(self):
        """Devuelve el nombre de carpeta para mostrar en la interfaz."""
        if self.carpeta:
            return self.carpeta
        return self.titulo.lower().replace(" ", "-")

    def __str__(self):
        etiqueta = " [Proyecto de ejemplo - Reemplazar]" if self.is_placeholder else ""
        return f"{self.titulo}{etiqueta}"


class ProjectCapture(models.Model):
    """Captura individual y descripción de una parte específica del proyecto."""
    proyecto = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="capturas",
        verbose_name="Proyecto",
    )
    titulo = models.CharField("Parte o sección", max_length=150)
    descripcion = models.TextField("Descripción de lo realizado")
    imagen = models.ImageField("Captura", upload_to="projects/captures/")
    orden = models.PositiveIntegerField("Orden", default=0)

    class Meta:
        verbose_name = "Captura de proyecto"
        verbose_name_plural = "Capturas de proyecto"
        ordering = ["orden", "id"]

    def __str__(self):
        return f"{self.proyecto.titulo} - {self.titulo}"


class Education(models.Model):
    """Modelo para formación académica."""
    institucion = models.CharField("Institución", max_length=200)
    carrera_especialidad = models.CharField("Carrera o especialidad", max_length=150)
    fecha_inicio = models.DateField("Fecha de inicio")
    fecha_fin = models.DateField("Fecha de término", blank=True, null=True)
    descripcion = models.TextField("Descripción", blank=True)
    orden = models.PositiveIntegerField("Orden", default=0)

    class Meta:
        verbose_name = "Formación académica"
        verbose_name_plural = "Formaciones académicas"
        ordering = ["orden"]

    def __str__(self):
        return f"{self.carrera_especialidad} en {self.institucion}"


class ContactMessage(models.Model):
    """Modelo para mensajes del formulario de contacto."""
    nombre = models.CharField("Nombre", max_length=100)
    correo_electronico = models.EmailField("Correo electrónico")
    asunto = models.CharField("Asunto", max_length=200)
    mensaje = models.TextField("Mensaje")
    fecha_creacion = models.DateTimeField("Fecha de creación", default=default_fecha)
    leido = models.BooleanField("Leído", default=False)

    class Meta:
        verbose_name = "Mensaje de contacto"
        verbose_name_plural = "Mensajes de contacto"
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"{self.nombre} - {self.asunto}"