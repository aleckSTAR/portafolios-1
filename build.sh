#!/usr/bin/env bash
# Script de construcción que Render ejecuta en cada despliegue.
set -o errexit

pip install -r requirements.txt

# Base de datos (SQLite) y datos del portafolio.
python manage.py migrate

# Contenido del portafolio: perfil, formación, habilidades y proyectos.
# Se recrea en cada despliegue porque el disco del plan gratis es temporal.
python create_user_and_profile.py
python add_education.py
python manage.py initial_data
python manage.py sync_proyectos

# Archivos estáticos (los sirve WhiteNoise en producción).
python manage.py collectstatic --no-input
