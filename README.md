# Naluki — Backend Django

Backend REST (Django + DRF) pour l'application Flutter Naluki. Se connecte à
la base MySQL **existante** (`naluki`, 16 tables déjà créées via
`naluki_database.sql` + `naluki_seed_data.sql`) — ce projet ne recrée **rien** :
il aligne ses modèles dessus et utilise `migrate --fake-initial`.

## 1. Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# -> éditez .env : DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT selon votre MySQL local
```

`mysqlclient` nécessite les en-têtes de développement MySQL/MariaDB sur la
machine (`sudo apt install default-libmysqlclient-dev build-essential` sous
Ubuntu/Debian, ou `brew install mysql-client` sous macOS) avant `pip install`.

## 2. Brancher Django sur la base existante — ⚠️ étape critique

Les migrations Django sont **déjà écrites** dans ce projet (un dossier
`migrations/` par app) et décrivent exactement le schéma qui existe déjà en
base. Il ne faut **pas** les laisser créer les tables une seconde fois : on
les marque comme "déjà appliquées" avec `--fake-initial`.

```bash
python manage.py migrate --fake-initial
```

Cette commande :
- crée les tables techniques de Django qui n'existent pas encore chez vous
  (`django_migrations`, `django_content_type`, `auth_permission`, `auth_group`,
  `django_session`, etc. — nouvelles tables, aucun conflit avec vos 16 tables) ;
- **ne touche à aucune** des 16 tables `users`, `categories`, `places`, etc. :
  elle les marque juste comme migrées, sans exécuter le moindre `CREATE TABLE`
  dessus, puisque Django voit qu'elles correspondent déjà aux migrations.

Si un jour vous modifiez un modèle (nouveau champ, etc.), la marche à suivre
normale reprend : `makemigrations` puis `migrate` exécutera un vrai `ALTER
TABLE` uniquement pour ce changement.

### Vérification rapide

```bash
python manage.py check
python manage.py showmigrations   # tout doit être coché [X]
python manage.py runserver
```

Puis testez `GET http://localhost:8000/api/v1/categories/` — si vos
catégories de seed apparaissent, la connexion à la base existante fonctionne.

## 3. Créer un compte admin de test (optionnel)

Comme la base contient déjà un utilisateur `admin@naluki.cg` (voir
`naluki_seed_data.sql`), son mot de passe est un hash factice
(`CHANGE_ME_dev_password_hash`) et **ne fonctionnera pas** tel quel. Deux
options :

```bash
# Option A : générer un vrai hash Django et l'UPDATE en SQL
python manage.py shell -c "from django.contrib.auth.hashers import make_password; print(make_password('VotreMotDePasse'))"
# puis en SQL : UPDATE users SET password_hash = '<hash affiché>' WHERE email = 'admin@naluki.cg';

# Option B : créer un nouveau compte admin via la commande Django
python manage.py createsuperuser
# (demande email, full_name, password — crée directement un role='admin')
```

## 4. Documentation API

- Swagger UI : `http://localhost:8000/api/v1/docs/`
- Schéma OpenAPI brut : `http://localhost:8000/api/v1/schema/`

## 5. Structure du projet

```
config/          réglages Django, urls racine, gestion d'erreurs DRF
accounts/        User custom (mappé sur `users`), JWT, permissions par rôle
places/          Category, Place, PlacePhoto, Amenity, PlaceStatsDaily
favorites/        Favorite
bookings/        Booking + endpoint de paiement mock
payments/        Payment (utilisé par bookings, pas d'endpoints propres)
reviews/         Review + recalcul auto de places.rating/review_count
events/          Event
itineraries/     Itinerary, ItineraryPlace
promotions/      Promotion (exposé via /pro/promotions/)
pro/             Vues de l'espace professionnel (dashboard, listing, etc.)
                 — pas de modèles propres, agrège les autres apps
moderation/      Vues du back-office admin (modération, stats globales)
                 — pas de modèles propres
```

Une app par domaine, comme demandé, plutôt qu'une seule grosse app.

## 6. Choix techniques notables (à connaître avant de modifier le code)

