from django.contrib import admin

from .models import MenuItem, MenuCategory, Special, DailySpecial

admin.site.register(MenuItem)
admin.site.register(MenuCategory)
admin.site.register(Special)
admin.site.register(DailySpecial)