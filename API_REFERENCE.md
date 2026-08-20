# Naluki API — Référence complète (succès + erreurs)

Base URL locale : `http://localhost:8000/api/v1/`
JSON, **camelCase** partout (conversion automatique côté serveur).

Chaque endpoint ci-dessous a été **testé réellement** contre le code (pas de réponses inventées).

---

## 0. À lire avant tout

### Authentification
```
Authorization: Bearer <access_token>
```
Access token : 60 min. Refresh token : 30 jours (rotatif : `POST /auth/refresh/` renvoie un nouveau refresh à chaque appel).

### Enveloppe d'erreur — **format unique pour toutes les erreurs de l'API**
```json
{
  "error": {
    "code": "validation_error",
    "message": "Message lisible directement affichable à l'utilisateur",
    "details": { "email": ["Un objet user avec ce champ email existe déjà."] }
  }
}
```
- `code` ∈ `validation_error | unauthenticated | permission_denied | not_found | method_not_allowed | error`
- `message` : toujours une phrase affichable telle quelle.
- `details` : `null`, ou un objet `{ "nomDuChamp": ["erreur1", "erreur2"] }`, ou `{ "nonFieldErrors": [...] }` pour une erreur qui ne concerne pas un champ précis (ex. "identifiants invalides").

**Codes HTTP utilisés** : `200`, `201`, `204` (succès) · `400` (validation) · `401` (pas connecté / token invalide) · `403` (connecté mais rôle/permission insuffisante) · `404` (introuvable) · `405` (mauvaise méthode HTTP sur une URL valide).

### Pagination
Toutes les listes marquées **[paginé]** renvoient :
```json
{ "count": 42, "next": "http://.../?page=2", "previous": null, "results": [ ... ] }
```
`?page=N` pour naviguer. 20 résultats/page.

### Erreurs communes à (quasiment) tous les endpoints protégés 🔒
Pas besoin de les répéter à chaque section — elles s'appliquent partout où 🔒 est indiqué.

**401 — pas de token / token invalide ou expiré**
```json
{ "error": { "code": "unauthenticated", "message": "Informations d'authentification non fournies.",
  "details": { "detail": "Informations d'authentification non fournies." } } }
```
ou (token présent mais expiré/invalide) :
```json
{ "error": { "code": "unauthenticated", "message": "Token is invalid",
  "details": { "detail": "Token is invalid", "code": "token_not_valid" } } }
```
→ dans les deux cas, le client doit rediriger vers l'écran de connexion (et tenter `POST /auth/refresh/` avant si un refresh token est encore disponible).

**403 — connecté mais rôle incorrect (routes `/pro/*`, `/admin/*`)**
```json
{ "error": { "code": "permission_denied", "message": "Vous n'avez pas la permission d'effectuer cette action.",
  "details": { "detail": "Vous n'avez pas la permission d'effectuer cette action." } } }
```

**404 — ressource introuvable**
```json
{ "error": { "code": "not_found", "message": "No Place matches the given query.",
  "details": { "detail": "No Place matches the given query." } } }
```

---

## 1. Authentification

### `POST /auth/register/`
**Payload**
```json
{ "fullName": "Jean Moukoko", "email": "jean@example.com", "phone": "+242061234567", "password": "SuperSecret123", "role": "customer" }
```
`phone` et `role` optionnels (`role` ∈ `customer`\|`professional`, jamais `admin`).

✅ **201**
```json
{
  "user": { "id": 5, "fullName": "Jean Moukoko", "email": "jean@example.com", "phone": "+242061234567",
    "avatarUrl": null, "role": "customer", "isVerified": false, "isActive": true,
    "createdAt": "2026-08-06T10:57:00.001383+01:00" },
  "tokens": { "access": "eyJ...", "refresh": "eyJ..." }
}
```
❌ **400** — email/téléphone déjà utilisé
```json
{ "error": { "code": "validation_error", "message": "Une erreur est survenue.",
  "details": { "email": ["Un objet user avec ce champ email existe déjà."] } } }
```
❌ **400** — mot de passe trop faible
```json
{ "error": { "code": "validation_error", "message": "Une erreur est survenue.",
  "details": { "password": ["Ce mot de passe est trop court. Il doit contenir au minimum 8 caractères."] } } }
```
❌ **400** — champ requis manquant : `details: { "fullName": ["Ce champ est obligatoire."] }` (même schéma pour `email`, `password`).

