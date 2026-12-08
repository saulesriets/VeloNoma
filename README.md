
# VeloNoma

Vienkāršs velosipēdu nomas sistēmas prototips.

## Izmantotās tehnoloģijas

- Python
- Flask
- SQLAlchemy
- PostgreSQL
- HTML
- CSS
- Bootstrap

## Funkcionālie moduļi

### M1 — Lietotāju pārvaldība
- Lietotāja reģistrācija
- Lietotāja pieslēgšanās
- Profila rediģēšana

### M2 — Sludinājumu pārvaldība
- Sludinājuma pievienošana
- Sludinājumu filtrēšana
- Sludinājuma rediģēšana

### M3 — Nomas pieprasījumu pārvaldība
- Pieprasījuma izveide
- Pieprasījuma apstiprināšana
- Pieprasījuma noraidīšana

Pārējās sistēmas funkcijas ir deaktivizētas.

## Datubāze

Sistēmā tiek izmantotas piecas tabulas:

1. Lietotaji
2. Sludinajumi
3. Atteli
4. N_Pieteikumi
5. N_Ligumi

## Lokālā palaišana

1. Izveidot Python virtuālo vidi.
2. Instalēt requirements.txt pakotnes.
3. Palaist app.py.
4. Atvērt http://127.0.0.1:5000.

Lokālai testēšanai tiek izmantota SQLite datubāze.
Izvietojot sistēmu Render, tiek izmantota PostgreSQL datubāze.
