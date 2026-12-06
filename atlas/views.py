import re
from datetime import date
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
import json, hashlib
from pathlib import Path
from django.http import JsonResponse, Http404, HttpResponse
from django.template.loader import render_to_string
from django.templatetags.static import static
from django.utils.text import slugify
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .forms import *
from .models import *

def visible(user):
    q=Q(privacy='public')
    if user.is_authenticated: q|=Q(owner=user)
    return Memory.objects.filter(q,hidden=False).select_related('place','category','owner').prefetch_related('media')

def filtered(qs,g):
    if g.get('q'): qs=qs.filter(Q(title__icontains=g['q'])|Q(place__name__icontains=g['q'])|Q(story__icontains=g['q']))
    if g.get('category','').isdigit(): qs=qs.filter(category_id=g['category'])
    for k,f in (('from','memory_date__gte'),('to','memory_date__lte')):
        if g.get(k):
            try: qs=qs.filter(**{f:date.fromisoformat(g[k])})
            except ValueError: pass
    return qs

def landing_old(r):
    pub=Memory.objects.filter(privacy='public',hidden=False).select_related('place','category','owner').prefetch_related('media')
    feats=list(pub[:6])
    photos=[m.cover() for m in pub[:30] if m.cover()]
    return render(r,'atlas/landing.html',{'featured':feats,'photos':photos,'photos_json':json.dumps(photos),'then_now':pub.exclude(then_photo='').first(),'places':Place.objects.filter(memories__privacy='public').distinct()[:30]})

def signup(r):
    f=SignupForm(r.POST or None)
    if f.is_valid():
        u=f.save(); UserProfile.objects.create(user=u); login(r,u); return redirect('dashboard')
    return render(r,'registration/signup.html',{'form':f})

def map_view(r): return render(r,'atlas/map.html',{'categories':MemoryCategory.objects.all()})

def memories_json(r):
    out=[]
    for m in filtered(visible(r.user).filter(place__isnull=False),r.GET)[:500]:
        out.append({'id':m.id,'title':m.title,'lat':float(m.place.latitude),'lng':float(m.place.longitude),'place':m.place.name,'category':m.category.name,'date':m.memory_date.isoformat(),'cover':m.cover(),'mine':m.owner_id==r.user.id,'excerpt':m.story[:110]})
    return JsonResponse({'memories':out})

def detail(r,pk):
    m=get_object_or_404(visible(r.user),pk=pk)
    return render(r,'atlas/detail.html',{'m':m,'saved':r.user.is_authenticated and SavedMemory.objects.filter(user=r.user,memory=m).exists(),'same_place':visible(r.user).filter(place=m.place).exclude(pk=m.pk)[:6] if m.place_id else []})

@login_required
def create(r):
    init={'privacy':getattr(getattr(r.user,'profile',None),'default_privacy','private')}
    if r.GET.get('plate'):
        pl=Plate.objects.filter(slug=r.GET['plate']).filter(Q(builtin=True)|Q(owner=r.user)).first()
        if pl: init['plate']=pl.pk
    f=MemoryForm(r.POST or None,r.FILES or None,user=r.user,initial=init)
    if r.method=='POST' and f.is_valid():
        m=f.save(r.user); messages.success(r,'Memory saved.'); return redirect('detail',pk=m.pk)
    return render(r,'atlas/memory_form.html',{'form':f})

@login_required
@require_POST
def delete(r,pk):
    m=get_object_or_404(Memory,pk=pk,owner=r.user); m.delete(); messages.success(r,'Memory deleted.'); return redirect('dashboard')

def community(r):
    qs=filtered(visible(r.user).filter(privacy='public'),r.GET)
    page=Paginator(qs,9).get_page(r.GET.get('page'))
    return render(r,'atlas/community.html',{'page':page,'categories':MemoryCategory.objects.all(),'params':r.GET})

def thennow(r):
    page=Paginator(visible(r.user).exclude(then_photo=''),6).get_page(r.GET.get('page'))
    return render(r,'atlas/thennow.html',{'page':page})

@login_required
def dashboard(r):
    mine=Memory.objects.filter(owner=r.user).select_related('place','category').prefetch_related('media')
    return render(r,'atlas/dashboard.html',{'mine':mine,'total':mine.count(),'places':mine.values('place').distinct().count(),
        'saved':SavedMemory.objects.filter(user=r.user).select_related('memory__place'),'capsules':r.user.capsules.all(),'locked':r.user.capsules.filter(unlock_date__gt=date.today()).count()})

@login_required
def capsule_new(r):
    f=CapsuleForm(r.POST or None,r.FILES or None)
    if f.is_valid():
        c=f.save(commit=False); c.owner=r.user; c.save(); messages.success(r,'Time capsule sealed.'); return redirect('dashboard')
    return render(r,'atlas/capsule_form.html',{'form':f})

@login_required
def capsule(r,pk):
    c=get_object_or_404(TimeCapsule,pk=pk,owner=r.user)
    return render(r,'atlas/capsule.html',{'c':c,'locked':c.locked})  # contents only rendered when unlocked

@login_required
@require_POST
def save_toggle(r,pk):
    m=get_object_or_404(visible(r.user),pk=pk)
    o,created=SavedMemory.objects.get_or_create(user=r.user,memory=m)
    if not created: o.delete()
    return redirect('detail',pk=pk)

