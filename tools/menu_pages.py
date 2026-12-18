"""Render the approved MENU copy; shared by manual builds and hourly offer refreshes."""
from pathlib import Path
import html, json, re, importlib.util, hashlib
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'dist/amigos'
E=lambda x:html.escape(str(x),quote=True)
VERSION='menu-'+hashlib.sha256((SITE/'brief-pages.css').read_bytes()+(SITE/'brief-pages.js').read_bytes()).hexdigest()[:12]
APP_DEPTH_VERSION=hashlib.sha256((SITE/'app-depth.css').read_bytes()).hexdigest()[:12]
EDITORIAL_VERSION='editorial-'+hashlib.sha256((SITE/'editorial.js').read_bytes()).hexdigest()[:12]
MENU_PHOTOS=json.loads((ROOT/'sources/menu-photos.json').read_text())
ARROW='<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20C8 18 13 11 20 4M9 4C13 5 17 4 20 4C19 8 20 12 19 15"/></svg>'
GREECE = 'wyjazdy/rodos/'
MENU = [
 ('Obozy dla dzieci i młodzieży', [
  ('Wszystkie obozy dla dzieci i młodzieży', 'wyjazdy/obozy-dla-dzieci/'),
  ('Jastarnia', 'wyjazdy/jastarnia/'), ('Łazy', 'wyjazdy/lazy/'),
  ('Dąbki', 'wyjazdy/dabki/'), ('Grecja', GREECE), ('Kalendarz 2027', '#kalendarz'),
 ]),
 ('Wyjazdy dla dorosłych i rodzin', [
  ('Wszystkie wyjazdy', 'wyjazdy/'), ('Festiwal LONGWAVE', 'wyjazdy/festiwal-longwave/'),
  ('Grecja', GREECE), ('Rejsy w Chorwacji', 'wyjazdy/rejsy-chorwacja/'),
 ]),
 ('Dla grup i organizatorów', [
  ('Oferta dla grup', 'eventy/dla-firm/'), ('Zielone szkoły', 'eventy/zielone-szkoly/'),
 ]),
 ('Noclegi Jastarnia', [
  ('Zarezerwuj', 'noclegi/rezerwuj/'),
  ('Poznaj noclegi', 'noclegi/'),
 ]),
 ('O LONGWAVE', [
  ('Nasza historia', 'o-longwave/'), ('Kadra i bezpieczeństwo', 'o-longwave/bezpieczenstwo/'),
  ('Opinie o LONGWAVE', 'o-longwave/opinie/'), ('LONGWAVE Community', 'o-longwave/club/'),
  ('Program liderski', 'o-longwave/program-liderski/'), ('FAQ – najczęściej zadawane pytania', 'faq/'),
 ]),
 ('Blog', 'blog/'),
 ('Sklep', [('Merch', 'https://sklep.longwaveboards.com/'), ('Deski LONGWAVE', 'sklep-i-boards/boards/')]),
 ('Kontakt', 'kontakt/'),
]

FEATURE_ICONS = {
 'bulb': 'M9 17c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9ZM9 20h6m-5 2h4M12 17v-6l-2-2m2 2 2-2',
 'schedule': 'M10 20H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h13a2 2 0 0 1 2 2v3M7 2v4m9-4v4M3 9h12m2 2a5.5 5.5 0 1 0 0 11 5.5 5.5 0 0 0 0-11Zm0 3v3l2 1',
 'house': 'M3 11l9-8 9 8v10H3Zm6 10v-8h6v8',
 'pin': 'M19 9c0 5-7 12-7 12S5 14 5 9a7 7 0 1 1 14 0ZM12 7a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z',
 'surf': 'M3 17c3 0 4-2 7-2s4 2 7 2 4-2 5-2M3 21c3 0 4-2 7-2s4 2 7 2 4-2 5-2M5 13c4-5 8-8 15-9-1 5-4 8-7 10',
 'school': 'm2 8 10-5 10 5-10 5ZM6 10v6c4 3 8 3 12 0v-6m4-2v8',
 'pools': 'M8 16V5a2 2 0 0 1 4 0m3 11V5a2 2 0 0 1 4 0M8 8h7m-7 4h7M2 19c2 2 4 2 6 0 2 2 4 2 6 0 2 2 4 2 8 0',
 'slide': 'M3 4h5c1 9 4 13 13 13v4C10 21 5 15 3 4Zm0 0v17m5-7v7',
 'star': 'm12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1Z',
 'badge': 'M4 5h16v13H4ZM8 9h8m-8 4h4m2 5 3 4 2-4',
 'water': 'M2 9c3-4 6 4 10 0s7 4 10 0M2 15c3-4 6 4 10 0s7 4 10 0M2 21c3-4 6 4 10 0s7 4 10 0',
 'sail': 'M12 2v15H3Zm3 3 6 12h-6M2 19h20l-3 3H5Z',
 'chat': 'M3 4h18v13H9l-5 4v-4H3Zm4 5h10M7 12h7',
 'people': 'M9 10a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM3 21v-3a6 6 0 0 1 12 0v3m2-17a3 3 0 0 1 0 6m2 4a5 5 0 0 1 3 5v2',
 'progress': 'M3 20h18M5 16l5-5 4 3 6-9m-6 0h6v6',
 'whistle': 'M3 9h10l4-3h4v5l-4 1a7 7 0 1 1-14-3Zm5 4h1',
 'sun': 'M16 12a4 4 0 1 0-8 0 4 4 0 1 0 8 0ZM12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M20 4l-2 2M6 18l-2 2',
 'leaf': 'M5 19C0 10 8 4 21 3c0 12-5 18-14 16m-4 3L16 9',
 'music': 'M9 18V5l12-3v13M9 18a3 2 0 1 1-6 0 3 2 0 0 1 6 0Zm12-3a3 2 0 1 1-6 0 3 2 0 0 1 6 0Z',
 'moon': 'M21 15A9 9 0 0 1 9 3a9 9 0 1 0 12 12Z',
 'anchor': 'M12 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6Zm0 0v13m-4-9h8M3 15v4l3-2m15-2v4l-3-2M3 17c4 6 14 6 18 0',
 'calendar': 'M3 5h18v16H3Zm0 5h18M8 3v4m8-4v4m-9 7h3m4 0h3m-10 4h3',
 'catamaran': 'M12 2v12H4Zm2 5 5 7h-5M2 17h8l-1 4H4Zm12 0h8l-2 4h-5Zm-4 1h4',
 'island': 'M3 20h18M4 17c4-2 6-5 10-5s5 3 6 5M13 12l1-6m0 0c-2-2-4-2-6 0m6 0c0-3 3-4 5-3m-5 3c3-1 5 0 6 2',
 'checklist': 'M5 4h14v17H5Zm3 5 1 1 2-2m3 1h2m-8 6 1 1 2-2m3 1h2',
 'compass': 'M12 2a10 10 0 1 0 0 20 10 10 0 1 0 0-20Zm4 6-2 6-6 2 2-6Z',
 'book': 'M12 6C9 3 5 3 2 4v15c3-1 7-1 10 2 3-3 7-3 10-2V4c-3-1-7-1-10 2Zm0 0v15',
 'heart': 'M12 21 4 13C-2 7 6 1 12 7c6-6 14 0 8 6Z',
 'chair': 'M6 12V6h12v6M4 18v3m16-3v3M4 18h16v-6h-3v3H7v-3H4Z',
 'camera': 'M3 7h5l2-3h4l2 3h5v13H3Zm9 3a3 3 0 1 0 0 6 3 3 0 0 0 0-6Z',
 'flash': 'm13 2-8 12h6l-1 8 9-12h-6Z',
 'equals': 'M5 9h14M5 15h14',
 'link': 'm10 13 4-4m-7 2-3 3a4 4 0 0 0 6 6l3-3m-2-10 3-3a4 4 0 0 1 6 6l-3 3',
 'first-aid': 'M3 7h18v14H3Zm5 0V3h8v4M12 10v8m-4-4h8',
 'briefcase': 'M3 7h18v14H3Zm5 0V3h8v4M3 12h18m-11 0v3h4v-3',
 'shield': 'm12 2 8 3v6c0 5-4 9-8 11-4-2-8-6-8-11V5Zm-4 9 3 3 5-6',
 'care': 'M3 15h4l3 3h4l6-5c2-1 3 1 2 2l-7 6H8l-5-3Zm9-2-4-4c-2-3 2-5 4-2 2-3 6-1 4 2Z',
 'route': 'M5 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4Zm14 14a2 2 0 1 0 0 4 2 2 0 0 0 0-4ZM7 5h9a4 4 0 0 1 0 8H8a3 3 0 0 0 0 6h9',
}

def feature_cards(features, route):
 keys = [feature['icon'] for feature in features]
 if len(keys) != len(set(keys)):
  raise ValueError(f'Duplicate feature icons on {route}')
 cards = ''.join(
  f'<article><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{FEATURE_ICONS[feature["icon"]]}"/></svg>'
  f'<h2>{E(feature["title"])}</h2><p>{E(feature["text"])}</p></article>'
  for feature in features
 )
 return '<section class="wrap brief-features" aria-label="Co nas wyróżnia">'+cards+'</section>'

def prefix(route):return '../'*len(route.split('/')) if route else ''
def href(route,target):return target if target.startswith(('https:','mailto:','tel:')) else prefix(route)+target

def menu_photo_attrs(kind,key,label=None):
 if kind=='links' and key in COVERS:
  return f' data-menu-photo="{E(COVERS[key]["src"])}" data-menu-position="{cover_position(key)}"'
 photo=MENU_PHOTOS.get('linkLabels',{}).get(label) or MENU_PHOTOS[kind][key]
 return f' data-menu-photo="{E(photo["file"])}" data-menu-position="{E(photo["position"])}"'
