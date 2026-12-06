from django.urls import path
from . import views as v
urlpatterns=[
 path('',v.sketchbook,name='landing'),path('api/plates/<slug:slug>/memories/',v.plate_memories,name='plate_memories'),path('plates/new/',v.plate_new,name='plate_new'),path('signup/',v.signup,name='signup'),
 path('map/',v.map_view,name='map'),path('api/memories/',v.memories_json,name='memories_json'),
 path('memory/new/',v.create,name='create'),path('memory/<int:pk>/',v.detail,name='detail'),
 path('memory/<int:pk>/delete/',v.delete,name='delete'),path('memory/<int:pk>/save/',v.save_toggle,name='save'),path('memory/<int:pk>/report/',v.report,name='report'),
 path('community/',v.community,name='community'),path('then-and-now/',v.thennow,name='thennow'),
 path('dashboard/',v.dashboard,name='dashboard'),
 path('capsule/new/',v.capsule_new,name='capsule_new'),path('capsule/<int:pk>/',v.capsule,name='capsule'),
]
