# SecLog Analyzer

## Жобаның мақсаты

SecLog Analyzer — ақпараттық қауіпсіздік оқиғаларын есепке алу, CSV журналдарын тазалау, деректерді базаға сақтау және күдікті әрекеттерді талдау жүйесі.

## Қолданылатын технологиялар

- Python 3.13
- Django 5.2
- Pandas
- Matplotlib
- SQLite

## Жобаны іске қосу

1. Виртуалды ортаны белсендіру:

```powershell
.venv\Scripts\activate
```

2. Тәуелділіктерді орнату:

```powershell
pip install -r requirements.txt
```

3. Миграцияларды орындау:

```powershell
python manage.py migrate
```

4. Әкімші аккаунтын жасау:

```powershell
python manage.py createsuperuser
```

5. Серверді іске қосу:

```powershell
python manage.py runserver
```

Сайтты ашу: http://127.0.0.1:8000/

## Тест жүргізу

```powershell
python manage.py check
python manage.py test
```

## Жоба құрылымы

- `shopstat/` — Django жобасының баптаулары.
- `logs/` — қауіпсіздік оқиғаларын өңдеу және талдау қосымшасы.
- `logs/cleaning.py` — CSV деректерін тазалау.
- `logs/charts.py` — графиктерді құру.
- `logs/analytics.py` — күдікті IP мекенжайларын талдау.
- `logs/services.py` — деректерді базаға сақтау.
- `logs/templates/` — HTML шаблондары.
- `data/` — CSV файлдары.

## Қауіпсіздік ескертуі

Құпиясөздерді, SECRET_KEY мәнін және жеке деректерді ашық репозиторийге жүктемеңіз.