---

### `POST /auth/login/`
**Payload** : `{ "identifier": "jean@example.com", "password": "SuperSecret123" }` (`identifier` = email **ou** téléphone)

✅ **200** — identique à `user`+`tokens` de register.
❌ **400** — identifiants invalides OU compte désactivé
```json
{ "error": { "code": "validation_error", "message": "Une erreur est survenue.",
  "details": { "nonFieldErrors": ["Identifiants invalides."] } } }
```
(même corps si le compte existe mais `isActive=false`, message `"Ce compte est désactivé."`)

---

### `POST /auth/refresh/`
**Payload** : `{ "refresh": "eyJ..." }`

✅ **200** : `{ "access": "eyJ...", "refresh": "eyJ..." }`
❌ **401** — refresh invalide/expiré
```json
{ "error": { "code": "unauthenticated", "message": "Token is invalid",
  "details": { "detail": "Token is invalid", "code": "token_not_valid" } } }
```
→ le client doit alors forcer une reconnexion complète (`/auth/login/`).

---

### `GET /auth/me/`  🔒
✅ **200** : objet `user` (forme de register/login).
Erreurs : seulement le 401 générique ci-dessus.

---

### `POST /auth/me/avatar/`  🔒
**Payload** : `multipart/form-data`, champ `avatar` = fichier (`.jpg`/`.jpeg`/`.png`/`.webp`, 5 Mo max).

✅ **201** : objet `user` mis à jour, `avatarUrl` = URL absolue prête à afficher.
❌ **400** — champ manquant
```json
{ "error": { "code": "validation_error", "message": "Champ 'avatar' manquant.", "details": null } }
```
❌ **400** — extension refusée
```json
{ "error": { "code": "validation_error", "message": "Format non supporté (.exe). Formats acceptés : .jpeg, .jpg, .png, .webp.", "details": null } }
```
❌ **400** — fichier trop lourd : `"message": "Image trop volumineuse (5 Mo maximum)."`

---

## 2. Catégories & Lieux

### `GET /categories/`
Public, non paginé.
✅ **200**
```json
[ { "id": 1, "name": "Restaurants", "slug": "restaurants", "icon": "utensils" } ]
```
Pas d'erreur possible (lecture seule, publique).

---

### `GET /places/`  **[paginé]**
Public — uniquement les lieux `status = approved`.
**Query params** (tous optionnels) : `category` (slug), `city`, `area`, `min_rating`, `price_level`, `search`

✅ **200**
```json
{ "count": 1, "next": null, "previous": null,
  "results": [ {
    "id": 1, "name": "Le Chill Restaurant", "type": "Cuisine africaine",
    "category": { "id": 1, "name": "Restaurants", "slug": "restaurants", "icon": null },
    "city": "Brazzaville", "area": "Bacongo", "priceLevel": 2,
    "rating": "4.6", "reviewCount": 128, "isOpen": true,
    "coverImageUrl": "http://localhost:8000/media/places/1/cover/xxx.jpg",
    "latitude": null, "longitude": null
  } ] }
```
⚠️ `rating` est une **chaîne** (`"4.6"`), à parser en `double`.
Pas d'erreur possible (query params invalides sont simplement ignorés, pas de 400).

---

### `GET /places/{id}/`
Public si `approved`. Si `pending`/`rejected` : visible seulement par le propriétaire ou un admin connecté.