@login_required
@require_POST
def report(r,pk):
    m=get_object_or_404(visible(r.user).filter(privacy='public'),pk=pk)
    reason=r.POST.get('reason','').strip()[:300]
    if not reason: messages.error(r,'Please tell us what is wrong.')
    else:
        Report.objects.get_or_create(memory=m,reporter=r.user,defaults={'reason':reason}); messages.success(r,'Thanks, an admin will review this.')
    return redirect('detail',pk=pk)


# ------------------------------------------------------------ sketchbook theme
SKETCH_DIR=Path(__file__).parent/'static'/'atlas'/'sketchbook'
SKETCH_FILE=SKETCH_DIR/'meng-to-sketchbook.html'
SKETCH_SHA='e0330548b1ac905cf1b81698163ffa29f8a3a8c39b8d39f9b71ba5b9255b6dd1'
BUILTIN=[('marina-bay-sands','Marina Bay Sands','Bayfront',1.2834,103.8607),('gardens-by-the-bay','Gardens by the Bay','Supertree Grove',1.2816,103.8636),
 ('merlion','The Merlion','Merlion Park',1.2868,103.8545),('buddha-tooth','Buddha Tooth Relic Temple','Chinatown',1.2810,103.8445),
 ('joo-chiat','Joo Chiat Shophouses','Katong',1.3140,103.9010),('lau-pa-sat','Lau Pa Sat','Raffles Quay',1.2806,103.8504),
 ('marina-bay-skyline','Marina Bay Skyline','The Bay',1.2860,103.8540),('singapore-river','Singapore River','Boat Quay',1.2867,103.8493),
 ('botanic-gardens','Botanic Gardens','Tanglin',1.3138,103.8159)]

def ensure_builtin():
    for i,(sl,t,pl,la,lo) in enumerate(BUILTIN):
        Plate.objects.get_or_create(slug=sl,defaults=dict(title=t,place_name=pl,latitude=la,longitude=lo,builtin=True,order=i))

def inject(html,ctx):
    """Additive changes only; the source file on disk is never edited. Each anchor must exist."""
    html=html.lstrip("\ufeff").replace("\r\n","\n")
    anchors=[("const DIR='meng-to-sketchbook/';","const DIR="+json.dumps(static('atlas/sketchbook/'))+";"),
      ("PAGES.forEach(p=>p.url=DIR+p.file);","PAGES.forEach(p=>{p.url=DIR+p.file;p.slug=p.file.replace('.png','')});\n(window.__ECHO&&window.__ECHO.plates||[]).forEach(p=>PAGES.push({file:p.slug,title:p.title,place:p.place,url:p.url,slug:p.slug}));")]
    for old,new in anchors:
        if html.count(old)!=1: raise ValueError('Sketchbook source changed: anchor not found: '+old)
        html=html.replace(old,new)
    extra=render_to_string('atlas/sketchbook_inject.html',ctx)
    pre='<script>window.__ECHO='+json.dumps(ctx['echo'])+';</script>'
    html,n=re.subn(r'<script>\s*\n\s*/\* =====',lambda m: pre+m.group(0),html,count=1)
    if n!=1: raise ValueError('Sketchbook source changed: main script not found')
    return html.replace('</body>',extra+'</body>')

def sketchbook(r):
    if not SKETCH_FILE.exists():
        return HttpResponse('<h1>Sketchbook source missing</h1><p>Copy <code>meng-to-sketchbook.html</code> and the plate images into <code>atlas/static/atlas/sketchbook/</code>. See README.</p>',status=503)
    ensure_builtin()
    raw=SKETCH_FILE.read_bytes(); match=hashlib.sha256(raw).hexdigest()==SKETCH_SHA
    custom=Plate.objects.filter(builtin=False,owner=r.user) if r.user.is_authenticated else Plate.objects.none()
    echo={'plates':[{'slug':p.slug,'title':p.title,'place':p.place_name or 'Your page','url':p.image.url} for p in custom if p.image],
          'api':'/api/plates/__/memories/','add':'/memory/new/','addPage':'/plates/new/','authed':r.user.is_authenticated}
    ctx={'echo':echo,'user':r.user}
    resp=HttpResponse(inject(raw.decode('utf-8'),ctx)); resp['X-Source-Verified']='1' if match else '0'
    return resp

def plate_memories(r,slug):
    pl=get_object_or_404(Plate.objects.filter(Q(builtin=True)|Q(owner=r.user if r.user.is_authenticated else None)),slug=slug)
    out=[]
    for m in visible(r.user).filter(plate=pl):
        out.append({'id':m.id,'title':m.title,'story':m.story,'date':m.memory_date.isoformat(),'category':m.category.name,'by':m.owner.username,'mine':m.owner_id==r.user.id,
          'photos':[i.image.url for i in m.media.all()],'audio':m.audio.url if m.audio else '','url':'/memory/%d/'%m.id,'private':m.privacy=='private'})
    return JsonResponse({'plate':{'slug':pl.slug,'title':pl.title},'memories':out})

@login_required
def plate_new(r):
    f=PlateForm(r.POST or None,r.FILES or None)
    if f.is_valid():
        p=f.save(commit=False); p.owner=r.user; p.order=1000
        p.slug=f"u{r.user.id}-{slugify(p.title)[:50] or 'page'}-{Plate.objects.count()+1}"; p.save()
        messages.success(r,'Page added to your sketchbook.'); return redirect('landing')
    return render(r,'atlas/plate_form.html',{'form':f})