def nav(route):
 def link(label,target,top=False):
  css=' class="menu-direct-link"' if top else ''
  return f'<a{css} href="{E(href(route,target))}"{menu_photo_attrs("links",target,label)}>{E(label)}</a>'
 items=[]
 for label,target in MENU:
  if isinstance(target,str):
   items.append(link(label,target,top=True))
  else:
   links=''.join(link(name,url) for name,url in target)
   items.append(f'<details><summary{menu_photo_attrs("groups",label)}>{E(label)}</summary><div class="dropdown">{links}</div></details>')
 return '<nav aria-label="Menu główne">'+''.join(items)+'</nav>'

def patch_menu(text,route):return re.sub(r'<nav aria-label="Menu główne">.*?</nav>',lambda _:nav(route),text,flags=re.S)
LIB=json.loads((ROOT/'sources/photo-library.json').read_text())
LIB.update({
 'lazy-nie-zapomnij.webp':{'src':'lazy-nie-zapomnij.webp','width':1348,'height':1820,'alt':'Uczestnik LONGWAVE CAMP z piłką i walizką przed wyjazdem'},
 'team.webp':{'src':'team.webp','width':1000,'height':750,'alt':'Ekipa LONGWAVE przy bazie sportów wodnych'},
 'together.webp':{'src':'together.webp','width':1000,'height':750,'alt':'Wspólne chwile społeczności LONGWAVE'},
 'world-boards.webp':{'src':'world-boards.webp','width':1000,'height':750,'alt':'Jazda na desce LONGWAVE przy nadmorskiej promenadzie'}
})
for key in ('dabki','rodos','eventy'):
 LIB['hero-'+key]={'src':f'places/hero-{key}-desktop.webp','mobile':f'places/hero-{key}-mobile.webp','width':1920,'height':1200,'alt':{'dabki':'Windsurfing w bazie WIND4YOU nad jeziorem Bukowo','rodos':'Windsurfing na Prasonisi, Rodos','eventy':'Wspólne chwile podczas festiwalu LONGWAVE'}[key]}
# Reuse the opening frame, including on pages rebuilt from the live offer feed.
PAGES=json.loads((ROOT/'sources/menu-pages.json').read_text())['pages']
COVERS={p['route']+'/':LIB[p['hero']] for p in PAGES
        if p['route'] in ('wyjazdy/lazy','wyjazdy/jastarnia','wyjazdy/dabki','wyjazdy/rodos','wyjazdy/rodos-dla-kazdego')}
OFFER_PAGES=json.loads((ROOT/'sources/home-offer-pages.json').read_text())

def cover_position(target):
 return {'wyjazdy/rodos/':'50% 85%', 'wyjazdy/rodos-dla-kazdego/':'50% 85%',
         'wyjazdy/dabki/':'50% 72%'}.get(target,'50% 50%')

def destination_covers(text,route):
 from urllib.parse import urljoin, urlsplit, parse_qs
 base=prefix(route)+'../assets/'
 def card(match):
  block=match[0]
  if '<img ' not in block:return block
  link=re.search(r'\bhref="([^"]+)"',block)
  if not link:return block
  url=urlsplit(html.unescape(link[1]))
  if url.hostname=='app.longwaveboards.com':
   target=OFFER_PAGES.get(parse_qs(url.query).get('offer',[''])[0])
  elif not url.netloc and not url.scheme and url.path:
   target=urljoin('/'+route+'/',url.path).lstrip('/')
  else:return block
  photo=COVERS.get(target)
  if not photo:return block
  def replace_image(m):
   tag=re.sub(r' (?:src|srcset|sizes|height|width)="[^"]*"','',m[0])
   tag=re.sub(r' style="object-position:[^"]*"','',tag)
   return (f'<img src="{base+photo["src"]}" width="{photo["width"]}" height="{photo["height"]}"'
           f' srcset="{base+photo["mobile"]} 780w, {base+photo["src"]} {photo["width"]}w"'
           f' sizes="(max-width:700px) 100vw, 40vw" style="object-position:{cover_position(target)}"'+tag[4:])
  return re.sub(r'<img\b[^>]*>',replace_image,block,count=1)
 # On the trip overview the button sits below the photo inside the article.
 if route=='wyjazdy':
  text=re.sub(r'<article\b[^>]*>.*?</article>',card,text,flags=re.S)
 return re.sub(r'<a\b[^>]*>.*?</a>',card,text,flags=re.S)

def image(route,key,hero=False):
 data=LIB.get(key,{'src':key,'width':1440,'height':960,'alt':''})
 url=prefix(route)+'../assets/'
 attrs=f' width="{data["width"]}" height="{data["height"]}" alt="{E(data["alt"])}" decoding="async" '+('fetchpriority="high"' if hero else 'loading="lazy"')
 srcset=f' srcset="{url+data["small"]} {data["smallWidth"]}w, {url+data["src"]} {data["width"]}w" sizes="(max-width:700px) 100vw, 60vw"' if data.get('small') and not hero else ''
 tag=f'<img src="{url+data["src"]}"{srcset}{attrs}>'
 if hero and data.get('mobile'):tag=f'<picture><source media="(max-width:700px)" srcset="{url+data["mobile"]}">{tag}</picture>'
 return tag

LAZY_ACTIVITY_ICONS = {
 'warsztatów na deskach LONGWAVE': 'M3 16q2 3 6 3h22q4 0 6-3M5 11h30M12 7l4 4-4 4m12-8 4 4-4 4M14 25a3 3 0 1 1-6 0 3 3 0 1 1 6 0m18 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0M11 19v3m18-3v3',
 'skimboardu': 'M6 22Q14 6 34 6 29 22 6 22ZM7 22 30 9M3 28q4-4 8 0t8 0 8 0 9 0M7 34q4-3 8 0t8 0 8 0',
 'trickboardu': 'M4 19 34 9q4-1 2 4L6 23q-4 1-2-4ZM27 25a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM22 25a2 2 0 1 1-4 0 2 2 0 1 1 4 0M7 33h26',
 'slackline’u': 'M3 23v12m34-12v12M3 27q17 7 34 0M21 7a3 3 0 1 1-6 0 3 3 0 1 1 6 0M6 9l6 6 7-2 7 2 7-5M19 13l1 9-5 8M20 22l7-1 4 5',
 'zajęć z pierwszej pomocy': 'M6 11h28q2 0 2 3v17q0 2-2 2H6q-2 0-2-2V14q0-3 2-3ZM14 11V7q0-2 2-2h8q2 0 2 2v4M17 16h6v4h4v5h-4v4h-6v-4h-4v-5h4Z',
 'kreatywnych warsztatów DIY': 'M14 25 30 5q3-3 5 0t-1 5L19 28M14 25q-6-2-7 5l-3 4q13 3 15-6ZM22 15l5 4M9 5v10M4 10h10m16 14v10m-5-5h10',
 'porannego rozruchu i jogi': 'M24 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M5 25l6-3 4-7h10l4 7 6 3M15 20v6l14 5q5 3-2 4H12q-7-1-2-4l15-5v-6M6 16l-2-2m30 2 2-2',
 'wieczorów filmowych pod chmurką i nie tylko': 'M4 16h32v17H4ZM4 16 3 10l31-6 1 6ZM10 15l4-7m6 5 4-7m6 5 3-6M16 20l9 5-9 5Z',
 'mnóstwa wspólnych aktywności i niespodzianek': 'M6 18v16h28V18M3 12h34v6H3ZM17 12h6v22h-6ZM20 12C3 13 9-4 20 12ZM20 12C37 13 31-4 20 12Z',
 'baseny z podgrzewaną wodą': 'M9 26V9a4 4 0 0 1 8 0M23 26V9a4 4 0 0 1 8 0M9 14h14M9 20h14M3 27q4-4 8 0t8 0 8 0 10 0M3 34q4-4 8 0t8 0 8 0 10 0',
 'aquapark': 'M4 8h10c9 0 6 16 17 16h5v5h-6C15 29 17 13 13 13H4ZM6 13v15m8-15v15M6 18h8m-8 5h8M3 34q4-3 8 0t8 0 8 0 10 0M29 9l-3 5m9 1-5 3',
 'animacje': 'M5 35 12 14l14 14ZM10 21l9 9M8 27l5 5M19 14Q27 8 22 4M26 20q10-4 9 3M29 4v8m-4-4h8M8 6l3 2m20 23 3 3M26 15l1-1',
 'minigolf': 'M12 30V4l18 6-18 6M8 29q-9 4 4 6 10 0 7-5M25 25a4 4 0 1 1 8 0 4 4 0 1 1-8 0ZM23 34h13',
 'tenis stołowy': 'M6 9C16-3 34 9 27 21l-1 3 9 8-4 4-8-9-4 1C8 32-2 19 6 9ZM9 26l16-16M29 6a4 4 0 1 1 8 0 4 4 0 1 1-8 0Z',
 'gokarty': 'M13 29a5 5 0 1 1-10 0 5 5 0 1 1 10 0Zm24 0a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM13 30h14M5 23v-5h9l5 6h6l-4-9m-3 2 7-4M7 18V8h4l3 10M26 21l8 1M9 29H7m26 0h-2',
}

