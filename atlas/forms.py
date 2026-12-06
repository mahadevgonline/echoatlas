from datetime import date
from decimal import Decimal
from django import forms
from django.db.models import Q
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import *

class SignupForm(UserCreationForm):
    email=forms.EmailField(required=True)
    class Meta: model=User; fields=('username','email')

class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected=True
    def __init__(self,attrs=None): super().__init__({'multiple':True,'accept':'image/*',**(attrs or {})})
    def value_from_datadict(self,data,files,name): return files.getlist(name)

class MultiFileField(forms.FileField):
    widget=MultiFileInput
    def clean(self,data,initial=None):
        from django.core.files.images import get_image_dimensions
        out=[]
        for f in (data or []):
            f=super().clean(f,initial)
            for v in Memory._meta.get_field('then_photo').validators: v(f)
            if not get_image_dimensions(f)[0]: raise forms.ValidationError('One of the files is not a valid image.')
            out.append(f)
        return out

class MemoryForm(forms.ModelForm):
    place_name=forms.CharField(max_length=160,label='Place name',required=False)
    plate=forms.ModelChoiceField(queryset=Plate.objects.none(),required=False,label='Sketchbook plate')
    latitude=forms.DecimalField(max_digits=9,decimal_places=6,min_value=-90,max_value=90,required=False,widget=forms.HiddenInput)
    longitude=forms.DecimalField(max_digits=9,decimal_places=6,min_value=-180,max_value=180,required=False,widget=forms.HiddenInput)
    photos=MultiFileField(required=False,label='Photographs')
    class Meta:
        model=Memory; fields=['title','story','category','memory_date','privacy','audio','then_photo','now_photo','then_date','now_date']
        widgets={'memory_date':forms.DateInput(attrs={'type':'date'}),'then_date':forms.DateInput(attrs={'type':'date'}),'now_date':forms.DateInput(attrs={'type':'date'}),'story':forms.Textarea(attrs={'rows':5})}
    def __init__(self,*a,user=None,**k):
        super().__init__(*a,**k)
        q=Q(builtin=True)|Q(owner=user) if user else Q(builtin=True)
        self.fields['plate'].queryset=Plate.objects.filter(q)
    def clean(self):
        d=super().clean()
        if not d.get('plate') and (d.get('latitude') is None or d.get('longitude') is None):
            raise forms.ValidationError('Choose a sketchbook plate or click a spot on the map.')
        if bool(d.get('then_photo'))!=bool(d.get('now_photo')): raise forms.ValidationError('Then & Now needs both an old and a present-day photograph.')
        return d
    def save(self,owner):
        c=self.cleaned_data
        pl=c.get('plate'); lat,lng=c.get('latitude'),c.get('longitude')
        if (lat is None or lng is None) and pl and pl.latitude is not None: lat,lng=pl.latitude,pl.longitude
        place=None
        if lat is not None and lng is not None:
            place,_=Place.objects.get_or_create(latitude=round(lat,6),longitude=round(lng,6),defaults={'name':c.get('place_name') or (pl.place_name or pl.title if pl else 'Pinned place')})
        m=super().save(commit=False); m.owner=owner; m.place=place; m.plate=pl; m.save()
        for f in c['photos']: MemoryMedia.objects.create(memory=m,image=f)
        return m

class CapsuleForm(forms.ModelForm):
    class Meta:
        model=TimeCapsule; fields=['title','message','photo','unlock_date']
        widgets={'unlock_date':forms.DateInput(attrs={'type':'date'}),'message':forms.Textarea(attrs={'rows':5})}
    def clean_unlock_date(self):
        d=self.cleaned_data['unlock_date']
        if d<=date.today(): raise forms.ValidationError('Unlock date must be in the future.')
        return d


class PlateForm(forms.ModelForm):
    class Meta:
        model=Plate; fields=['title','place_name','image']
    def clean_image(self):
        f=self.cleaned_data.get('image')
        if not f: raise forms.ValidationError('Upload an image for the page.')
        return f
