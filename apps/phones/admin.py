from django.contrib import admin
from . models import *

class SubAdmin(admin.ModelAdmin):
    list_display = [field.name for field in Sub._meta.fields]
    list_display_links = ['email']                      # клик по имейлу
    list_filter = ['name']
    search_fields = ['name', 'email']
    fields = ['name', 'email']

    #inlines =
    #list_display = ['id'] + [field.name for field in Sub._meta.fields if field.name != 'id']      клик по айди
    #exclude =



admin.site.register(Sub, SubAdmin)