JASTARNIA_ACTIVITY_ICONS = {
 'Windsurfing': 'M4 29q4 4 15 3l15-3M16 31 22 4Q31 13 32 25L17 23M21 10l-12 15 7-2M20 14l9 4M4 36q4-2 8 0t8 0 8 0 8 0',
 'Kitesurfing': 'M4 17Q5 3 19 4t17 13Q21 6 4 17ZM4 17l15 11 17-11M15 29l8-3M19 28l-1 4M4 34q4-3 8 0t8 0 8 0 8 0M11 12l2-7m14 7-2-7',
 'SUP i MEGA SUP': 'M15 3C8 3 7 19 9 33Q15 37 21 33C23 19 22 3 15 3ZM10 12h10M10 28h10M13 20h4M27 5l7 1M30.5 6 28 24l-3 4-1 7 7 1 1-7-2-5',
 'Skimboard': LAZY_ACTIVITY_ICONS['skimboardu'],
 'Kąpiele w morzu': 'M3 27q4-4 8 0t8 0 8 0 10 0M3 34q4-4 8 0t8 0 8 0 10 0M4 24l13-8-7-5 4-5 10 8q2 2 0 5l-4 6M36 17a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 'Gry zespołowe': 'M36 20a16 16 0 1 1-32 0 16 16 0 1 1 32 0ZM20 12l8 6-3 9H15l-3-9ZM20 12V6m8 12 7-2M25 27l4 6M15 27l-4 6m1-15-7-2M13 6l7 1 7-1M5 22l1-6 4-8M35 22l-1-6-4-8',
 'Joga i poranny rozruch': LAZY_ACTIVITY_ICONS['porannego rozruchu i jogi'],
 'Trickboard i warsztaty LONGWAVE BOARDS': LAZY_ACTIVITY_ICONS['trickboardu'],
 'Warsztaty DIY i pierwszej pomocy': 'M5 16h26q3 0 3 3v15H3V19q0-3 2-3ZM12 16v-5h10v5M16 20h4v3h3v4h-3v3h-4v-3h-3v-4h3ZM24 16 32 4q2-2 4 0t0 4l-7 8M29 9l4 3',
 'Gry i aktywności integracyjne': 'M24 9a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM12 20q0-5 8-5t8 5M11 24a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM2 35q0-5 6-5t7 5M37 24a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM25 35q0-5 7-5t6 5M5 15l5-6m20 0 5 6M17 31h6',
 'Ogniska i wieczory filmowe': 'M6 29l28 7M34 29 6 36M20 26C9 26 6 17 13 10q0 5 3 5Q15 8 21 3q0 5 5 9l2-4c7 11 1 18-8 18ZM20 26q-7-2 0-10 7 8 0 10Z',
}

RODOS_ACTIVITY_ICONS = {
 'Windsurfing': JASTARNIA_ACTIVITY_ICONS['Windsurfing'],
 'Wing foil': 'M3 16Q12 1 24 4q10 2 13 14L21 10ZM21 10l-6 10m5-15 1 5M6 22q3 3 10 2l16-3M19 24v8m-6 0h13M3 36q4-3 8 0t8 0 8 0 9 0',
 'Treningi z polskimi instruktorami': 'M8 5h28v21H22M14 15a5 5 0 1 1-10 0 5 5 0 0 1 10 0ZM3 35v-8q0-5 6-5h7l5-5 3 3-7 8h-3v7M8 30v5M23 18l7-7M26 26v6m-4 3 4-3 4 3',
 'Doskonalenie techniki i nowych manewrów': 'M5 22a15 15 0 0 1 30-2m-5-4 5 5 3-6M13 18a8 8 0 0 1 14 2M4 27q6 4 15 1l14-4M3 34q4-3 8 0t8 0 8 0 10 0',
 'Wspólna zajawka i wymiana doświadczeń': JASTARNIA_ACTIVITY_ICONS['Gry i aktywności integracyjne'],
 'Joga i stretching': LAZY_ACTIVITY_ICONS['porannego rozruchu i jogi'],
 'Chill nad basenem': LAZY_ACTIVITY_ICONS['baseny z podgrzewaną wodą'],
 'Warsztaty DIY i kreatywne': LAZY_ACTIVITY_ICONS['kreatywnych warsztatów DIY'],
 'Wyprawa na SECRET SPOT, jeśli pozwolą warunki': 'M13 12 4 9v23l10 4 12-4 10 4V13l-6-2M14 24v12m12-12v8M30 12c0 6-9 14-9 14s-9-8-9-14a9 9 0 0 1 18 0ZM24 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
 'Wspólne kolacje w greckich tawernach': 'M29 20a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM13 7q7-4 14 0M13 33q7 4 14 0M3 5v9a3 3 0 0 0 6 0V5M6 5v30M36 35V5q-5 5-5 16h5',
 'Grillowanie': 'M5 16h30a15 14 0 0 1-30 0ZM8 21h24M15 29l-4 7m14-7 4 7M12 34h16M12 12c4-5-5-5 0-9m8 9c4-5-5-5 0-9m8 9c4-5-5-5 0-9',
 'Wieczory filmowe': LAZY_ACTIVITY_ICONS['wieczorów filmowych pod chmurką i nie tylko'],
 'Integracje i rozmowy do późna': 'M6 5h17q3 0 3 3v11q0 3-3 3H13l-7 6v-6q-3 0-3-3V8q0-3 3-3ZM26 14h8q3 0 3 3v11q0 3-3 3v5l-7-5H17q-3 0-3-3v-6M9 12h11M9 16h6',
 'Czas na odkrywanie lokalnego klimatu': 'M5 23h30M11 23a9 9 0 0 1 18 0M20 5v4M7 10l3 3m23-3-3 3M3 17l3 1m31-1-3 1M3 29q4-3 8 0t8 0 8 0 10 0M7 35q4-3 8 0t8 0 9 0',
}

# Shared outline icons for activity lists, including sailing sections without an id.
ACTIVITY_RULES = [
 ('aktywności dla dzieci|zadania zespołowe', 'M9 35V22L3 15m6 7 8-7m-4-6a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM24 35V25l-7-10m7 10 10-7m-7-4a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM9 26l7 9m8-6 6 6'),
 ('odkrywanie lokalnych plaż', 'M4 23A16 16 0 0 1 35 15ZM20 19l4 15M10 35h24M16 5l1 3M13 21q-1-8 4-13 8 3 10 9'),
 ('warsztaty o przyrodzie', 'M4 20Q16 3 30 18l7-6v16l-7-6Q16 37 4 20ZM12 18v1m8-6q-6 7 0 14M3 34q4-3 8 0t8 0 8 0 8 0'),
 ('windsurf', JASTARNIA_ACTIVITY_ICONS['Windsurfing']),
 ('wing foil', RODOS_ACTIVITY_ICONS['Wing foil']),
 ('sup', JASTARNIA_ACTIVITY_ICONS['SUP i MEGA SUP']),
 ('skimboard', JASTARNIA_ACTIVITY_ICONS['Skimboard']),
 ('trickboard', LAZY_ACTIVITY_ICONS['trickboardu']),
 ('kąpiele|czas na wspólne pływanie', JASTARNIA_ACTIVITY_ICONS['Kąpiele w morzu']),
 ('joga', RODOS_ACTIVITY_ICONS['Joga i stretching']),
 ('relaks nad basenem', RODOS_ACTIVITY_ICONS['Chill nad basenem']),
 ('treningi|spotkania i ciekawe|codzienne zajęcia językowe', RODOS_ACTIVITY_ICONS['Treningi z polskimi instruktorami']),
 ('nauka nowych manewrów', RODOS_ACTIVITY_ICONS['Doskonalenie techniki i nowych manewrów']),
 ('gry terenowe|wyprawa na secret|zwiedzanie i poznawanie|czas na relaks', RODOS_ACTIVITY_ICONS['Wyprawa na SECRET SPOT, jeśli pozwolą warunki']),
 ('gry i aktywności sportowe|gry i turnieje|turnieje sportowe', JASTARNIA_ACTIVITY_ICONS['Gry zespołowe']),
 ('zajęcia z pierwszej pomocy|warsztaty pierwszej pomocy', LAZY_ACTIVITY_ICONS['zajęć z pierwszej pomocy']),
 ('warsztaty diy|warsztaty kreatywne', RODOS_ACTIVITY_ICONS['Warsztaty DIY i kreatywne']),
 ('ogniska', JASTARNIA_ACTIVITY_ICONS['Ogniska i wieczory filmowe']),
 ('filmy|wieczory filmowe', RODOS_ACTIVITY_ICONS['Wieczory filmowe']),
 ('integracje|wspólne rozmowy|wspólne wieczory', RODOS_ACTIVITY_ICONS['Integracje i rozmowy do późna']),
 ('wspólne kolacje', RODOS_ACTIVITY_ICONS['Wspólne kolacje w greckich tawernach']),
 ('grillowanie', RODOS_ACTIVITY_ICONS['Grillowanie']),
 ('zachody|zajęcia na świeżym', RODOS_ACTIVITY_ICONS['Czas na odkrywanie lokalnego klimatu']),
 ('park linowy', LAZY_ACTIVITY_ICONS['slackline’u']),
 ('longwave secret', LAZY_ACTIVITY_ICONS['mnóstwa wspólnych aktywności i niespodzianek']),
 ('żeglowanie', 'M20 3v23H5ZM24 9l11 17H24ZM3 29h34l-5 6H8Z'),
 ('spacery po portach|odkrywanie portów', 'M24 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM20 12v24M12 17h16M4 23q2 11 16 13 14-2 16-13M4 30v-7l6 3m20 0 6-3v7'),
 ('snorkeling', 'M5 14h22q3 0 3 4v6q0 5-6 5h-3l-5-5-5 5H8q-5 0-5-5v-6q0-4 2-4ZM8 19h6m5 0h6M36 4v23q0 9-9 9h-8v-4M33 5h5'),
 ('odkrywanie chorwackich|czas na plażowanie', 'M3 32q17-9 34 0M3 36h34M18 28q6-10 2-18M20 10Q8 4 4 16q8-5 16-6Q7 11 11 23q5-9 9-13Q27 0 36 11q-9-3-16-1 13 0 11 12Z'),
 ('odpoczynek', 'M4 10l14 20h17M9 33l20-15H10M27 21l5 13M34 9a5 5 0 1 1-10 0 5 5 0 1 1 10 0Z'),
 ('zwiedzanie klimatycznych|spacery po portowych', 'M3 35h34M5 35V17l9-8 9 8v18M23 23l6-6 6 6v12M11 35V25h6v10M12 18h4M28 27h2'),
 ('chorwacka kuchnia|warsztaty kulinarne|odkrywanie lokalnych smaków', 'M10 27V18a7 7 0 1 1 4-13q6-6 12 0a7 7 0 1 1 4 13v15H10ZM10 27h20M16 21v-6m8 6v-6'),
 ('wycieczki rowerowe', 'M16 26a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm22 0a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM9 26l7-12h11l-7 12H9m11 0-6-16m-4 0h8M31 26 25 7h6'),
 ('trekking|spacer szlakami', 'M2 32 16 7l14 25ZM11 16l5 3 4-4M24 21l5-8 9 19h-8M30 6h4'),
 ('kajaki', 'M3 30Q15 9 37 10 25 31 3 30ZM14 21l9-5 3 4-9 5ZM8 7l24 26M4 3l6 2 2 6-6-2ZM28 29l6 2 2 6-6-2Z'),
 ('jazda na bananie', 'M3 18q3-5 7 0h19l7-8q3 18-21 18Q3 28 3 18ZM12 18v-5h4v5m5 0v-5h4v5M3 34q4-3 8 0t8 0 8 0 8 0'),
 ('koncert|nauka piosenek', 'M14 30V9l20-5v22M14 15l20-5M14 30a5 4 0 1 1-10 0 5 4 0 1 1 10 0Zm20-4a5 4 0 1 1-10 0 5 4 0 1 1 10 0Z'),
 ('degustacja win', 'M12 4h16l2 10a10 10 0 1 1-20 0ZM10 14h20M20 24v12m-7 0h14'),
 ('holi', 'M4 36l7-21 14 14ZM9 23l8 9M18 14q0-8 6-10m1 18 11-2M23 16l6-6M9 6v3m24 19v4M31 4h4'),
 ('poznawanie zasad', 'M36 20a16 16 0 1 1-32 0 16 16 0 1 1 32 0Zm-9 0a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM9 9l6 6m10 10 6 6M9 31l6-6m10-10 6-6'),
 ('wycieczka do helu', 'M11 35l4-20h10l4 20ZM12 14h16L20 6ZM17 14v-5m6 5v-5M14 21h12m-13 7h14M3 9l6 2m22 0 6-2'),
 ('możliwość wizyty w fokarium', 'M7 17Q5 4 15 9q5-3 10 0 10-5 8 8c0 22-26 22-26 0ZM14 16h1m10 0h1m-9 5h6l-3 3ZM13 23 3 21m10 5L3 28m24-5 10-2m-10 5 10 2'),
 ('zajęcia o ekologii', 'M10 31C-1 12 25 10 34 4c0 19-4 35-24 27ZM5 36l21-21M15 26V16m3 7h10'),
 ('wycieczki edukacyjne|hiszpański', 'M20 11Q12 5 3 8v23q9-3 17 3 8-6 17-3V8q-9-3-17 3v23M8 15l7 2m-7 5 7 2m10-7 7-2m-7 9 7-2'),
]

