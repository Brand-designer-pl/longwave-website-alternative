"""Prepare metadata for the GitHub Pages preview.
Production indexing, canonical URLs and sitemap require an approved final domain.
"""
import html,json,re,hashlib,importlib.util
from pathlib import Path
from urllib.parse import urljoin
from faq_layout import apply_faq_layout
from disclosure_markup import add_disclosure_controls
from link_icons import add_link_icons
ROOT=Path(__file__).resolve().parents[1]
# Tag only directional arrows inside actions; leave account/menu/section icons alone.
ARROW_PATHS={
 'M4 20C8 18 13 11 20 4M9 4C13 5 17 4 20 4C19 8 20 12 19 15',
 'M12 4v16m-6-6 6 6 6-6',
 'M4 12C8 11 14 13 20 12M14 5C16 8 18 10 20 12C18 14 16 16 14 19',
 'M20 12C15 11 10 13 4 12M10 5C8 8 6 10 4 12C6 14 8 16 10 19',
 'M19 12C15 11 10 13 4 12M10 5C8 8 6 10 4 12C6 14 8 16 10 19'}
def mark_action_arrows(text):
 def action(match):
  def svg(icon):
   value=icon[0]
   paths=re.findall(r'<path[^>]* d="([^"]+)"',value)
   if not (any(d in ARROW_PATHS for d in paths) or 'location-icons.svg#arrow' in value):return value
   tag=value.split('>',1)[0]
   if re.search(r'class="[^"]*\baction-arrow\b',tag):return value
   if 'class="' in tag:return value.replace('class="','class="action-arrow ',1)
   return value.replace('<svg','<svg class="action-arrow"',1)
  return re.sub(r'<svg\b[^>]*>.*?</svg>',svg,match[0],flags=re.S)
 return re.sub(r'<(a|button)\b[^>]*>.*?</\1>',action,text,flags=re.S)

def mark_long_headings(text):
 # A display face works best for short titles. Ignore decorative icons and
 # count words after decoding entities and line breaks.
 def heading(match):
  tag, body, closing = match.groups()
  body = re.sub(r'<svg\b[^>]*>.*?</svg>', '', body, flags=re.S | re.I)
  label = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', body)).split())
  if len(label) <= 48 and len(label.split()) <= 7:
   return match[0]
  classes = re.search(r'\bclass=(["\'])(.*?)\1', tag)
  if classes and 'long-heading' in classes[2].split():
   return match[0]
  if classes:
   tag = tag[:classes.start(2)] + 'long-heading ' + tag[classes.start(2):]
  else:
   tag = tag[:-1] + ' class="long-heading">'
  return tag + match[2] + closing
 return re.sub(r'(<h[12]\b[^>]*>)(.*?)(</h[12]>)', heading, text, flags=re.S | re.I)

def header_logo(text):
 pattern=r'(<a class="wordmark"[^>]*><img src="[^"]*/)logo\.webp" width="1920" height="1357"'
 return re.sub(pattern,r'\1logo-header.webp" width="384" height="211"',text)

def blog_card_photos(text):
 # Use photos from each article when its opening shot also illustrates another post.
 covers = {
  'oboz-sportowy-co-zabrac-nad-morze-lista-rzeczy': 'media-eafa862b40e8.webp',
  'kitesurfing-jastarnia': 'media-6c253ba1f0c4.webp',
  'obozy-windsurfingowe-oferta-2026': 'media-dbbb0cb43dae.webp',
 }
 for slug, filename in covers.items():
  pattern = rf'(<a\b[^>]* href="(?:blog/)?{re.escape(slug)}/"[^>]*>\s*<img src="[^"]*/pages/)[^"]+("[^>]*>)'
  def replace(match):
   tag = match[1] + filename + match[2]
   return re.sub(r'width="\d+" height="\d+"', 'width="768" height="1024"', tag)
  text = re.sub(pattern, replace, text)
 return text

