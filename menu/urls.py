from django.urls import path

from . import views

app_name = "menu"

urlpatterns = [
    path("", views.get_menu, name="get_menu"),
    path("<int:id>/", views.get_menu_item, name="get_menu_item"),
    path("categories/<int:id>/items/", views.get_category_items, name="get_category_items"),

    path("categories/", views.get_categories, name="get_categories"),
    path("categories/<int:id>/", views.get_category, name="get_category"),

    path("specials/", views.get_specials, name="get_specials"),

    path("images/", views.get_menu_images, name="get_menu_images"),
    path("images/upload/", views.upload_menu_image, name="upload_menu_image"),
    
]