def activity_icon(label):
 for pattern,path in ACTIVITY_RULES:
  if re.match(pattern,label,re.I):return path
 return JASTARNIA_ACTIVITY_ICONS['Gry i aktywności integracyjne']

def copy(blocks, activity_icons=None, route=None):
 out='';inlist=False
 for b in blocks:
  if b['type']=='li' and not inlist:out+='<ul class="packing-list" role="list">' if b.get('packingIcon') else '<ul class="activity-grid" role="list">' if activity_icons else '<ul>';inlist=True
  if b['type']!='li' and inlist:out+='</ul>';inlist=False
  if b['type']=='skills':
   out+='<ul class="leader-skills" role="list">'+''.join(
    f'<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{FEATURE_ICONS[item["icon"]]}"/></svg>{E(item["label"])}</li>'
    for item in b['items'])+'</ul>'
   continue
  tag=b['type'];text=re.sub(r'(?<!\w)([aiouwzAIOUWZ]) +', r'\1&nbsp;', E(b['text'])).replace('\n','<br>')
  if b.get('safetyLink') and route:
   label='Kadra i&nbsp;bezpieczeństwo'
   text=text.replace(label, f'<a href="{href(route,"o-longwave/bezpieczenstwo/")}"><u>{label}</u></a>')
  if b.get('linkHomeSpot') and route:
   target=href(route,'noclegi/home-spot-jastarnia/')
   text=text.replace('LONGWAVE HOME SPOT',f'<a href="{E(target)}"><strong><u>LONGWAVE HOME SPOT</u></strong></a>',1)
  if b.get('linkOffers'):
   text+=' <a href="https://app.longwaveboards.com/#oferty"><strong><u>Sprawdź w aplikacji</u></strong></a>'
  if b.get('linkAcademy'):
   academy='Akademia Windsurfingu Pana Nikodema'
   text=text.replace(academy, f'<a href="https://awpn.pl/"><strong><u>{academy}</u></strong></a>')
  if tag=='li' and activity_icons and b['text'].partition(' – ')[0] in activity_icons:
   label, separator, detail = b['text'].partition(' – ')
   path=activity_icons[label]
   if separator:
    text=f'<strong>{E(label)}</strong><span class="activity-detail"> – {E(detail)}</span>'
   text=f'<svg aria-hidden="true" viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg><span>{text}</span>'
  if tag=='li' and b.get('packingIcon'):
   text=f'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{E(b["packingIcon"])}"/></svg><span>{text}</span>'
  if tag=='strong':out+=f'<p><strong>{text}</strong></p>'
  else:out+=f'<{tag}>{text}</{tag}>'
 return out+('</ul>' if inlist else '')
def button(route,label,target,extra=''):return f'<a class="pill" href="{E(href(route,target))}" {extra}>{E(label)}{ARROW}</a>'
def gallery(route,keys,label='#longwavefamilyvibes',ident='galeria'):
 return f'<section class="brief-gallery" id="{ident}"><div class="wrap brief-gallery-head"><div><h2>{E(label)}</h2></div><div class="brief-gallery-controls" hidden><button type="button" data-gallery-prev aria-label="Poprzednie zdjęcia" aria-controls="{ident}-track">{ARROW}</button><button type="button" data-gallery-next aria-label="Następne zdjęcia" aria-controls="{ident}-track">{ARROW}</button></div></div><div class="brief-photo-track" id="{ident}-track" tabindex="0" role="region" aria-label="{E(label)}">'+''.join('<figure>'+image(route,k)+'</figure>' for k in keys)+'</div></section>'
def section(route,s,i):
 ident=s.get('id','sekcja-'+str(i));kind=s['kind']
 icons=None
 if ident=='atrakcje' or s['title'].upper().startswith('ATRAKCJE'):
  icons={**LAZY_ACTIVITY_ICONS,**JASTARNIA_ACTIVITY_ICONS,**RODOS_ACTIVITY_ICONS}
  for b in s['blocks']:
   if b['type']=='li':
    label=b['text'].partition(' – ')[0]
    if label not in icons:icons[label]=activity_icon(label)
 if s.get('collapsibleOptions'):
  blocks=s['blocks']
  starts=[j for j,b in enumerate(blocks) if b['type']=='h3']
  content=copy(blocks[:starts[0]])
  for start,end in zip(starts,starts[1:]+[len(blocks)]):
   content+=(f'<details><summary><span>{E(blocks[start]["text"])}</span></summary>'
             f'<div class="brief-details-body">{copy(blocks[start+1:end])}</div></details>')
 else:
  content=copy(s['blocks'],icons,route)
 heading=f'<h2>{E(s["title"])}</h2>'
 if s.get('headingAction'):
  action=s['headingAction']
  heading+='<div class="brief-heading-action">'+button(route,action['label'],action['target'])+'</div>'
 if not s["blocks"] and not s.get("image"):return f'<section class="brief-statement wrap" id="{ident}">{heading}</section>'
 if kind=='accordion':return f'<section class="wrap brief-accordion" id="{ident}"><details><summary>{E(s["title"])}</summary><div class="brief-details-body">{content}</div></details></section>'
 if kind=='steps':
  steps=[];current=None
  for b in s['blocks']:
   if b['type']=='h3':
    current={'title':b['text'],'blocks':[]};steps.append(current)
   elif current:current['blocks'].append(b)
  if s.get('collapsibleSteps'):
   content='<div class="brief-program-steps">'+''.join('<details><summary>'+E(step['title'])+'</summary>'+copy(step['blocks'])+'</details>' for step in steps)+'</div>'
  else:
   content='<ol class="brief-steps">'+''.join('<li><h3>'+E(x['title'])+'</h3>'+copy(x['blocks'])+'</li>' for x in steps)+'</ol>'
 if kind=='prices' and s.get('priceOptions'):
  content='<div class="brief-price-options">'+''.join('<article><p class="kicker">'+E(x['date'])+'</p><h3>'+E(x['label'])+'</h3><p>Cena regularna: '+E(x['regular'])+' zł / osoba</p><strong>'+E(x['promo'])+' zł</strong><p>Cena promocyjna za osobę</p></article>' for x in s['priceOptions'])+'</div>'
 if kind=='day':
  attrs=' tabindex="0" role="region" aria-label="'+E(s['title'])+'"' if s.get('scrollable') else ''
  content=f'<div class="brief-day"{attrs}>'+content+'</div>'
 if ident=='nie-zapomnij' and route=='wyjazdy/dabki':
  content+=button(route,'Zobacz pełną listę rzeczy do zabrania na obóz.','blog/oboz-sportowy-co-zabrac-nad-morze-lista-rzeczy/')
 for link in s.get('endLinks', []):
  content+=f'<p><a href="{E(href(route,link["target"]))}"><strong><u>{E(link["label"])}</u></strong></a></p>'
 if s.get('endAction'):
  action=s['endAction']
  content+=button(route,action['label'],action['target'],'style="max-width:100%;white-space:normal;height:auto;text-align:center;padding-block:14px"')
 photo_class=" brief-section-photo--portrait" if s.get("portraitPhoto") else ""
 pic=f'<figure class="brief-section-photo{photo_class}">{image(route,s["image"])}</figure>' if s.get('image') else ''
 if kind=='note':heading='<span class="brief-tape">OFFLINE IS THE NEW LUXURY</span>'+heading
 return f'<section class="brief-section brief-section--{kind}'+(' brief-reverse' if s.get('photoSide')=='left' or (i%2 and not s.get('photoSide')) else '')+f'" id="{ident}"><div class="wrap brief-section-grid'+(' brief-section-grid--text' if not pic else '')+f'"><div class="brief-copy">{heading}{content}</div>{pic}</div></section>'
