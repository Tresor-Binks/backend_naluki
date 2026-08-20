"""
Utilitaires centralisés pour la gestion des images (avatars, couvertures,
photos de lieux, etc.).

Principe :
- La base de données ne stocke JAMAIS d'URL complète, seulement un CHEMIN
  RELATIF (ex: "place_photos/3f9a1c2d8e.jpg").
- L'URL complète est reconstruite à la volée à partir de MEDIA_BASE_URL
  (variable d'environnement), différente en local (serveur de dev Django)
  et en production (bucket cloud / CDN) — sans jamais changer le contenu
  de la base ni le code des serializers.
- Chaque fichier uploadé reçoit un nom garanti unique (uuid4 + extension
  d'origine) pour éviter tout doublon/écrasement, même si deux utilisateurs
  uploadent une photo qui s'appelle "photo.jpg" au même moment.
"""

import uuid
from pathlib import Path

from django.conf import settings
from django.core.files.storage import default_storage

# Extensions acceptées pour les uploads d'images.
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 Mo


class InvalidImageError(ValueError):
    pass


def store_uploaded_image(uploaded_file, subdir):
    """
    Sauvegarde un fichier uploadé (objet Django UploadedFile) sous un nom
    unique dans MEDIA_ROOT/<subdir>/ (ou dans le bucket cloud configuré si
    STORAGES a été basculé vers un backend S3/Cloudinary — voir README).

    Retourne le CHEMIN RELATIF à stocker en base (jamais l'URL complète).
    """
    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise InvalidImageError(
            f"Format non supporté ({ext or 'inconnu'}). Formats acceptés : "
            f"{', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}."
        )
    if uploaded_file.size > MAX_IMAGE_SIZE_BYTES:
        raise InvalidImageError("Image trop volumineuse (5 Mo maximum).")

    # uuid4 : collision statistiquement impossible, indépendant du nom
    # d'origine du fichier envoyé par le client.
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    relative_path = f"{subdir.strip('/')}/{unique_filename}"
    saved_path = default_storage.save(relative_path, uploaded_file)
    return saved_path


def delete_stored_image(relative_path):
    """Supprime un fichier précédemment stocké (best-effort, ignore les erreurs)."""
    if relative_path:
        try:
            default_storage.delete(relative_path)
        except Exception:
            pass


def absolute_media_url(relative_path):
    """
    Reconstruit l'URL publique complète à partir du chemin relatif stocké
    en base. Retourne None si aucun chemin n'est renseigné.
    """
    if not relative_path:
        return None
    # Si jamais une valeur legacy contient déjà une URL complète (import
    # de données existantes, ancien format), on la laisse telle quelle
    # plutôt que de produire une URL cassée.
    if relative_path.startswith("http://") or relative_path.startswith("https://"):
        return relative_path
    return f"{settings.MEDIA_BASE_URL}/{relative_path.lstrip('/')}"