def prepare():
 output=ROOT/'dist'
 editorial_css_version='editorial-'+hashlib.sha256((output/'amigos/editorial.css').read_bytes()).hexdigest()[:12]
 editorial_version='editorial-'+hashlib.sha256((output/'amigos/editorial.js').read_bytes()).hexdigest()[:12]
 settings=json.loads((ROOT/'sources/site-settings.json').read_text())
 base=settings['preview_url'].rstrip('/')+'/'
 spec=importlib.util.spec_from_file_location('content_builder',ROOT/'tools/build-content-pages.py')
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 mod.refresh_stay_details()
 disclosure_version=hashlib.sha256((output/'amigos/disclosures.js').read_bytes()).hexdigest()[:12]
 urls=[]
 for file in sorted((output/'amigos').rglob('index.html')):
  route=file.parent.relative_to(output/'amigos').as_posix();route='' if route=='.' else route+'/'
  url=urljoin(base,route);text=file.read_text()
  text=re.sub(r'<footer\b.*?</footer>',lambda _:mod.footer(route.rstrip('/')),text,flags=re.S)
  text=text.replace('<span>Panel uczestnika<small>Aplikacja LONGWAVE</small></span>','<span class="account-label-full">Panel uczestnika<small>Aplikacja LONGWAVE</small></span><svg class="icon account-user" aria-hidden="true" viewBox="0 0 24 24"><circle cx="12" cy="8" r="3.5"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/></svg><span class="account-label-short">Panel</span>')
  text=re.sub(r'editorial\.css\?v=[^\"\']+','editorial.css?v='+editorial_css_version,text)
  text=text.replace('M5 19 19 5M5 5h14v14','M4 20C8 18 13 11 20 4M9 4C13 5 17 4 20 4C19 8 20 12 19 15')
  text=re.sub(r'editorial\.js\?v=[^\"\']+','editorial.js?v='+editorial_version,text)
  text=text.replace('M19 12H5m7-7-7 7 7 7','M20 12C15 11 10 13 4 12M10 5C8 8 6 10 4 12C6 14 8 16 10 19')
  text=text.replace('M5 12h14m-7-7 7 7-7 7','M4 12C8 11 14 13 20 12M14 5C16 8 18 10 20 12C18 14 16 16 14 19')
  if route in ("", "blog/"):
   text=blog_card_photos(text)
  text=header_logo(text)
  text=text.replace('account-label-short">Panel</span>','account-label-short">Panel uczestnika</span>')
  depth='../'*len([x for x in route.split('/') if x])
  text=re.sub(r'<link rel="stylesheet" href="[^"]*client-corrections.css[^"]*">','',text)
  version=hashlib.sha256((output/'amigos/client-corrections.css').read_bytes()).hexdigest()[:12]
  text=text.replace('</head>','<link rel="stylesheet" href="'+depth+'client-corrections.css?v='+version+'"></head>')
  for asset in ('home-refresh.js','reviews.js','home-refresh.css','brief-pages.css','brief-pages.js',
                'completion.css','content-pages.css','locations.css','support-layouts.css',
                'trip-overviews.css','trip-picker.css','app-depth.css','place-photos.css'):
   v=hashlib.sha256((output/'amigos'/asset).read_bytes()).hexdigest()[:12]
   text=re.sub(re.escape(asset)+r'(?:\?v=[^\"\']+)?(?=["\'])',asset+'?v='+v,text)
  text=add_disclosure_controls(apply_faq_layout(text, route))
  if ' data-disclosure>' in text:
   text=re.sub(r'<script defer src="[^"]*disclosures\.js\?v=[^"]+"></script>','',text)
   text=text.replace('</head>',f'<script defer src="{depth}disclosures.js?v={disclosure_version}"></script></head>')
  if not route:
   pattern=r'<a class="pill(?: social-icon-only)?" href="https://www.instagram.com/longwave_boards/"[^>]*>.*?</a>'
   profile_link=re.search(pattern, mod.HEADER_SOURCE.read_text())
   if profile_link:
    text=re.sub(pattern, lambda _:profile_link[0], text, count=1)
  text=add_link_icons(mark_long_headings(mark_action_arrows(text)))
  text=re.sub(r'<link\b[^>]*rel=[\"\']canonical[\"\'][^>]*>','',text)
  text=re.sub(r'<meta\b[^>]*(?:property|name)=[\"\']og:url[\"\'][^>]*>','',text)
  text=re.sub(r'<meta\b[^>]*name=[\"\']robots[\"\'][^>]*>','',text)
  tags='<meta name="robots" content="'+'noindex,nofollow'+'"><link rel="canonical" href="'+html.escape(url,quote=True)+'"><meta property="og:url" content="'+html.escape(url,quote=True)+'">'
  head,body=text.split('</head>',1)
  head=re.sub(r'(?m)^[ \t]+$', '', head)
  text=head+tags+'</head>'+body;file.write_text(text);urls.append(url)
 robots='User-agent: *\nAllow: /\n'
 (output/'robots.txt').write_text(robots)
 (output/'404.html').write_text('<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Nie znaleziono strony | LONGWAVE</title><style>body{margin:0;background:#f1f3f5;color:#14333c;font-family:Arial,sans-serif}main{max-width:760px;margin:15vh auto;padding:28px}h1{font-size:clamp(2.5rem,7vw,5rem);letter-spacing:-.05em}p{line-height:1.8}a{display:inline-block;border-radius:100px;background:#101010;color:white;padding:18px 28px;text-decoration:none}a:focus-visible{outline:3px solid #287c83;outline-offset:5px}</style></head><body><main><p>LONGWAVE · 404</p><h1>Ta fala prowadzi gdzie indziej.</h1><p>Nie znaleźliśmy strony pod tym adresem. Wróć do LONGWAVE i wybierz swoją kolejną przygodę.</p><a href="'+html.escape(base,quote=True)+'">Wróć na stronę główną</a></main></body></html>')
 from google_review_summary import refresh
 refresh(output / 'amigos', base)
 return len(urls)
if __name__=='__main__':
 print('Prepared',prepare(),'preview pages')
