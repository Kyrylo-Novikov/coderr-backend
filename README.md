# Coderr/ – Backend

Coderr/ ist eine Marktplatz-Plattform für IT-Dienstleistungen. Business-User stellen Angebote mit drei Varianten (basic, standard, premium) ein, Kunden suchen, buchen und bewerten sie. Dieses Repository enthält die REST-API (Django + DRF); das Frontend liegt im Repository [`project.Coderr`](https://github.com/Kyrylo-Novikov/project.Coderr).

---

## Installation

Voraussetzung: Python 3.12+ (passend zu Django 6.1) und eine aktivierte virtuelle Umgebung.

```bash
git clone https://github.com/Kyrylo-Novikov/coderr-backend.git
cd coderr-backend

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Danach:

- API: `http://127.0.0.1:8000/api/`

Uploads landen in `media/uploads/` und werden im Debug-Modus über `/media/` ausgeliefert.

---

## Tech-Stack

| Bereich      | Technologie                                      |
| ------------ | ------------------------------------------------ |
| Framework    | Django 6.1.3, Django REST Framework 3.18.3       |
| Filter/Suche | django-filter 26.2                               |
| Datenbank    | SQLite (`db.sqlite3`)                            |
| CORS         | django-cors-headers 4.9.0 (lokale Origins)       |
| Auth         | DRF TokenAuthentication                          |
| Tests        | Django `TestCase` / DRF `APITestCase` (87 Tests) |

---

## Projektstruktur

```
coderr-backend/
├── core/            # Settings, Root-URLs, WSGI/ASGI
├── auth_app/        # CustomUser, Registrierung, Login
├── profile_app/     # Profile, Business-/Customer-Listen, base-info
├── offers_app/      # Angebote und Angebotsdetails
├── orders_app/      # Bestellungen und Status-Zähler
├── reviews_app/     # Bewertungen
├── media/uploads/   # Profil- und Angebotsbilder
├── requirements.txt
└── manage.py
```

Jede App folgt demselben Aufbau: `models.py`, `api/views.py`, `api/serializers.py`, `api/urls.py`, `api/permissions.py` (wo nötig) und Tests – `offers_app`, `orders_app` und `reviews_app` nutzen ein `tests/`-Paket mit gemeinsamem `base.py`, `auth_app` und `profile_app` eine einzelne `tests.py`.

---

## Features

- **Auth:** Registrierung als `customer` oder `business`, Passwort wird gehasht, Token wird direkt mitgeliefert. Login per Username/Passwort.
- **Profile:** Profil wird bei Registrierung automatisch angelegt. Owner dürfen `file`, `location`, `tel`, `description`, `working_hours` sowie `first_name`, `last_name`, `email` ändern; alle anderen lesen nur.
- **Angebote:** Ein Angebot besteht aus genau drei Details (basic, standard, premium) mit Preis, Revisionen, Lieferzeit und Feature-Liste. Suche, Filter, Sortierung und Pagination inklusive.
- **Bestellungen:** Beim Buchen wird ein Angebotsdetail als Snapshot in die Bestellung kopiert. Nur der Business-User der Bestellung darf den Status setzen.
- **Bewertungen:** Kunden bewerten Business-User mit 1–5 Sternen. Ein Review pro Kunde/Business-Paar; nur der Reviewer darf bearbeiten oder löschen.
- **base-info:** Aggregierte Kennzahlen für die Landingpage (Angebote, Reviews, Business-Profile, Durchschnittsrating).

---

## API

Alle Routen liegen unter `/api/`. Authentifizierung über den Header `Authorization: Token <token>`.

| Methode            | Endpoint                                         | Beschreibung                     | Zugriff               |
| ------------------ | ------------------------------------------------ | -------------------------------- | --------------------- |
| POST               | `/api/registration/`                             | Registrieren, liefert Token      | Jeder                 |
| POST               | `/api/login/`                                    | Login, liefert Token             | Jeder                 |
| GET, PATCH         | `/api/profile/{user_id}/`                        | Profil lesen / bearbeiten        | auth / Owner          |
| GET                | `/api/profiles/business/`                        | Alle Business-Profile            | auth                  |
| GET                | `/api/profiles/customer/`                        | Alle Customer-Profile            | auth                  |
| GET                | `/api/base-info/`                                | App-Kennzahlen                   | öffentlich            |
| GET, POST          | `/api/offers/`                                   | Angebote listen / erstellen      | GET: Jeder / business |
| GET, PATCH, DELETE | `/api/offers/{id}/`                              | Angebot lesen / ändern / löschen | GET: Jeder / Owner    |
| GET                | `/api/offerdetails/{id}/`                        | Einzelnes Angebotsdetail         | auth                  |
| GET, POST          | `/api/orders/`                                   | Eigene Bestellungen / anlegen    | auth / customer       |
| PATCH              | `/api/orders/{id}/`                              | Status ändern                    | auth / Business-Owner |
| GET                | `/api/order-count/{business_user_id}/`           | Laufende Aufträge                | auth                  |
| GET                | `/api/completed-order-count/{business_user_id}/` | Abgeschlossene Aufträge          | auth                  |
| GET, POST          | `/api/reviews/`                                  | Bewertungen listen / erstellen   | auth / customer       |
| PATCH, DELETE      | `/api/reviews/{id}/`                             | Bewertung ändern / löschen       | auth / Reviewer       |

**Query-Parameter `/api/offers/`:** `creator_id`, `min_price`, `max_delivery_time`, `search` (Titel, Beschreibung), `ordering` (`updated_at`, `min_price`), `page`, `page_size`.

**Query-Parameter `/api/reviews/`:** `business_user`, `reviewer`, `ordering` (`updated_at`, `rating`).

---

## Datenmodell

| Modell        | Kernfelder                                                              | Beziehung                        |
| ------------- | ----------------------------------------------------------------------- | -------------------------------- |
| `CustomUser`  | `type` (customer/business), `email` (unique)                            | Basis für alle Rollen            |
| `Profile`     | `file`, `location`, `tel`, `description`, `working_hours`               | 1:1 zu `CustomUser`              |
| `Offer`       | `title`, `image`, `description`                                         | n:1 zu Business-User             |
| `OfferDetail` | `offer_type`, `revisions`, `delivery_time_in_days`, `price`, `features` | n:1 zu `Offer`                   |
| `Order`       | Snapshot der Detail-Felder, `status`                                    | n:1 zu Customer und Business     |
| `Review`      | `rating` (1–5), `description`                                           | n:1 zu Business, n:1 zu Reviewer |

---

## Tests

```bash
python manage.py test             # alle Apps
python manage.py test auth_app    # nur Registrierung & Login
python manage.py test profile_app # nur Profile & Base-Info
python manage.py test offers_app  # nur Angebote
python manage.py test reviews_app # nur Bewertungen
python manage.py test orders_app  # nur Bestellungen
```

Getestet werden Statuscodes, Berechtigungen (Rollen und Ownership) und Validierungsfehler.

---

## Frontend-Anbindung

Das Frontend liegt im Repository [`project.Coderr`](https://github.com/Kyrylo-Novikov/project.Coderr) und wird über Live Server gestartet. Die Basis-URLs stehen dort in `shared/scripts/config.js`:

```javascript
const API_BASE_URL = "http://127.0.0.1:8000/api/";
const STATIC_BASE_URL = "http://127.0.0.1:8000/";
```

---

## Bekannte Einschränkungen

- `SECRET_KEY`, `DEBUG = True` und `ALLOWED_HOSTS = []` stehen fest in `core/settings.py` – nicht produktionsreif.
- SQLite als Datenbank; `db.sqlite3` ist per `.gitignore` ausgeschlossen und wird lokal mit `migrate` erzeugt.
- Pagination der Angebotsliste startet bei `page_size = 1` (max. 100); das Frontend setzt `PAGE_SIZE = 6`.
- CORS erlaubt nur die lokalen Live-Server-Origins `127.0.0.1` und `localhost` auf Port 5500 und 5501 – für den Produktivbetrieb müssen echte Origins hinterlegt werden.

---

## Lizenz

Dieses Backend steht unter der MIT-Lizenz (siehe `LICENSE`). Das zugehörige Frontend ([project.Coderr](https://github.com/Kyrylo-Novikov/project.Coderr)) wurde von der Developer Akademie GmbH bereitgestellt und unterliegt ausschließlich deren Lern- und Portfolio-Bedingungen (siehe [LICENSE.md](https://github.com/Kyrylo-Novikov/project.Coderr/blob/main/LICENSE.md)).

**Entwickelt im Rahmen des Weiterbildungsprogramms der Developer Akademie GmbH.**

---

# Coderr/ – Backend (English)

Coderr/ is a marketplace platform for IT services. Business users publish offers with three variants (basic, standard, premium); customers search, book and review them. This repository contains the REST API (Django + DRF); the frontend lives in the [`project.Coderr`](https://github.com/Kyrylo-Novikov/project.Coderr) repository.

## Installation

Requirement: Python 3.12+ (matching Django 6.1) and an activated virtual environment.

```bash
git clone https://github.com/Kyrylo-Novikov/coderr-backend.git
cd coderr-backend

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Then:

- API: `http://127.0.0.1:8000/api/`

Uploads are stored in `media/uploads/` and served via `/media/` in debug mode.

## Tech Stack

| Area             | Technology                                       |
| ---------------- | ------------------------------------------------ |
| Framework        | Django 6.1.3, Django REST Framework 3.18.3       |
| Filtering/search | django-filter 26.2                               |
| Database         | SQLite (`db.sqlite3`)                            |
| CORS             | django-cors-headers 4.9.0 (local origins)        |
| Auth             | DRF TokenAuthentication                          |
| Tests            | Django `TestCase` / DRF `APITestCase` (87 tests) |

## Project Structure

```
coderr-backend/
├── core/            # Settings, root URLs, WSGI/ASGI
├── auth_app/        # CustomUser, registration, login
├── profile_app/     # Profiles, business/customer lists, base-info
├── offers_app/      # Offers and offer details
├── orders_app/      # Orders and status counters
├── reviews_app/     # Reviews
├── media/uploads/   # Profile and offer images
├── requirements.txt
└── manage.py
```

Every app follows the same layout: `models.py`, `api/views.py`, `api/serializers.py`, `api/urls.py`, `api/permissions.py` (where needed) and tests – `offers_app`, `orders_app` and `reviews_app` use a `tests/` package with a shared `base.py`, while `auth_app` and `profile_app` keep a single `tests.py`.

## Features

- **Auth:** Registration as `customer` or `business`, password hashing, token returned immediately. Login with username/password.
- **Profiles:** A profile is created automatically on registration. Owners may edit `file`, `location`, `tel`, `description`, `working_hours` as well as `first_name`, `last_name` and `email`; everyone else has read-only access.
- **Offers:** An offer consists of exactly three details (basic, standard, premium) with price, revisions, delivery time and a feature list. Includes search, filters, ordering and pagination.
- **Orders:** Booking copies an offer detail as a snapshot into the order. Only the order's business user may change the status.
- **Reviews:** Customers rate business users from 1 to 5. One review per customer/business pair; only the reviewer may edit or delete it.
- **base-info:** Aggregated metrics for the landing page (offers, reviews, business profiles, average rating).

## API

All routes live under `/api/`. Authentication uses the header `Authorization: Token <token>`.

| Method             | Endpoint                                         | Description                  | Access                 |
| ------------------ | ------------------------------------------------ | ---------------------------- | ---------------------- |
| POST               | `/api/registration/`                             | Register, returns token      | public                 |
| POST               | `/api/login/`                                    | Log in, returns token        | public                 |
| GET, PATCH         | `/api/profile/{user_id}/`                        | Read / update profile        | auth / owner           |
| GET                | `/api/profiles/business/`                        | All business profiles        | auth                   |
| GET                | `/api/profiles/customer/`                        | All customer profiles        | auth                   |
| GET                | `/api/base-info/`                                | App metrics                  | public                 |
| GET, POST          | `/api/offers/`                                   | List / create offers         | public (GET)/ business |
| GET, PATCH, DELETE | `/api/offers/{id}/`                              | Read / update / delete offer | public (GET)/ owner    |
| GET                | `/api/offerdetails/{id}/`                        | Single offer detail          | auth                   |
| GET, POST          | `/api/orders/`                                   | Own orders / create order    | auth / customer        |
| PATCH              | `/api/orders/{id}/`                              | Update status                | auth / business owner  |
| GET                | `/api/order-count/{business_user_id}/`           | Orders in progress           | auth                   |
| GET                | `/api/completed-order-count/{business_user_id}/` | Completed orders             | auth                   |
| GET, POST          | `/api/reviews/`                                  | List / create reviews        | auth / customer        |
| PATCH, DELETE      | `/api/reviews/{id}/`                             | Update / delete review       | auth / reviewer        |

**Query params `/api/offers/`:** `creator_id`, `min_price`, `max_delivery_time`, `search` (title, description), `ordering` (`updated_at`, `min_price`), `page`, `page_size`.

**Query params `/api/reviews/`:** `business_user`, `reviewer`, `ordering` (`updated_at`, `rating`).

## Data Model

| Model         | Key fields                                                              | Relation                         |
| ------------- | ----------------------------------------------------------------------- | -------------------------------- |
| `CustomUser`  | `type` (customer/business), `email` (unique)                            | base for all roles               |
| `Profile`     | `file`, `location`, `tel`, `description`, `working_hours`               | 1:1 with `CustomUser`            |
| `Offer`       | `title`, `image`, `description`                                         | n:1 to business user             |
| `OfferDetail` | `offer_type`, `revisions`, `delivery_time_in_days`, `price`, `features` | n:1 to `Offer`                   |
| `Order`       | snapshot of detail fields, `status`                                     | n:1 to customer and business     |
| `Review`      | `rating` (1–5), `description`                                           | n:1 to business, n:1 to reviewer |

## Tests

```bash
python manage.py test             # all apps
python manage.py test auth_app    # registration & login only
python manage.py test profile_app # profiles & base-info only
python manage.py test offers_app  # offers only
python manage.py test reviews_app # reviews only
python manage.py test orders_app  # orders only
```

The suite covers status codes, permissions (roles and ownership) and validation errors.

## Frontend Integration

The frontend lives in the [`project.Coderr`](https://github.com/Kyrylo-Novikov/project.Coderr) repository and is started via Live Server. Base URLs are defined there in `shared/scripts/config.js`:

```javascript
const API_BASE_URL = "http://127.0.0.1:8000/api/";
const STATIC_BASE_URL = "http://127.0.0.1:8000/";
```

## Known Limitations

- `SECRET_KEY`, `DEBUG = True` and `ALLOWED_HOSTS = []` are hardcoded in `core/settings.py` – not production ready.
- SQLite as database; `db.sqlite3` is excluded via `.gitignore` and created locally with `migrate`.
- Offer list pagination starts at `page_size = 1` (max 100); the frontend sets `PAGE_SIZE = 6`.
- CORS only allows the local Live Server origins `127.0.0.1` and `localhost` on ports 5500 and 5501 – real origins must be configured for production.

## License

This backend is released under the MIT License (see `LICENSE`). The corresponding frontend ([project.Coderr](https://github.com/Kyrylo-Novikov/project.Coderr)) was provided by Developer Akademie GmbH and is subject exclusively to its learning and portfolio terms (see [LICENSE.md](https://github.com/Kyrylo-Novikov/project.Coderr/blob/main/LICENSE.md)).

**Developed as part of the Developer Akademie GmbH advanced training program.**