✅ **200**
```json
{
  "id": 1, "owner": 4, "name": "Le Chill Restaurant", "type": "Cuisine africaine",
  "category": { "id": 1, "name": "Restaurants", "slug": "restaurants", "icon": null },
  "description": "Restaurant lounge au cœur de Bacongo...",
  "city": "Brazzaville", "area": "Bacongo", "address": null,
  "latitude": null, "longitude": null, "priceLevel": 2,
  "rating": "4.6", "reviewCount": 128, "isOpen": true,
  "coverImageUrl": "http://localhost:8000/media/places/1/cover/xxx.jpg",
  "status": "approved",
  "photos": [ { "id": 1, "imageUrl": "http://localhost:8000/media/places/1/gallery/yyy.jpg", "position": 0 } ],
  "amenities": [ { "id": 1, "name": "Wi-Fi", "icon": "wifi" } ],
  "recentReviews": [ { "id": 10, "user": 2, "userName": "Sonia B.", "userAvatarUrl": null,
    "rating": 5, "comment": "Très bon restaurant !", "createdAt": "2026-05-10T09:00:00Z" } ],
  "createdAt": "2024-05-10T09:00:00Z"
}
```
❌ **404** — id inexistant, OU lieu non approuvé consulté par quelqu'un qui n'est ni le propriétaire ni un admin (volontairement 404 et non 403, pour ne pas révéler qu'un lieu "caché" existe) :
```json
{ "error": { "code": "not_found", "message": "No Place matches the given query.", "details": { "detail": "No Place matches the given query." } } }
```

---

## 3. Favoris  🔒 (toutes les routes)

### `GET /favorites/`  **[paginé]**
✅ **200**
```json
{ "count": 1, "next": null, "previous": null,
  "results": [ { "id": 3, "place": { "...PlaceListSerializer..." }, "placeId": 1, "createdAt": "2026-08-06T10:00:00Z" } ] }
```

### `POST /favorites/`
**Payload** : `{ "placeId": 1 }`

✅ **201** : même forme qu'un item de la liste ci-dessus.
❌ **400** — lieu déjà en favoris
```json
{ "error": { "code": "validation_error", "message": "Ce lieu est déjà dans vos favoris.",
  "details": { "nonFieldErrors": ["Ce lieu est déjà dans vos favoris."] } } }
```
❌ **400** — `placeId` inexistant : `details: { "placeId": ["Clé primaire «\u00a0999\u00a0» non valide - l'objet n'existe pas."] }`

### `DELETE /favorites/{place_id}/`
(`place_id` = id du **lieu**, pas de l'objet favori)

✅ **204** — corps vide.
❌ **404** — ce lieu n'est pas dans les favoris de l'utilisateur
```json
{ "error": { "code": "not_found", "message": "Favori introuvable.", "details": null } }
```

---

## 4. Réservations & Paiement  🔒 (toutes les routes)

### `GET /bookings/`  **[paginé]**
**Query param optionnel** : `?status=pending|confirmed|cancelled`

✅ **200**
```json
{ "count": 1, "next": null, "previous": null,
  "results": [ {
    "id": 7, "place": { "...PlaceListSerializer..." },
    "bookingDate": "2026-08-01", "bookingTime": "20:00:00", "guests": 2,
    "notes": null, "status": "confirmed",
    "payments": [ { "id": 3, "booking": 7, "method": "airtel_money", "amount": "0.00",
      "currency": "XAF", "status": "paid", "transactionReference": "MOCK-7-...",
      "paidAt": "2026-08-06T10:57:33Z", "createdAt": "2026-08-06T10:57:33Z" } ],
    "createdAt": "2026-08-06T10:57:33Z"
  } ] }
```

### `POST /bookings/`
**Payload** : `{ "place": 1, "bookingDate": "2026-08-01", "bookingTime": "20:00:00", "guests": 2, "notes": "Table près de la fenêtre" }`
⚠️ le champ est **`place`** (id), pas `placeId` — incohérence connue avec `/favorites/`, gardée telle quelle sauf si tu veux que je l'harmonise.

✅ **201** : booking complet (forme ci-dessus, `payments: []`, `status: "pending"`).
❌ **400** — champs requis manquants
```json
{ "error": { "code": "validation_error", "message": "Une erreur est survenue.",
  "details": { "place": ["Ce champ est obligatoire."], "bookingDate": ["Ce champ est obligatoire."], "bookingTime": ["Ce champ est obligatoire."] } } }
```
❌ **400** — lieu non approuvé
```json
{ "error": { "code": "validation_error", "message": "Une erreur est survenue.",
  "details": { "place": ["Ce lieu n'est pas disponible à la réservation."] } } }
```

### `POST /bookings/{id}/pay/`
Mock — crée un paiement `paid` immédiatement, passe la réservation en `confirmed`.
**Payload** : `{ "method": "airtel_money" }` (`airtel_money`\|`mtn_money`\|`card`\|`cash`)

✅ **201**
```json
{ "id": 3, "booking": 7, "method": "airtel_money", "amount": "0.00", "currency": "XAF",
  "status": "paid", "transactionReference": "MOCK-7-1784887053",
  "paidAt": "2026-08-06T10:57:33Z", "createdAt": "2026-08-06T10:57:33Z" }
```
❌ **400** — méthode invalide
```json
{ "error": { "code": "validation_error", "message": "Une erreur est survenue.",
  "details": { "method": ["«\u00a0bitcoin\u00a0» n'est pas un choix valide."] } } }
```
❌ **404** — réservation inexistante ou n'appartenant pas à l'utilisateur connecté
```json
{ "error": { "code": "not_found", "message": "Réservation introuvable.", "details": null } }
```

---

## 5. Avis

### `GET /places/{id}/reviews/`  **[paginé]**
Public.
✅ **200** — ajoute `ratingBreakdown` en plus de la pagination standard :
```json
{ "count": 1, "next": null, "previous": null,
  "results": [ { "id": 10, "user": 2, "userName": "Sonia B.", "userAvatarUrl": null,
    "rating": 5, "comment": "Très bon restaurant !", "createdAt": "2026-05-10T09:00:00Z" } ],
  "ratingBreakdown": { "1": 0, "2": 0, "3": 0, "4": 0, "5": 1 } }
```

### `POST /places/{id}/reviews/`  🔒
**Payload** : `{ "rating": 5, "comment": "Top !" }` (`comment` optionnel, `rating` entier 1–5)

✅ **201** : objet avis créé.
❌ **400** — déjà un avis sur ce lieu
```json
{ "error": { "code": "validation_error", "message": "Vous avez déjà laissé un avis pour ce lieu.",
  "details": { "nonFieldErrors": ["Vous avez déjà laissé un avis pour ce lieu."] } } }
```
❌ **400** — note hors plage
```json
{ "error": { "code": "validation_error", "message": "Une erreur est survenue.",
  "details": { "rating": ["La note doit être comprise entre 1 et 5."] } } }
```
Recalcule automatiquement `place.rating`/`reviewCount` (signal serveur, rien à faire côté client à part rafraîchir la fiche lieu).

---

## 6. Événements

### `GET /events/`  **[paginé]**
Public. **Query param** : `?period=upcoming|today|weekend` (défaut `upcoming`)

✅ **200**
```json
{ "count": 1, "next": null, "previous": null,
  "results": [ { "id": 1, "organizer": null, "place": null, "title": "Concert Extra Musica",
    "venue": "Institut Français", "description": "Concert live.",
    "coverImageUrl": null, "startAt": "2026-08-24T19:00:00Z", "endAt": null } ] }
```
Pas d'erreur possible (lecture seule, publique, `period` invalide retombe silencieusement sur `upcoming`).

---

## 7. Parcours (Itinéraires)

### `GET /itineraries/`  **[paginé]**
Public.
✅ **200**
```json
{ "count": 1, "next": null, "previous": null,
  "results": [ {
    "id": 1, "title": "Food Tour", "subtitle": "Les meilleurs restos",
    "description": "Une sélection des meilleures adresses gourmandes.", "coverImageUrl": null,
    "places": [
      { "place": { "...PlaceListSerializer..." }, "position": 0 },
      { "place": { "...PlaceListSerializer..." }, "position": 1 }
    ]
  } ] }
```
Pas d'erreur possible.

---

## 8. Espace Professionnel  🔒 (toutes les routes, rôle `professional`)

Un compte pro = **un seul établissement** (`Place.owner = utilisateur connecté`).
❌ **403** si le rôle n'est pas `professional` (voir enveloppe générique §0).
❌ **404** si aucun lieu n'est associé à ce compte : `"message": "No Place matches the given query."`

### `GET /pro/dashboard/`
✅ **200**
```json
{ "placeId": 1, "summary": { "views": 2476, "searches": 902, "calls": 156 },
  "daily": [ { "date": "2026-07-30", "views": 280, "searches": 120, "calls": 20 } ] }
```

### `GET /pro/listing/`
✅ **200**
```json
{ "id": 1, "category": 1, "name": "Le Chill Restaurant", "type": "Cuisine africaine",
  "description": "...", "city": "Brazzaville", "area": "Bacongo", "address": null,
  "latitude": null, "longitude": null, "priceLevel": 2, "isOpen": true,
  "coverImageUrl": "http://localhost:8000/media/places/1/cover/xxx.jpg",
  "status": "approved", "rating": "4.6", "reviewCount": 128,
  "photos": [ { "id": 1, "imageUrl": "http://.../gallery/yyy.jpg", "position": 0 } ],
  "amenities": [ { "id": 1, "name": "Wi-Fi", "icon": "wifi" } ] }
```

### `PATCH /pro/listing/`
**Payload** (tout sous-ensemble) : `category`, `name`, `type`, `description`, `city`, `area`, `address`, `latitude`, `longitude`, `priceLevel`, `isOpen`
⚠️ `status`, `rating`, `reviewCount`, `coverImageUrl`, `photos` sont **en lecture seule** ici (couverture/galerie passent par les endpoints d'upload dédiés ci-dessous).

✅ **200** : fiche mise à jour (même forme que GET).
❌ **400** — ex. `priceLevel` hors plage : `details: { "priceLevel": ["Assurez-vous que cette valeur est inférieure ou égale à 4."] }`

### `POST /pro/listing/cover/`
**Payload** : `multipart/form-data`, champ `cover` (image).
✅ **201** : fiche complète mise à jour, `coverImageUrl` en URL absolue. Supprime l'ancienne image du stockage.
❌ **400** : mêmes cas que `/auth/me/avatar/` (champ manquant, extension refusée, >5 Mo).

### `POST /pro/listing/photos/`
**Payload** : `multipart/form-data`, champ `photo` (image) + `position` optionnel (entier).
✅ **201**
```json
{ "id": 5, "imageUrl": "http://localhost:8000/media/places/1/gallery/zzz.webp", "position": 1 }
```
❌ **400** : mêmes cas que ci-dessus (champ manquant/extension/taille).

### `DELETE /pro/listing/photos/{photo_id}/`
✅ **204** — corps vide. Supprime aussi le fichier du stockage.
❌ **404** — photo inexistante ou n'appartenant pas à son lieu.

### `GET /pro/bookings/`  **[paginé]**
Même forme que `GET /bookings/` (réservations **reçues** sur son établissement). Query param optionnel `?status=`.

### `GET /pro/promotions/`  **[paginé]**
✅ **200**
```json
{ "count": 1, "next": null, "previous": null,
  "results": [ { "id": 1, "place": 1, "title": "-20% sur les plats", "description": "Du 20 Mai au 30 Juin",
    "discountPercent": 20, "startDate": "2024-05-20", "endDate": "2024-06-30",
    "status": "active", "isCurrentlyActive": true, "createdAt": "2026-08-06T10:00:00Z" } ] }
```

### `POST /pro/promotions/`
**Payload** : `{ "title": "Happy Hour", "description": "17h-20h", "discountPercent": null, "startDate": "2026-07-01", "endDate": "2026-12-31", "status": "active" }`
(`place` déduit automatiquement, ne pas l'envoyer)

✅ **201** : promotion créée.
❌ **400** — champs requis manquants (`title`, `startDate`, `endDate`) : même schéma `{"champ": ["Ce champ est obligatoire."]}`.

### `GET /pro/reviews/`  **[paginé]**
Même forme que `GET /places/{id}/reviews/` (avec `ratingBreakdown`), scoping = avis reçus sur son établissement.

---

## 9. Back-office Admin  🔒 (toutes les routes, rôle `admin`)

### `GET /admin/moderation/`  **[paginé]**
✅ **200** : lieux `status = pending`, forme identique à `GET /places/{id}/` (§2).

### `POST /admin/moderation/{place_id}/approve/`
Pas de payload.
✅ **200** : lieu mis à jour (`status: "approved"`, `reviewedBy`, `reviewedAt` renseignés).
❌ **404** — id inexistant.

### `POST /admin/moderation/{place_id}/reject/`
Idem, `status: "rejected"`.

### `GET /admin/stats/`
✅ **200**
```json
{ "usersCount": 128, "placesCount": 42, "placesPendingCount": 3, "bookingsCount": 310, "revenueTotal": "0.00" }
```
⚠️ `revenueTotal` = somme de `payments.amount` où `status = paid`. Reste à `"0.00"` tant que les vrais montants ne sont pas saisis (le mock actuel crée les paiements avec `amount = 0`).

---

## 10. Récapitulatif rapide

| Méthode | Chemin | Auth | Rôle | Succès | Erreurs principales |
|---|---|---|---|---|---|
| POST | `/auth/register/` | non | — | 201 | 400 |
| POST | `/auth/login/` | non | — | 200 | 400 |
| POST | `/auth/refresh/` | non | — | 200 | 401 |
| GET | `/auth/me/` | 🔒 | tous | 200 | 401 |
| POST | `/auth/me/avatar/` | 🔒 | tous | 201 | 400, 401 |
| GET | `/categories/` | non | — | 200 | — |
| GET | `/places/` | non | — | 200 | — |
| GET | `/places/{id}/` | non* | — | 200 | 404 |
| GET | `/favorites/` | 🔒 | tous | 200 | 401 |
| POST | `/favorites/` | 🔒 | tous | 201 | 400, 401 |
| DELETE | `/favorites/{place_id}/` | 🔒 | tous | 204 | 401, 404 |
| GET | `/bookings/` | 🔒 | tous | 200 | 401 |
| POST | `/bookings/` | 🔒 | tous | 201 | 400, 401 |
| POST | `/bookings/{id}/pay/` | 🔒 | tous | 201 | 400, 401, 404 |
| GET | `/places/{id}/reviews/` | non | — | 200 | — |
| POST | `/places/{id}/reviews/` | 🔒 | tous | 201 | 400, 401 |
| GET | `/events/` | non | — | 200 | — |
| GET | `/itineraries/` | non | — | 200 | — |
| GET | `/pro/dashboard/` | 🔒 | professional | 200 | 401, 403, 404 |
| GET/PATCH | `/pro/listing/` | 🔒 | professional | 200 | 400, 401, 403, 404 |
| POST | `/pro/listing/cover/` | 🔒 | professional | 201 | 400, 401, 403, 404 |
| POST | `/pro/listing/photos/` | 🔒 | professional | 201 | 400, 401, 403, 404 |
| DELETE | `/pro/listing/photos/{id}/` | 🔒 | professional | 204 | 401, 403, 404 |
| GET | `/pro/bookings/` | 🔒 | professional | 200 | 401, 403, 404 |
| GET/POST | `/pro/promotions/` | 🔒 | professional | 200/201 | 400, 401, 403, 404 |
| GET | `/pro/reviews/` | 🔒 | professional | 200 | 401, 403, 404 |
| GET | `/admin/moderation/` | 🔒 | admin | 200 | 401, 403 |
| POST | `/admin/moderation/{id}/approve\|reject/` | 🔒 | admin | 200 | 401, 403, 404 |
| GET | `/admin/stats/` | 🔒 | admin | 200 | 401, 403 |

*sauf lieux non approuvés → réservé au propriétaire/admin (404 sinon).

## Documentation interactive
- Swagger UI : `GET /api/v1/docs/`
- Schéma OpenAPI brut : `GET /api/v1/schema/`
