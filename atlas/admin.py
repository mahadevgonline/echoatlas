from django.contrib import admin
from django.db.models import Count
from .models import *
admin.site.site_header='EchoAtlas admin'
@admin.register(Memory)
class MemoryAdmin(admin.ModelAdmin):
    list_display=('title','owner','place','privacy','hidden','created'); list_filter=('privacy','hidden','category'); search_fields=('title','owner__username')
    actions=['hide','unhide']
    @admin.action(description='Hide selected memories')
    def hide(self,r,qs): qs.update(hidden=True)
    @admin.action(description='Unhide selected memories')
    def unhide(self,r,qs): qs.update(hidden=False)
@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display=('memory','reporter','reason','resolved','created'); list_filter=('resolved',); actions=['resolve']
    @admin.action(description='Mark resolved')
    def resolve(self,r,qs): qs.update(resolved=True)
    def changelist_view(self,request,extra_context=None):
        from django.contrib.auth.models import User
        extra_context={'title':f'Reports  |  {User.objects.count()} users, {Memory.objects.count()} memories, {Place.objects.count()} places, {Report.objects.filter(resolved=False).count()} open reports'}
        return super().changelist_view(request,extra_context)
for mdl in (MemoryCategory,Place,TimeCapsule,SavedMemory,UserProfile,MemoryMedia): admin.site.register(mdl)
