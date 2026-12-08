import datetime
import json
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from automations.models import Project, ProjectCapture

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


class Command(BaseCommand):
    help = "Sincroniza las carpetas dentro de proyectos/ con los modelos Project y ProjectCapture."

    def handle(self, *args, **options):
        proyectos_dir = Path(settings.BASE_DIR) / "proyectos"
        if not proyectos_dir.exists():
            self.stdout.write(self.style.WARNING(f"No existe la carpeta {proyectos_dir}"))
            return

        folders = sorted([p for p in proyectos_dir.iterdir() if p.is_dir()])
        if not folders:
            self.stdout.write(self.style.WARNING("No se encontraron subcarpetas en proyectos/."))
            return

        for idx, folder in enumerate(folders, start=1):
            meta_file = folder / "proyecto.json"
            meta = {}
            if meta_file.exists():
                meta = json.loads(meta_file.read_text(encoding="utf-8"))

            titulo = meta.get("titulo") or folder.name.replace("-", " ").replace("_", " ").title()
            fecha_str = meta.get("fecha")
            try:
                fecha = datetime.date.fromisoformat(fecha_str) if fecha_str else datetime.date.today()
            except ValueError:
                fecha = datetime.date.today()

            project, _ = Project.objects.update_or_create(
                carpeta=folder.name,
                defaults={
                    "titulo": titulo,
                    "descripcion": meta.get(
                        "descripcion",
                        f"Proyecto web organizado en la carpeta {folder.name}.",
                    ),
                    "tecnologias": meta.get("tecnologias", "Python, Django, HTML5, CSS3"),
                    "fecha": fecha,
                    "enlace_github": meta.get("enlace_github", ""),
                    "enlace_demo": meta.get("enlace_demo", ""),
                    "is_placeholder": False,
                    "orden": meta.get("orden", idx),
                },
            )

            # Imagen de portada
            portada_name = meta.get("portada")
            image_files = sorted(
                [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS]
            )
            cover_path = (folder / portada_name) if portada_name and (folder / portada_name).exists() else (image_files[0] if image_files else None)
            if cover_path:
                with cover_path.open("rb") as fh:
                    project.imagen.save(f"{folder.name}_{cover_path.name}", File(fh), save=True)

            # Capturas dentro de la carpeta
            project.capturas.all().delete()
            capturas_meta = meta.get("capturas")
            if capturas_meta:
                items = [
                    (
                        orden,
                        folder / item["archivo"],
                        item.get("titulo", f"Captura {orden}"),
                        item.get("descripcion", ""),
                    )
                    for orden, item in enumerate(capturas_meta, start=1)
                    if (folder / item["archivo"]).exists()
                ]
            else:
                items = [
                    (
                        orden,
                        img_path,
                        f"Vista {orden}",
                        f"Captura de pantalla correspondiente a {img_path.stem}.",
                    )
                    for orden, img_path in enumerate(image_files, start=1)
                ]

            for orden, img_path, cap_titulo, cap_desc in items:
                capture = ProjectCapture(
                    proyecto=project,
                    titulo=cap_titulo,
                    descripcion=cap_desc,
                    orden=orden,
                )
                with img_path.open("rb") as fh:
                    capture.imagen.save(f"{folder.name}_{orden:02d}_{img_path.name}", File(fh), save=True)

            self.stdout.write(
                self.style.SUCCESS(
                    f"Sincronizado proyecto '{project.titulo}' ({folder.name}) con {len(items)} capturas."
                )
            )
