from django.urls import path

from . import views

app_name = "storefront"
urlpatterns = [
    path("", views.index, name="index"),
    path("delete/<int:id>", views.delete_image, name="delete_image"),
    path("upload/<int:id>", views.upload_images, name="upload_images"),
    path("select-featured-images/<int:id>", views.select_featured_images, name="select_featured_images"),
]