# These two symbols pair the subject of the safety topic with a recognizable outline.
SAFETY_TOPIC_ICONS = {
 'calendar': (
  'M12 19H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v3'
  'M3 8h14M7 2v4m6-4v4M7 12h3m-3 3h3'
  'M22 14c0 3-4 7-4 7s-4-4-4-7a4 4 0 0 1 8 0Z'
  'M19 14a1 1 0 1 0-2 0 1 1 0 0 0 2 0Z'
 ),
 'first-aid': (
  'M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2'
  'M5 7h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2Z'
  'M11 10h2v3h3v2h-3v3h-2v-3H8v-2h3Z'
 ),
}

def section_grid(route, sections):
 keys=[section['icon'] for section in sections]
 if len(keys) != len(set(keys)):
  raise ValueError(f'Duplicate section icons on {route}')
 cards=[]
 for i, section in enumerate(sections):
  title=section['title']
  ident=section.get('id', 'sekcja-'+str(i))
  icon=section['icon']
  outline=SAFETY_TOPIC_ICONS.get(icon, FEATURE_ICONS[icon])
  photo='<figure>'+image(route,section['image'])+'</figure>' if section.get('image') else ''
  content=copy(section['blocks'])
  if section.get('endAction'):
   action=section['endAction']
   content+=button(route,action['label'],action['target'],'style="max-width:100%;white-space:normal;height:auto;text-align:center;padding-block:14px;margin-top:18px"')
  cards.append(
   f'<details class="brief-topic-card" id="{E(ident)}">'
   f'<summary><svg class="brief-topic-symbol" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{outline}"/></svg><h3>{E(title)}</h3>'
   '<svg class="brief-topic-toggle" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/><path d="M12 5v14"/></svg></summary>'
   f'<div class="brief-topic-body"><div class="brief-topic-copy">{content}</div>{photo}</div></details>'
  )
 return '<section class="wrap brief-topic-section"><h2>Jak dbamy o bezpieczeństwo?</h2><div class="brief-topic-grid">'+''.join(cards)+'</div></section>'

JOIN_WEEKS_ART = '''<svg class="join-weeks-art" aria-hidden="true" width="172" height="84" viewBox="0 0 172 84" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" style="display:block;margin:0 auto 20px">
  <g transform="rotate(-10 48 42)">
    <rect x="21" y="16" width="54" height="53" rx="8" fill="#ffefb8"/>
    <path d="M21 32h54M34 11v11m28-11v11"/>
    <circle cx="48" cy="50" r="7" fill="#fffdf0"/>
    <path d="M48 37v2m0 22v2M35 50h2m22 0h2M39 41l1.5 1.5m15 15L57 59m0-18-1.5 1.5m-15 15L39 59"/>
  </g>
  <g transform="rotate(10 124 42)">
    <rect x="97" y="16" width="54" height="53" rx="8" fill="#ffefb8"/>
    <path d="M97 32h54m-41-21v11m28-11v11"/>
    <path d="M106 56c10 0 10-16 23-16 6 0 10 4 11 8-7-4-13 5-4 8h6" fill="#fffdf0"/>
    <path d="M110 61q4-3 9 0t9 0 9 0"/>
  </g>
  <circle cx="86" cy="43" r="14" fill="#111"/>
  <path d="M80 43h12m-6-6v12" stroke="white" stroke-width="3"/>
  <path d="M4 23h8m-4-4v8m149 28h10m-5-5v10M79 12l-3-5m10 3V3m7 9 3-5" stroke-width="2"/>
</svg>'''

def contact(route, custom=None):
 intro='<h2>Masz pytanie?</h2>'
 if route=='wyjazdy/lazy':
  intro='<h2>MASZ PYTANIE?</h2><p>Pierwsze kolonie nad morzem? Zastanawiasz się, czy Łazy będą odpowiednim miejscem dla Twojego dziecka?</p><p>Odezwij się do nas! Chętnie opowiemy Ci o naszym programie, ośrodku i wakacyjnych przygodach z LONGWAVE.</p><p><strong>Zuzia i Tomek – LONGWAVE</strong></p>'
 elif route=='wyjazdy/jastarnia':
  intro='<h2>MASZ PYTANIE?</h2><p>Pierwszy obóz windsurfingowy? Nie wiesz, którą bazę wybrać lub czy Jastarnia będzie odpowiednim miejscem dla Twojego dziecka?</p><p>Odezwij się do nas! Chętnie odpowiemy na wszystkie pytania i pomożemy Ci wybrać odpowiednią przygodę.</p><p><strong>Zuzia i Tomek – LONGWAVE</strong></p>'
 elif route=='wyjazdy/dabki':
  intro='<h2>MASZ PYTANIE?</h2><p>Pierwszy obóz sportowy? Pierwsza przygoda z windsurfingiem lub językiem hiszpańskim?</p><p>Zastanawiasz się, czy LONGWAVE CAMP Dąbki będzie odpowiednim miejscem dla Twojego dziecka?</p><p>Odezwij się do nas! Chętnie opowiemy Ci o naszym programie i pomożemy wybrać odpowiednią wakacyjną przygodę.</p><p><strong>Zuzia i Tomek - LONGWAVE</strong></p>'
 if custom:
  title,*paragraphs,signature=custom
  intro=f'<h2>{E(title)}</h2>'+''.join(f'<p>{E(line)}</p>' for line in paragraphs)+f'<p><strong>{E(signature)}</strong></p>'
 return '<section class="brief-contact" id="kontakt-strony"><div class="wrap">'+intro+'<div class="brief-actions">'+button(route,'+48 882 334 889','tel:+48882334889')+button(route,'info@longwaveboards.com','mailto:info@longwaveboards.com')+'</div></div></section>'
def values_markup(route,values):
 cards=''.join(values).replace('src="../assets/','src="'+prefix(route)+'../assets/').replace('srcset="../assets/','srcset="'+prefix(route)+'../assets/').replace(', ../assets/',', '+prefix(route)+'../assets/')
 return '<section class="brief-values wrap" id="wartosci"><p class="kicker">Nasze wartości</p><h2>Dlaczego LONGWAVE?</h2><div class="brief-value-track" tabindex="0" role="region" aria-label="Osiem wartości LONGWAVE">'+cards+'</div></section>'
def reels_markup(route,items,key,sections):
 if not items:return ''
 title={'lazy':'LONGWAVE CAMP ŁAZY VIBES','jastarnia':'LONGWAVE CAMP JASTARNIA VIBES','dabki':'LONGWAVE CAMP DĄBKI VIBES','rodos':'LONGWAVE CAMP GRECJA VIBES','festiwal':'Festiwal Longwave Vibes'}[key]
 base=prefix(route)+'../assets/'
 def reel_source(x):
  return 'data-camp-loop src="'+base+x['src']+'" ' if key in ('lazy','jastarnia','dabki','rodos') else ''
 clips=''.join('<video '+reel_source(x)+'muted loop playsinline disablepictureinpicture disableremoteplayback preload="none" poster="'+base+x['poster']+'" data-reel-src="'+base+x['src']+'" aria-label="'+E(sections.get(x.get('section'),title)+' · nagranie '+str(i))+'"></video>' for i,x in enumerate(items,1))
 track='<div class="brief-reel-track" tabindex="0" role="region" aria-labelledby="vibes-heading">'+clips+'</div>' if len(items)>1 else '<div class="brief-reel-track">'+clips+'</div>'
 return '<section class="brief-reels wrap" id="vibes"><h2 id="vibes-heading">'+E(title)+'</h2>'+track+'</section>'
def distance_markup(label, description=None):
 return f"""<section class="wrap brief-distance">
 <div class="distance-route" aria-hidden="true">
  <svg viewBox="0 0 44 44"><path d="M3 21 22 5l19 16M8 17v22h28V17M18 39V28h8v11"/></svg>
  <svg class="distance-path" viewBox="0 0 800 44" preserveAspectRatio="none"><path d="M2 22C82 8 130 38 216 22S345 11 410 22S545 36 620 22S730 10 798 22"/></svg>
  <svg viewBox="0 0 44 44"><path d="M13 21C13 8 26 1 36 10C29 8 26 14 29 20M2 28c5 0 5-4 10-4s5 4 10 4 5-4 10-4 5 4 10 4M2 37c5 0 5-4 10-4s5 4 10 4 5-4 10-4 5 4 10 4"/></svg>
 </div>
 <h2>{E(label)}</h2>{copy(description or [])}</section>"""
