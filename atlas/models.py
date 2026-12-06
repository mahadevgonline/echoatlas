from datetime import date
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator, FileExtensionValidator
from django.db import models

from django.utils.deconstruct import deconstructible
@deconstructible
class max_mb:
    def __init__(self,n): self.n=n
    def __call__(self,f):
        if f.size>self.n*1024*1024: raise ValidationError(f'File too large (max {self.n} MB).')
    def __eq__(self,o): return isinstance(o,max_mb) and o.n==self.n
IMG=[FileExtensionValidator(['jpg','jpeg','png','webp']),max_mb(8)]
AUD=[FileExtensionValidator(['mp3','wav','ogg','webm','m4a']),max_mb(15)]
PRIVACY=[('private','Only me'),('public','Public')]

class UserProfile(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='profile')
    photo=models.ImageField(upload_to='profiles/',blank=True,validators=IMG)
    bio=models.CharField(max_length=240,blank=True)
    default_privacy=models.CharField(max_length=8,choices=PRIVACY,default='private')
    def __str__(self): return self.user.username

class MemoryCategory(models.Model):
    name=models.CharField(max_length=60,unique=True)
    class Meta: verbose_name_plural='categories'
    def __str__(self): return self.name

class Place(models.Model):
    name=models.CharField(max_length=160)
    latitude=models.DecimalField(max_digits=9,decimal_places=6,validators=[MinValueValidator(-90),MaxValueValidator(90)])
    longitude=models.DecimalField(max_digits=9,decimal_places=6,validators=[MinValueValidator(-180),MaxValueValidator(180)])
    class Meta: constraints=[models.UniqueConstraint(fields=['latitude','longitude'],name='uniq_place_coords')]
    def __str__(self): return self.name

class Plate(models.Model):
    """A page of the sketchbook. Built-in plates ship with the theme; users can add their own."""
    slug=models.SlugField(max_length=80,unique=True)
    title=models.CharField(max_length=120)
    place_name=models.CharField(max_length=120,blank=True)
    image=models.ImageField(upload_to='plates/',blank=True,validators=IMG)
    builtin=models.BooleanField(default=False)
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.CASCADE,related_name='plates')
    latitude=models.DecimalField(max_digits=9,decimal_places=6,null=True,blank=True)
    longitude=models.DecimalField(max_digits=9,decimal_places=6,null=True,blank=True)
    order=models.PositiveIntegerField(default=100)
    class Meta: ordering=['order','id']
    def __str__(self): return self.title

class Memory(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='memories')
    title=models.CharField(max_length=140)
    story=models.TextField(max_length=5000)
    place=models.ForeignKey(Place,null=True,blank=True,on_delete=models.PROTECT,related_name='memories')
    plate=models.ForeignKey(Plate,null=True,blank=True,on_delete=models.SET_NULL,related_name='memories')
    category=models.ForeignKey(MemoryCategory,on_delete=models.PROTECT)
    memory_date=models.DateField()
    privacy=models.CharField(max_length=8,choices=PRIVACY,default='private')
    audio=models.FileField(upload_to='audio/',blank=True,validators=AUD)
    then_photo=models.ImageField(upload_to='thennow/',blank=True,validators=IMG)
    now_photo=models.ImageField(upload_to='thennow/',blank=True,validators=IMG)
    then_date=models.DateField(null=True,blank=True)
    now_date=models.DateField(null=True,blank=True)
    hidden=models.BooleanField(default=False,help_text='Hidden by an admin')
    created=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-memory_date','-created']
    def clean(self):
        if self.memory_date and self.memory_date>date.today(): raise ValidationError({'memory_date':'Memory date cannot be in the future.'})
    def cover(self):
        m=self.media.first()
        return m.image.url if m else (self.then_photo.url if self.then_photo else '')
    def __str__(self): return self.title

class MemoryMedia(models.Model):
    memory=models.ForeignKey(Memory,on_delete=models.CASCADE,related_name='media')
    image=models.ImageField(upload_to='memories/',validators=IMG)

class TimeCapsule(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='capsules')
    title=models.CharField(max_length=140)
    message=models.TextField(max_length=5000)
    photo=models.ImageField(upload_to='capsules/',blank=True,validators=IMG)
    unlock_date=models.DateField()
    created=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['unlock_date']
    @property
    def locked(self): return self.unlock_date>date.today()

class SavedMemory(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='saved')
    memory=models.ForeignKey(Memory,on_delete=models.CASCADE)
    created=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['user','memory'],name='uniq_saved')]

class Report(models.Model):
    memory=models.ForeignKey(Memory,on_delete=models.CASCADE,related_name='reports')
    reporter=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    reason=models.CharField(max_length=300)
    resolved=models.BooleanField(default=False)
    created=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['memory','reporter'],name='uniq_report')]
