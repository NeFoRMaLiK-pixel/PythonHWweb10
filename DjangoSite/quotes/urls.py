from django.urls import path
from .views import (
    home,
    register_view,
    login_view,
    logout_view,
    add_author,
    add_quote,
    author_detail,
    quotes_by_tag,
    import_data,
    clear_database,
)

urlpatterns = [
    path('', home, name='home'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('add-author/', add_author, name='add_author'),
    path('add-quote/', add_quote, name='add_quote'),
    path('author/<int:author_id>/', author_detail, name='author_detail'),
    path('tag/<str:tag_name>/', quotes_by_tag, name='quotes_by_tag'),
    path('import-data/', import_data, name='import_data'),
    path('clear-db/', clear_database, name='clear_database'),
]