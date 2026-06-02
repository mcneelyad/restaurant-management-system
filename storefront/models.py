from datetime import timezone
import os

from django.db import models

from utils.constants import days_of_the_week

def transform_image_path(instance, filename):
    restaurant_name = instance.restaurant.name.replace(' ', '_')
    return os.path.join(f"static/images/restaurant_images/{restaurant_name}", filename)

class FeaturedImage(models.Model):
    image = models.ImageField(upload_to='featured_images/')
    description = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.description or "Featured Image"

class RestuarantProfile(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    featured_images = models.ManyToManyField(FeaturedImage, blank=True)
    social_links = models.JSONField(default=dict, blank=True)  # e.g., {'facebook': 'url', 'instagram': 'url'}
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class RestaurantImage(models.Model):
    restaurant = models.ForeignKey(RestuarantProfile, on_delete=models.CASCADE)
    image = models.ImageField(upload_to=transform_image_path)

    def __str__(self):
        return f"{self.restaurant.name} Image"

class BusinessHours(models.Model):
    restaurant = models.ForeignKey(RestuarantProfile, on_delete=models.CASCADE)
    day = models.CharField(max_length=3, choices=days_of_the_week)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)