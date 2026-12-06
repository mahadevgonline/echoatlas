import datetime, random
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw
from io import BytesIO
from atlas.models import *

PLACES=[("Padmanabhaswamy Temple, Thiruvananthapuram",8.4828,76.9439,"Historical places","Evenings here smelled of jasmine and ghee lamps. Grandfather walked us round the gopuram every festival."),
("Napier Museum, Thiruvananthapuram",8.5074,76.9559,"Childhood","School trips to the museum gardens, racing the peacocks on the lawn."),
("Kovalam Beach",8.4004,76.9787,"Travel","First time seeing the sea. The lighthouse felt like the tallest thing in the world."),
("Varkala Cliff",8.7379,76.7163,"Friends","We sat on the cliff edge with chai until the sun dropped into the Arabian Sea."),
("University College, Thiruvananthapuram",8.5009,76.9490,"Education","The corridors where we argued about exams and dreams in equal measure."),
("Veli Tourist Village",8.5176,76.8892,"Family","Sunday boat rides with the whole family squeezed into one paddle boat.")]
PAL=[("#f6c9a8","#e07a5f"),("#ffe9b0","#f2a541"),("#d9c4e8","#6b4c8a"),("#bfe0e6","#3d7a8a"),("#f3d1c8","#a45a52"),("#e8dcb8","#8a7a3d")]
def img(i,label):
    a,b=PAL[i%6]; im=Image.new('RGB',(800,600),a); d=ImageDraw.Draw(im)
    d.ellipse((520,60,720,260),fill=b); d.polygon([(0,600),(0,420),(250,300),(500,430),(800,330),(800,600)],fill=b); d.text((24,24),label[:40],fill="#3a2a22")
    buf=BytesIO(); im.save(buf,'JPEG',quality=85); return ContentFile(buf.getvalue(),name=f'seed{i}.jpg')

class Command(BaseCommand):
    help='Create categories, a demo user and sample memories (real coordinates)'
    def handle(self,*a,**k):
        for n in ["Childhood","Family","Friends","Education","Travel","Historical places","Special moments","Other"]: MemoryCategory.objects.get_or_create(name=n)
        u,new=User.objects.get_or_create(username='demo',defaults={'email':'demo@example.com'})
        if new: u.set_password('echoatlas123'); u.save(); UserProfile.objects.create(user=u)
        if Memory.objects.filter(owner=u).exists(): return self.stdout.write('Already seeded.')
        for i,(name,la,lo,cat,story) in enumerate(PLACES):
            p,_=Place.objects.get_or_create(latitude=la,longitude=lo,defaults={'name':name})
            m=Memory(owner=u,title=name.split(',')[0],story=story,place=p,category=MemoryCategory.objects.get(name=cat),memory_date=datetime.date(2008+i,3+i,10),privacy='public')
            if i==0: m.then_photo=img(0,'Then, 2008'); m.now_photo=img(3,'Now'); m.then_date=datetime.date(2008,1,1); m.now_date=datetime.date.today()
            m.save(); MemoryMedia.objects.create(memory=m,image=img(i,name))
        self.stdout.write('Seeded. Login: demo / echoatlas123')