- **`accounts.User`** hérite de `AbstractBaseUser` mais **pas** de
  `PermissionsMixin` : pas de champs `is_superuser`/`groups`/`user_permissions`
  en base (ils n'existent pas dans `users`). Les autorisations par rôle
  passent par des classes de permission DRF (`accounts/permissions.py` :
  `IsCustomer`, `IsProfessional`, `IsAdminRole`, `IsOwnerOfPlace`), pas par le
  framework de permissions Django.
- Le champ `password_hash` de la table `users` est remappé sur l'attribut
  standard `password` d'AbstractBaseUser (via `db_column`), donc
  `make_password`/`check_password` fonctionnent normalement.
- `last_login` (champ standard d'AbstractBaseUser) est désactivé
  (`last_login = None`) car cette colonne n'existe pas dans `users` — on évite
  ainsi de modifier le schéma juste pour ce tracking.
- **`place_amenities`** (table pivot sans colonne `id`, clé primaire
  composite `(place_id, amenity_id)`) est mappée avec
  `models.CompositePrimaryKey` (disponible depuis Django 5.2). Le modèle
  `PlaceAmenity` fonctionne normalement pour `bulk_create`, `filter().delete()`,
  `.get(place=..., amenity=...)`, etc.
- **Paiement mock** : `POST /bookings/{id}/pay/` crée un `Payment` avec le
  statut `paid` immédiatement et passe la réservation en `confirmed` — pas de
  vraie passerelle Mobile Money pour l'instant, conformément à la spec.
- **Un lieu par compte professionnel** : les endpoints `/pro/*` supposent
  qu'un utilisateur `role=professional` est `owner` d'un seul `Place` (c'est
  la structure actuelle de la table `places`, `owner_id` étant une simple FK
  1-vers-plusieurs). Si un pro doit un jour gérer plusieurs établissements,
  ces vues devront être adaptées (ex. accepter un `place_id` en paramètre).
- **Sérialisation camelCase** : les modèles/serializers restent en
  snake_case côté Python (convention DRF standard) ; la conversion vers
  camelCase pour le client Flutter est automatique via
  `djangorestframework-camel-case` au niveau du renderer/parser — vous
  envoyez et recevez du JSON camelCase sans rien faire de spécial dans les
  serializers.

## 7. Endpoints implémentés

Tous les endpoints listés dans la spec d'origine sont implémentés (auth,
places/catégories, favoris, réservations/paiement mock, avis, événements,
parcours, espace pro, back-office admin), plus 3 endpoints d'upload d'images
ajoutés ensuite (voir section suivante). Voir Swagger (`/api/v1/docs/`) pour
le détail des schémas de requête/réponse, et `API_REFERENCE.md` pour un
résumé complet avec exemples de payloads/réponses.

## 8. Images — stockage local en test, cloud en production

**Principe** : la base de données ne stocke jamais d'URL complète, seulement
un **chemin relatif** (ex. `places/3/cover/82d75c2be6.jpg`) dans les colonnes
existantes (`avatar_url`, `cover_image_url`, `place_photos.image_url`, etc. —
aucune colonne renommée ni ajoutée). L'URL publique complète est reconstruite
à la volée par l'API à partir de la variable d'environnement
`MEDIA_BASE_URL`, qui change selon l'environnement :

| Environnement | `STORAGE_BACKEND` | `MEDIA_BASE_URL` (exemple) | Où vivent les fichiers |
|---|---|---|---|
| Local / test | `local` (défaut) | `http://localhost:8000/media` | disque local (`MEDIA_ROOT`), servis par Django lui-même en `DEBUG=True` |
| Production | `s3` | `https://cdn.naluki.cg` ou l'URL du bucket | bucket S3-compatible (AWS S3, DigitalOcean Spaces, Backblaze B2...) |

Passer de local à cloud ne change **aucun code** ni la base de données :
seules les variables d'environnement changent (`STORAGE_BACKEND=s3` +
`AWS_STORAGE_BUCKET_NAME`/`AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY`/
`AWS_S3_REGION_NAME` + `MEDIA_BASE_URL`), après avoir installé les deux
dépendances optionnelles listées dans `requirements.txt`
(`pip install django-storages boto3`).

**Anti-collision de noms** : chaque fichier uploadé est renommé en
`<uuid4><extension>` (ex. `82d75c2be69548ee83102dae4b44d1dc.jpg`) avant
d'être stocké — le nom d'origine envoyé par le client (`photo.jpg`,
`IMG_0001.png`...) n'est jamais utilisé tel quel, donc deux utilisateurs
peuvent uploader un fichier avec le même nom sans jamais s'écraser
mutuellement. Voir `core/media.py`.

**Validation** : extensions acceptées `.jpg`, `.jpeg`, `.png`, `.webp` ; taille
max 5 Mo (configurable dans `core/media.py`).

### Endpoints d'upload

| Méthode | Chemin | Champ multipart | Rôle |
|---|---|---|---|
| POST | `/api/v1/auth/me/avatar/` | `avatar` | tous (son propre avatar) |
| POST | `/api/v1/pro/listing/cover/` | `cover` | professional (son établissement) |
| POST | `/api/v1/pro/listing/photos/` | `photo` (+ `position` optionnel) | professional |
| DELETE | `/api/v1/pro/listing/photos/{photo_id}/` | — | professional |

Ces routes remplacent l'ancien champ `coverImageUrl` du `PATCH
/pro/listing/`, qui est maintenant **en lecture seule** (on ne modifie plus
l'image via une URL arbitraire fournie par le client, uniquement via upload
réel — plus sûr et cohérent avec le stockage local/cloud).

## 9. Ce qui n'a pas été implémenté (hors périmètre, comme demandé)

- Vraie intégration Mobile Money / carte bancaire
- Notifications push (la table `notifications` existe mais n'a pas encore
  d'endpoint dédié ni de service d'envoi — à ajouter si besoin, structure
  identique aux autres apps)
- Géolocalisation temps réel / carte interactive
- Mode hors-ligne (sujet Flutter)

## 10. Incohérences relevées entre la spec et le schéma réel

Aucune. Le fichier `naluki_database.sql` fourni correspond exactement à la
description des 16 tables donnée dans le prompt (types, contraintes CHECK,
clés uniques, index).