def packing_markup(route):
 items=[
  ('Czapka po pływaniu i nakrycie głowy chroniące przed słońcem','M3 15v-3a8 8 0 0 1 16 0v3H3Zm0 0 5 4h13q2 0 0-2l-2-2M11 4V2m0 2q-4 3-4 11'),
  ('Legitymacja szkolna','M4 5h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM6 10a2 2 0 1 0 4 0 2 2 0 1 0-4 0ZM5 16a3 3 0 0 1 6 0m3-6h5m-5 4h4'),
  ('Kieszonkowe — około 100 zł','M3 8a2 2 0 0 1 2-2l12-3v4M3 8v10a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2H5q-2 0-2 1Zm18 3h-5a2.5 2.5 0 0 0 0 5h5m-4-2.5h.1'),
  ('Mały plecak','M9 5V4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v1M4 12a8 8 0 0 1 16 0v7a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3ZM7 22v-6a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v6M7 17h10m-7-8h4'),
  ('Krem z filtrem UV','M5 3h14l-2 15H7ZM7 18v3h10v-3M5 6h14m-9 6a2 2 0 1 0 4 0 2 2 0 1 0-4 0Zm2-4v.5m0 7v.5m-4-4h.5m7 0h.5'),
  ('Strój kąpielowy na przebranie','M4 5h16l2 14h-8l-2-6-2 6H2ZM4 8h16m-8 0-2 3m2-3 2 3M3 13q4 0 4-5m14 5q-4 0-4-5'),
  ('Kurtka przeciwdeszczowa','M7 7q0-5 5-5t5 5l3 2 2 10-4 1-1-6v8H7v-8l-1 6-4-1L4 9Zm0 0 5 4 5-4m-5 4v11m-5-3 3-3m7 3-3-3'),
  ('Dwa ręczniki: pod prysznic i na plażę','M2 5h20M5 5v16h10V5M5 17h10M15 14h4V5m-4 6h4'),
  ('Dres i wygodne ubrania do aktywności','M8 3Q12 9 16 3l6 4-3 5-2-1v10H7V11l-2 1-3-5ZM7 18h10')
 ]
 blocks=[]
 if route=='wyjazdy/lazy':
  blocks=[{'type':'strong','text':'Co spakować dziecku na kolonie nad morzem w Łazach?'},
          {'type':'p','text':'Przygotuj się na wodne szaleństwo, sport i wakacyjne przygody z LONGWAVE'}]
 elif route=='wyjazdy/jastarnia':
  blocks=[{'type':'strong','text':'Co spakować na obóz windsurfingowy w Jastarni?'},
          {'type':'p','text':'Przygotuj się na aktywne wakacje na Półwyspie Helskim. Sprawdź najważniejsze rzeczy, które warto zabrać na LONGWAVE CAMP.'}]
 elif route=='wyjazdy/dabki':
  blocks=[{'type':'strong','text':'Co spakować na obóz sportowo-językowy w Dąbkach?'},
          {'type':'p','text':'Przygotuj się na aktywne wakacje, wodne przygody i odkrywanie języka hiszpańskiego z LONGWAVE.'}]
 illustrated=bool(blocks)
 blocks.extend({'type':'li','text':label,'packingIcon':path if illustrated else None} for label,path in items)
 return section(route,{'id':'nie-zapomnij','kind':'split','title':'Nie zapomnij!','image':'lazy-nie-zapomnij.webp' if illustrated else 'packing.webp','portraitPhoto':illustrated,'blocks':blocks},0)
def may_facts():
 facts=[
  ('Katamaran','Lagoon 42','M12 2v13H3L12 2Zm3 4 6 9h-6ZM2 18h20l-3 3H5Z'),
  ('Liczba noclegów','7 nocy','M20.5 14A9 9 0 0 1 10 3.5 9 9 0 1 0 20.5 14ZM17 2l1.2 3.8L22 7l-3.8 1.2L17 12l-1.2-3.8L12 7l3.8-1.2Z'),
  ('Wielkość grupy','Maks. 8 uczestników','M13 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM2 21v-2a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v2M16 4a4 4 0 0 1 0 8m2 2a5 5 0 0 1 4 5v2'),
  ('Port bazowy','Sukošan','M15 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM12 8v14M7 11h10M2 14q1 7 10 8 9-1 10-8M2 18v-4l4 2m12 0 4-2v4')]
 return '<dl class="may-facts">'+''.join(
  f'<div><dt><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{path}"/></svg>{label}</dt><dd>{value}</dd></div>'
  for label,value,path in facts)+'</dl>'

def booking_markup(route,p,terms,phone):
 from home_offers import link
 groups={}
 for t in terms:groups.setdefault(t['title'],[]).append(t)
 markup=''
 for title,items in groups.items():
  markup+='<div class="brief-term-group"><h3>'+E(title)+'</h3>'
  for t in items:
   action='<span class="term-pending">Zapisy wkrótce</span>' if t.get('draft') else '<a class="pill" href="'+link(t)+'">Zarezerwuj'+ARROW+'</a>'
   date_and_price='<strong>'+E(t['dates'])+'</strong>'
   if p.get('sailingLayout'):
    date_and_price+='<p>'+E(t['priceLabel'])+' / osoba</p>'
   markup+='<div class="brief-term-row"><div>'+date_and_price+'</div>'+action+'</div>'
  markup+='</div>'
 if p.get('location')=='jastarnia' and not any('2.0' in t['title'] for t in terms):markup+='<div class="brief-term-group"><h3>LONGWAVE Home Spot 2.0</h3><p>Terminy drugiej bazy nie są jeszcze opublikowane w aplikacji.</p></div>'
 if not markup:
  planned=p.get('plannedDates',[])
  prices=next((s.get('priceOptions',[]) for s in p.get('sections',[]) if s.get('id')=='ceny'),[]) if p.get('sailingLayout') else []
  markup=''.join('<div class="brief-term-row"><div><strong>'+E(x)+'</strong>'+''.join('<p>'+E(o['label'])+' · cena regularna '+E(o['regular'])+' zł / osoba; cena promocyjna '+E(o['promo'])+' zł / osoba.</p>' for o in prices if o['date']==x)+'</div><span class="term-pending">Zapowiedź wyjazdu</span></div>' for x in planned)+'<p>Zapisy na ten wyjazd nie są jeszcze otwarte w aplikacji. Sprawdź aktualną dostępność lub skontaktuj się z nami.</p>'
 booking_url='https://app.longwaveboards.com/#oferty'
 if p.get('sailingLayout'):
  active=next((term for term in terms if not term.get('draft')),None)
  if active:
   booking_url=html.unescape(link(active))
 intro='<p class="kicker">Twój kolejny wyjazd</p><h2>Terminy i rezerwacja</h2>'
 if route=='wyjazdy/lazy':
  intro='<h2>TERMINY OBOZÓW I KOLONII W ŁAZACH 2027</h2><p><strong>Twoja kolej na wodne szaleństwo!</strong><br>Wybierz termin LONGWAVE CAMP Łazy i zarezerwuj wakacyjną przygodę w aplikacji LONGWAVE.</p>'
 elif route=='wyjazdy/jastarnia':
  intro='<h2 class="jastarnia-terms-title">TERMINY OBOZÓW WINDSURFINGOWYCH – JASTARNIA 2027</h2><p><strong>Twój kolejny wyjazd zaczyna się tutaj!</strong><br>Wybierz bazę LONGWAVE HOME SPOT lub HOME SPOT 2.0, znajdź odpowiedni termin i zarezerwuj swoją wakacyjną przygodę w aplikacji LONGWAVE.</p>'
 elif route=='wyjazdy/dabki':
  intro='<h2 class="jastarnia-terms-title">TERMINY OBOZÓW SPORTOWO-JĘZYKOWYCH W DĄBKACH 2027</h2><p><strong>¡Vamos! Czas na kolejną przygodę!</strong><br>Wybierz termin obozu sportowego z nauką języka hiszpańskiego i zarezerwuj swoje wakacje w aplikacji LONGWAVE.</p>'
 elif p.get('mayBooking'):
  intro=f'<h2 class="rodos-terms-title">{E(p["bookingHeading"])}</h2>'
  if len(terms)==1 and terms[0].get('start')=='2027-05-01' and terms[0].get('end')=='2027-05-08':
   markup=(f'<div class="brief-term-group"><h3>{E(p["mayBooking"])}</h3>'
           f'<strong>1–8 maja 2027</strong>{may_facts()}'
           f'<div class="brief-term-row"><strong>{E(terms[0]["priceLabel"])} / osoba</strong>{action}</div></div>')
  else:
   intro+=f'<h3>{E(p["mayBooking"])}</h3>'
 elif p.get('festivalBooking'):
  title,edition,lead,invite=p['festivalBooking']
  intro=f'<h2 class="rodos-terms-title">{E(p["bookingHeading"])}</h2>'
  if len(terms)==1 and terms[0].get('start')=='2027-05-27' and terms[0].get('end')=='2027-05-30':
   markup=(f'<div class="brief-term-group"><h3>{E(title)}</h3><div class="brief-term-row">'
           f'<div><strong>{E(edition)}</strong><p>{E(lead)}</p><p>{E(invite)}</p></div>{action}</div></div>')
  else:
   intro+=f'<p>{E(lead)}</p><p>{E(invite)}</p>'
 elif p.get('bookingHeading'):
  intro='<h2 class="rodos-terms-title">'+E(p['bookingHeading'])+'</h2><p><strong>'+E(p['bookingLead'])+'</strong><br>'+E(p['bookingText'])+'</p>'
 return '<section class="wrap brief-booking" id="dostepnosc"><div class="brief-booking-main">'+intro+'<div class="brief-terms">'+markup+'</div></div><aside class="brief-booking-app">'+phone.replace('src="../assets/', 'src="'+prefix(route)+'../assets/')+'<p>Wybierz termin i dokończ zapis w aplikacji.</p>'+button(route,'Przejdź do aplikacji',booking_url)+'</aside></section>'
def faq_markup(groups,route=None):
 def question(q):
  content=copy(q['blocks'],route=route)
  if route and q.get('links'):
   content+='<div class="faq-links">'+''.join(button(route,x['label'],x['target']) for x in q['links'])+'</div>'
  return f'<details><summary>{E(q["title"])}</summary><div class="brief-details-body">{content}</div></details>'
 return ''.join('<section class="wrap brief-faq-group"><h2>'+E(g['title'])+'</h2>'+''.join(question(q) for q in g['questions'])+'</section>' for g in groups)
