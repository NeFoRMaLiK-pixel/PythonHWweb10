import json
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, AuthorForm, QuoteForm
from .models import Quote, Author, Tag
from django.core.paginator import Paginator
from django.db.models import Count

def home(request):
    quotes_list = Quote.objects.all().order_by('-id')  # Новые сверху
    paginator = Paginator(quotes_list, 5)  # 5 цитат на страницу

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'quotes/home.html', {'page_obj': page_obj})

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'quotes/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'quotes/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def add_author(request):
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = AuthorForm()
    return render(request, 'quotes/add_author.html', {'form': form})

@login_required
def add_quote(request):
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            quote = form.save(commit=False)
            quote.save()
            tags_str = form.cleaned_data['tags']
            tag_names = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
            for tag_name in tag_names:
                tag, _ = Tag.objects.get_or_create(name=tag_name)
                quote.tags.add(tag)
            return redirect('home')
    else:
        form = QuoteForm()
    return render(request, 'quotes/add_quote.html', {'form': form})

def author_detail(request, author_id):
    author = get_object_or_404(Author, id=author_id)
    return render(request, 'quotes/author_detail.html', {'author': author})

def quotes_by_tag(request, tag_name):
    tag = Tag.objects.get(name=tag_name)
    quotes = Quote.objects.filter(tags=tag)
    return render(request, 'quotes/quotes_by_tag.html', {'tag': tag, 'quotes': quotes})

def home(request):
    quotes_list = Quote.objects.all().order_by('-id')
    paginator = Paginator(quotes_list, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Топ 10 тегов по количеству цитат
    top_tags = Tag.objects.annotate(num_quotes=Count('quotes')).order_by('-num_quotes')[:10]


    return render(request, 'quotes/home.html', {'page_obj': page_obj, 'top_tags': top_tags})

@login_required
def import_data(request):
    if request.method == "POST":
        try:
            with open('authors.json', 'r', encoding='utf-8') as f:
                authors_data = json.load(f)
            with open('quotes.json', 'r', encoding='utf-8') as f:
                quotes_data = json.load(f)

            authors_map = {}
            # Импорт авторов без удаления
            for a in authors_data:
                author, created = Author.objects.get_or_create(
                    fullname=a['fullname'],
                    defaults={
                        'born_date': a.get('born_date', ''),
                        'born_location': a.get('born_location', ''),
                        'description': a.get('description', '')
                    }
                )
                authors_map[a['fullname']] = author

            # Импорт цитат без дубликатов
            for q in quotes_data:
                author = authors_map.get(q['author'])
                if not author:
                    continue

                quote, created = Quote.objects.get_or_create(
                    text=q['text'],
                    author=author
                )

                # Добавление тегов
                for tag_name in q.get('tags', []):
                    tag, _ = Tag.objects.get_or_create(name=tag_name)
                    quote.tags.add(tag)

            messages.success(request, "Данные успешно импортированы без удаления и дублирования!")
        except Exception as e:
            messages.error(request, f"Ошибка импорта: {e}")

        return redirect('home')

    return redirect('home')

@login_required
def clear_database(request):
    if request.method == "POST":
        # Удаляем цитаты и авторов
        Quote.objects.all().delete()
        Author.objects.all().delete()
        messages.success(request, "База данных очищена!")
    return redirect('home')