import os
import django
import pymongo

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from quotes.models import Author, Quote, Tag  # модели из Django

# Подключаемся к MongoDB
client = pymongo.MongoClient('mongodb+srv://Neformal:2002fikyc2002@cluster0.jkkgrxt.mongodb.net/')
db = client['NeFoRMaL']

def migrate_authors():
    authors_collection = db['authors']
    for a in authors_collection.find():
        author, created = Author.objects.get_or_create(
            fullname=a.get('fullname', ''),
            defaults={
                'born_date': a.get('born_date', ''),
                'born_location': a.get('born_location', ''),
                'description': a.get('description', ''),
            }
        )
        print(f'Author {"created" if created else "exists"}: {author.fullname}')

def migrate_quotes():
    quotes_collection = db['quotes']
    for q in quotes_collection.find():
        try:
            author = Author.objects.get(fullname=q.get('author', ''))
        except Author.DoesNotExist:
            print(f'Author not found for quote: {q.get("text")[:30]}...')
            continue

        quote, created = Quote.objects.get_or_create(
            text=q.get('text', ''),
            author=author
        )

        tags = q.get('tags', [])
        for tag_name in tags:
            tag, _ = Tag.objects.get_or_create(name=tag_name)
            quote.tags.add(tag)

        print(f'Quote {"created" if created else "exists"}: {quote.text[:30]}...')

if __name__ == '__main__':
    migrate_authors()
    migrate_quotes()
    print("Миграция завершена")