def booking_page(mod):
 route='noclegi/rezerwuj'
 url='https://app.longwaveboards.com/lodging/index.html?oferta=home-spot'
 body=(
  '<div class="stay-reservation">'
  '<h1>Rezerwacja noclegu w HOME SPOT Jastarnia</h1>'
  f'<iframe title="Rezerwacja noclegu w HOME SPOT Jastarnia" src="{url}&amp;widok=popup"></iframe>'
  f'<a href="{url}">Otwórz formularz bezpośrednio w aplikacji</a></div>'
 )
 mod.shell(route,'Zarezerwuj pobyt w HOME SPOT Jastarnia',
           'Wybierz termin i sprawdź dostępność domków LONGWAVE HOME SPOT na kempingu Molo Surf w Jastarni.',body)

def build():
 pages=PAGES
 source=ROOT/'sources/homepage.html';source.write_text(patch_menu(source.read_text(),''))
 spec=importlib.util.spec_from_file_location('content_builder',ROOT/'tools/build-content-pages.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 booking_page(mod)
 catalog=json.loads((SITE/'location-offers.json').read_text())['items']
 live=json.loads((ROOT/'dist/offers.json').read_text())['items']
 faq=next(p for p in pages if p['route']=='faq')['faq']
 # Reuse the artwork from the homepage without its interactive animation.
 phone_match=re.search(r'(<div class="app-device app-depth">.*?)<div class="app-copy">',source.read_text(),re.S)
 if not phone_match:raise ValueError('Homepage app artwork is missing')
 phone=phone_match.group(1)
 reels=json.loads((ROOT/'sources/destination-reels.json').read_text())
 values=re.findall(r'<article class="home-slide why-slide">.*?</article>',source.read_text(),re.S)
 for p in pages:
  r=p['route'];loc=p.get('location');booking=bool(loc or p.get('offerId') or p.get('inquiry'))
  cta=('#dostepnosc' if loc or p.get('offerId') else '#ceny' if '/rejsy-chorwacja/' in r else '#kontakt-strony' if p.get('contact') or p.get('inquiry') else '#opis')
  label='Zarezerwuj wyjazd' if loc or p.get('offerId') else 'Terminy i ceny' if '#ceny'==cta else 'Porozmawiajmy' if cta=='#kontakt-strony' else 'Poznaj nas'
  terms=[t for t in catalog if t['location']==loc and t['category'].casefold()=='camp'] if loc else [t for t in live if t['offerId']==p.get('offerId')]
  from home_offers import link
  active=next((t for t in terms if not t.get('draft')),None)
  hero_target=link(active) if active else 'https://app.longwaveboards.com/#oferty'
  if p.get('destinationLayout') or p.get('sailingLayout'):label='Zarezerwuj wyjazd';cta='#dostepnosc'
  if p.get('heroButton'):label=E(p['heroButton'])
  herocta='<a class="pill" href="'+(hero_target if p.get('destinationLayout') or p.get('sailingLayout') else cta)+'">'+label+ARROW+'</a>'
  heading='<h1>'+E(p['title'])+'</h1>'
  if p.get('titleSuffix'):
   heading=f'<h1 style="text-transform:uppercase;font-size:min(6.25vw,96px) !important;max-width:100%">{E(p["title"].removesuffix(p["titleSuffix"]))}<span style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)">{E(p["titleSuffix"])}</span></h1>'
  if p.get('technicalHeading'):
   heading=(f'<h1 class="leader-h1">{E(p["technicalHeading"])}</h1>'
            f'<span class="leader-title" aria-hidden="true">{E(p["title"].upper())}</span>')
  if p.get('heroSubtitle'):
   claim=f'<br><strong>{E(p["heroClaim"])}</strong>' if p.get('heroClaim') else ''
   heading+=f'<p class="festival-subtitle">{E(p["heroSubtitle"])}{claim}</p>'
  if p.get('heroHeading'):
   lead='<p>'+E(p['heroLead'])+'</p>' if p.get('heroLead') else ''
   heading=('<div class="camp-headline'+(' sailing-headline' if p.get('sailingLayout') else '')+'"><span>'+E(p['title'].upper())+'</span>'
            '<h1>'+E(p['heroHeading'])+'</h1>'+lead+'</div>')
  body=f'<section class="brief-hero'+(' brief-hero--short' if p.get('faq') else '')+'">'+image(r,p['hero'],True)+'<div class="brief-hero-veil"></div><div class="wrap brief-hero-copy"><p class="kicker">'+E(p['kicker'])+'</p>'+heading+herocta+'</div></section>'
  if p.get('heroYouTube'):
   body=body.replace('"><',f'" data-hero-youtube="{E(p["heroYouTube"])}"><',1)
   poster=image(r,p['hero'],True)
   body=body.replace(poster,f'<div class="location-screen" aria-hidden="true">{poster}</div>',1)
   body=body.replace('</section>','<button type="button" class="film-control" hidden aria-pressed="true">Wyłącz film w tle</button></section>',1)
  if p.get('heroVideo'):
   video=p['heroVideo'];base=prefix(r)+'../assets/signed-43679/'+video
   player=f'<video class="hero-film" data-desktop-src="{base}-desktop.mp4" data-mobile-src="{base}-mobile.mp4" data-start="{4 if video=="prasonisi" else 0}" poster="{base}-poster.webp" muted loop playsinline preload="none" aria-hidden="true"></video>'
   if video=='prasonisi':
    player=player.replace('-poster.webp','-poster-hq.webp')
    player=player.replace('-desktop.mp4','-hq-desktop.mp4').replace('-mobile.mp4','-hq-mobile.mp4').replace('data-start="4"','data-start="0"')
    player=player.replace(' muted ',f' data-desktop-webm="{base}-hq-desktop.webm" data-mobile-webm="{base}-hq-mobile.webm" muted ')
   if p['hero'].startswith('film-poster-'):
    poster_url=prefix(r)+'../assets/'+LIB[p['hero']]['src']
    player=re.sub(r' poster="[^"]+"',f' poster="{E(poster_url)}"',player,count=1)
   body=body.replace('<div class="brief-hero-veil">',player+'<div class="brief-hero-veil">')
   body=body.replace('</section>','<button type="button" class="film-control" hidden aria-pressed="true">Wyłącz film w tle</button></section>',1)
  jumps=[('#opis','Opis campu' if p.get('camp') or loc=='rodos' else 'Poznaj szczegóły')]
  if any(s.get('id')=='zakwaterowanie' for s in p['sections']):jumps.append(('#zakwaterowanie','Zakwaterowanie'))
  if booking:jumps.append((cta,'Terminy i ceny' if cta=='#ceny' else 'Terminy' if cta=='#dostepnosc' else 'Zapytaj o wyjazd'))
  jumps.append(('#faq','FAQ') if p.get('destinationFaq') or p.get('faq') else ('#kontakt-strony','Kontakt'))
  if p.get('destinationLayout'):jumps=[('#opis','Opis wyjazdu'),('#zakwaterowanie','Zakwaterowanie'),('#atrakcje','Atrakcje'),('#faq','FAQ')]
  body+='<nav class="brief-jump" aria-label="Na tej stronie"><div class="wrap">'+''.join(f'<a href="{u}">{E(l)}</a>' for u,l in jumps)+'</div></nav>'
  if p.get('sectionGrid'):
   body+='<section class="wrap brief-intro brief-topic-intro">'+copy(p['intro'])+'</section>'
  else:
   intro_id='opis' if p.get('faq') else {'wyjazdy/jastarnia':'feels-like-home','wyjazdy/lazy':'camp-lazy'}.get(r)
   anchor=f' id="{intro_id}"' if intro_id else ''
   body+='<section class="wrap brief-intro"'+anchor+'>'+copy(p['intro'])+'</section>'
  if p['features']:body+=feature_cards(p['features'],r)
  if p.get('faq'):body+='<div id="faq">'+faq_markup(p['faq'],r)+'</div>'
  values_after=p.get('valuesAfter')
  reel_key=p.get('reelsKey')
  clips=reels.get(reel_key,[])
  section_titles={s.get('id'):s['title'] for s in p['sections']}
  if p.get('sectionGrid'):
   body+=section_grid(r,p['sections'])
   if p.get('gallery'):
    body+=gallery(r,p['gallery'],p.get('galleryLabel','#longwavefamilyvibes'))
  for i,s in enumerate([] if p.get('sectionGrid') else p['sections']):
   if p.get('sailingLayout') and s.get('id')=='ceny':
    body+=booking_markup(r,p,terms,phone);continue
   body+=section(r,s,i)
   if r=='wyjazdy/jastarnia' and s.get('id')=='zakwaterowanie':
    body+='<div class="wrap brief-stay-choice">'+button(r,'Porównaj oba noclegi w Jastarni','noclegi/')+'</div>'
   if s.get('id')=='atrakcje' and clips:body+=reels_markup(r,clips,reel_key,section_titles)
   if values_after and s.get('id')==values_after:body+=values_markup(r,values)
   if p.get('packing') and s.get('id')==p.get('reelsAfter'):body+=packing_markup(r)
   if s.get('id')=='zakwaterowanie' and p.get('rooms'):body+=gallery(r,p['rooms'],p.get('roomsLabel','Zajrzyj do środka.'),'baza-galeria')
   if (s.get('id')==p.get('galleryAfter') if p.get('galleryAfter') else i==1) and p.get('gallery'):body+=gallery(r,p['gallery'],p.get('galleryLabel','#longwavefamilyvibes'))
   if s['kind']=='packages':body+='<div class="wrap brief-packages">'+''.join('<article><h3>'+E(x['label'])+'</h3><strong>'+E(x['price'])+'</strong><span>za osobę</span></article>' for x in p.get('packages',[]))+'</div>'
  if p.get('map'):
   query=quote(p['map'])
   if p.get('distance'):body+=distance_markup(p['distance'],p.get('distanceCopy'))
   body+='<section class="brief-map" id="mapa" aria-label="Mapa dojazdu"><iframe title="Mapa: '+E(p['map'])+'" src="https://maps.google.com/maps?q='+query+'&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe><div class="wrap"><a href="https://www.google.com/maps/search/?api=1&amp;query='+query+'">Otwórz trasę w Mapach Google '+ARROW+'</a></div></section>'
  from datetime import date
  if p.get('promo') and date.today()<=date(2027,3,31):
   message='DO KOŃCA MARCA ZNIŻKA NA WYJAZDY. SPRAWDŹ I ZAPISZ SIĘ W APLIKACJI LONGWAVE'
   body+='<aside class="brief-promo"><a href="https://app.longwaveboards.com/#oferty"><span>'+message+'</span>'+3*('<span aria-hidden="true">'+message+'</span>')+'</a></aside>'
  if p.get('destinationLayout'):body+=booking_markup(r,p,terms,phone)
  if p.get('destinationFaq'):
   questions=p.get('destinationQuestions') or p.get('sailingFaq') or (faq[0]['questions'] if p.get('camp') else [q for g in faq for q in g['questions'] if any(x in q['title'].casefold() for x in ['zapisa','rezerw','ubezpie','płatno'])][:4])
   group={'title':p.get('faqTitle','FAQ — WARTO WIEDZIEĆ'),'questions':questions}
   if r=='wyjazdy/lazy':
    group=json.loads((ROOT/'sources/lazy-faq.json').read_text())
   elif r=='wyjazdy/jastarnia':
    group=json.loads((ROOT/'sources/jastarnia-faq.json').read_text())
   elif r=='wyjazdy/dabki':
    group=json.loads((ROOT/'sources/dabki-faq.json').read_text())
   elif r=='wyjazdy/rodos':
    group=json.loads((ROOT/'sources/rodos-faq.json').read_text())
   elif r=='wyjazdy/festiwal-longwave':
    group=json.loads((ROOT/'sources/festiwal-faq.json').read_text())
   body+='<section class="brief-camp-faq" id="faq">'+faq_markup([group])+'<div class="wrap">'+button(r,'Dowiedz się więcej','faq/')+'</div></section>'
  body+=contact(r,p.get('contactCopy'))
  if r=='faq':body+=mod.first_longwave(r)
  if p.get('joinWeeks') and p.get('joinCopy'):
   caption,title,description,label=p['joinCopy']
   body+='<section class="wrap brief-join" id="polacz-turnusy">'+JOIN_WEEKS_ART+f'<p class="kicker">{E(caption)}</p><h2>{E(title)}</h2><p>{E(description)}</p>'+button(r,label,'https://app.longwaveboards.com/#oferty')+'</section>'
  elif p.get('joinWeeks'):
   body+='<section class="wrap brief-join" id="polacz-turnusy">'+JOIN_WEEKS_ART+'<p class="kicker">JEDEN TYDZIEŃ TO ZA MAŁO?</p><h2>WIĘCEJ NIŻ JEDEN TYDZIEŃ Z LONGWAVE!</h2><p>Połącz turnusy obozów LONGWAVE, spędź więcej czasu na wodzie, rozwijaj swoje umiejętności i przeżyj jeszcze więcej wakacyjnych przygód.</p><p>Możesz również odkrywać inne lokalizacje naszych obozów nad morzem. Szczegóły organizacyjne ustalimy wspólnie przed rezerwacją.</p>'+button(r,'Sprawdź terminy w aplikacji LONGWAVE','https://app.longwaveboards.com/#oferty')+'</section>'
  related=[('Łazy','wyjazdy/lazy/','lazy-grupa'),('Jastarnia','wyjazdy/jastarnia/','jastarnia-ekipa'),('Dąbki','wyjazdy/dabki/','dabki-windsurf'),('Grecja','wyjazdy/rodos/','rodos-windsurf')] if loc else [('Festiwal LONGWAVE','wyjazdy/festiwal-longwave/','festiwal-ekipa'),('Rodos dla każdego','wyjazdy/rodos-dla-kazdego/','rodos-windsurf'),('Rejsy Chorwacja','wyjazdy/rejsy-chorwacja/','sailing-maj-zatoka')]
  if r.startswith('o-longwave') or r=='faq':
   related=[('Nasza historia','o-longwave/','historia-pasja'),('Community','o-longwave/club/','community-ekipa'),('Program liderski','o-longwave/program-liderski/','jastarnia-ekipa'),('Bezpieczeństwo','o-longwave/bezpieczenstwo/','lazy-grupa')]
  elif r.startswith('eventy/'):
   related=[('Oferty dla grup','eventy/dla-firm/','festiwal-ekipa'),('Zielone szkoły','eventy/zielone-szkoly/','zielone-szkoly-hero'),('Home Spot Jastarnia','noclegi/home-spot-jastarnia/','jastarnia-domek')]
  related=[x for x in related if x[1].rstrip('/')!=r][:3]
  body+='<section class="wrap brief-related"><h2>Odkrywaj z LONGWAVE pozostałe kierunki</h2><div>'+''.join('<a href="'+href(r,u)+'">'+image(r,img)+'<h3>'+E(t)+ARROW+'</h3></a>' for t,u,img in related if u.rstrip('/')!=r)+'</div></section>'
  desc=' '.join(p['intro'][0]['text'].split())+' '+p['kicker']
  mod.shell(r,p['title'],desc[:165],body)
  file=SITE/r/'index.html';htmltext=file.read_text().replace('class="content-page ', 'class="brief-page content-page ')
  htmltext=re.sub(r'<link rel="stylesheet" href="[^"]*support-layouts.css[^"]*">','',htmltext)
  htmltext=re.sub(r'<script defer src="[^"]*content-motion.js[^"]*"></script>','',htmltext)
  if 'class="brief-booking-app"' in body:
   htmltext=htmltext.replace('</head>',f'<link rel="stylesheet" href="{prefix(r)}app-depth.css?v={APP_DEPTH_VERSION}"></head>')
  htmltext=htmltext.replace('</head>',f'<link rel="stylesheet" href="{prefix(r)}brief-pages.css?v={VERSION}"><script defer src="{prefix(r)}brief-pages.js?v={VERSION}"></script></head>')
  htmltext=htmltext.replace('<span>LONGWAVE Zuzanna Przybylska · NIP 5842812617</span>','')
  file.write_text(htmltext)
 # Sailing overview links the two distinct offers rather than mixing dates and prices.
 r='wyjazdy/rejsy-chorwacja'
 body=('<section class="wrap brief-intro sailing-intro" id="opis">'
       '<p class="kicker">Wyjazdy dla dorosłych i rodzin</p>'
       '<div class="camp-headline sailing-headline"><span>CHORWACJA POD ŻAGLAMI.</span>'
       '<h1>Rejsy żeglarskie w Chorwacji</h1></div></section><section class="wrap brief-sailing-grid">')
 trips=[
  ('majowka','sailing-maj-zatoka','1–8 maja 2027','MAJÓWKA NA KATAMARANIE W CHORWACJI',
   'Rozpocznij sezon pod żaglami!','Tydzień na Adriatyku, odkrywanie nowych miejsc, wspólne przygody.',
   'Poznaj majówkę na katamaranie'),
  ('wrzesien','sailing-wrzesien-jacht','11–18 lub 18–25 września 2027','WRZEŚNIOWE REJSY ŻEGLARSKIE W CHORWACJI',
   'Przedłuż lato z LONGWAVE!','Odkrywaj Adriatyk, ciesz się czasem na wodzie, poznawaj nowych ludzi.',
   'Poznaj wrześniowe rejsy')]
 for route,img,date,title,lead,description,cta in trips:
  body+=(f'<a href="{route}/">{image(r,img)}<div><p class="kicker">{date}</p><h2>{title}</h2>'
         f'<p><strong>{lead}</strong><br>{description}</p><span class="pill">{cta} {ARROW}</span></div></a>')
 body+='</section>'+contact(r,[
  'MASZ PYTANIE?', 'Marzysz o wakacjach pod żaglami, ale nie wiesz, który rejs wybrać?',
  'Chętnie pomożemy Ci zaplanować morską przygodę i wybrać odpowiedni termin wyjazdu.',
  'Do zobaczenia na Adriatyku!', 'Zuzia i Tomek - LONGWAVE'])
 mod.shell(r,'Rejsy żeglarskie w Chorwacji','Rejsy LONGWAVE w Chorwacji: majówka na katamaranie i wrześniowe wyjazdy pod żaglami w 2027 roku.',body)
 file=SITE/r/'index.html';file.write_text(file.read_text().replace('class="content-page ','class="brief-page content-page ').replace('</head>',f'<link rel="stylesheet" href="{prefix(r)}brief-pages.css?v={VERSION}"></head>'))
 overview=file.read_text()
 overview=re.sub(r'<script defer src="[^"]*content-motion.js[^"]*"></script>','',overview)
 overview=overview.replace('<span>LONGWAVE Zuzanna Przybylska · NIP 5842812617</span>','')
 file.write_text(overview)
 for f in SITE.rglob('index.html'):
  r=str(f.parent.relative_to(SITE));r='' if r=='.' else r
  text=destination_covers(patch_menu(f.read_text(),r),r)
  text=re.sub(r'editorial.js\?v=[^"\s]+','editorial.js?v='+EDITORIAL_VERSION,text)
  # Previous homepage content links must follow the new audience split too.
  if not r:text=text.replace('href="wyjazdy/rodzinne/"','href="wyjazdy/festiwal-longwave/"')
  f.write_text(text)
 print('MENU: rendered',len(pages)+1,'pages and updated shared navigation.')
if __name__=='__main__':build()
