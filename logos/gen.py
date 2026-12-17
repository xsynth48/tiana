import subprocess, os

GLYPHS = {}

GLYPHS['khatam'] = dict(
    base='#12161c',
    body='''
    <rect x="64" y="64" width="128" height="128" fill="#e8663d"/>
    <rect x="64" y="64" width="128" height="128" fill="#e8663d" transform="rotate(45 128 128)"/>
    <rect x="104" y="104" width="48" height="48" fill="#12161c"/>
    <rect x="104" y="104" width="48" height="48" fill="#12161c" transform="rotate(45 128 128)"/>
    ''',
    desc="Étoile à huit branches (khatam), deux carrés superposés, terracotta sur nuit.")

GLYPHS['mono'] = dict(
    base='#f4f1e8',
    body='''
    <rect x="58" y="62" width="140" height="44" fill="#14181f"/>
    <rect x="106" y="62" width="44" height="132" fill="#14181f"/>
    ''',
    desc="Monogramme T massif, deux rectangles, encre sur ivoire. Le plus sobre.")

GLYPHS['sept'] = dict(
    base='#10131a',
    body='''
    <circle cx="128" cy="50" r="17" fill="#e9edf3"/>
    <circle cx="183" cy="76" r="17" fill="#e9edf3"/>
    <circle cx="206" cy="128" r="17" fill="#4c8dff"/>
    <circle cx="183" cy="180" r="17" fill="#e9edf3"/>
    <circle cx="128" cy="206" r="17" fill="#e9edf3"/>
    <circle cx="73" cy="180" r="17" fill="#e9edf3"/>
    <circle cx="50" cy="128" r="17" fill="#e9edf3"/>
    <circle cx="73" cy="76" r="17" fill="#e9edf3"/>
    ''',
    desc="Sept points en cercle, un seul bleu. Simple, tient à 16 px.")

GLYPHS['porte'] = dict(
    base='#1b2733',
    body='''
    <path d="M78 210 L78 116 A50 50 0 0 1 178 116 L178 210 Z" fill="#e9b872"/>
    <rect x="112" y="136" width="32" height="32" fill="#1b2733"/>
    ''',
    desc="Arche plein cintre avec sa lucarne, sable sur bleu ardoise.")

GLYPHS['bulle'] = dict(
    base='#ffffff',
    body='''
    <path d="M56 62 h144 a18 18 0 0 1 18 18 v86 a18 18 0 0 1 -18 18 h-72 l-40 34 v-34 h-32 a18 18 0 0 1 -18 -18 v-86 a18 18 0 0 1 18 -18 z" fill="#1f6feb"/>
    <circle cx="102" cy="124" r="12" fill="#f2f4f7"/>
    <circle cx="154" cy="124" r="12" fill="#f2f4f7"/>
    ''',
    desc="Bulle de conversation à deux points, bleu franc sur blanc cassé.")

GLYPHS['lien'] = dict(
    base='#111318',
    body='''
    <rect x="52" y="52" width="108" height="108" rx="14" fill="none" stroke="#34d399" stroke-width="26"/>
    <rect x="96" y="96" width="108" height="108" rx="14" fill="none" stroke="#f4f4f5" stroke-width="26"/>
    ''',
    desc="Deux carrés entrelacés, vert et blanc. Idée de lien entre les services.")

TITLE = {'khatam':'Khatam','mono':'Mono','sept':'Sept','porte':'Porte','bulle':'Bulle','lien':'Lien'}

def icon_svg(key, size, x, y):
    g = GLYPHS[key]
    s = size/256.0
    return f'''<g transform="translate({x},{y}) scale({s})">
      <rect x="0" y="0" width="256" height="256" rx="56" fill="{g['base']}"/>
      {g['body']}
    </g>'''

def page(key):
    name = TITLE[key]
    def panel(px, fill, label_fill, label):
        cx = px + 245
        return f'''
        <rect x="{px}" y="56" width="490" height="534" rx="18" fill="{fill}"/>
        {icon_svg(key, 256, cx-128, 88)}
        <text x="{cx}" y="374" text-anchor="middle" font-size="15" fill="{label_fill}" font-family="Noto Sans, DejaVu Sans, sans-serif">256 px</text>
        {icon_svg(key, 32, cx-66, 398)}
        {icon_svg(key, 16, cx+10, 406)}
        <text x="{cx-50}" y="452" text-anchor="middle" font-size="13" fill="{label_fill}" font-family="Noto Sans, DejaVu Sans, sans-serif">32 px</text>
        <text x="{cx+18}" y="452" text-anchor="middle" font-size="13" fill="{label_fill}" font-family="Noto Sans, DejaVu Sans, sans-serif">16 px</text>
        <text x="{cx}" y="560" text-anchor="middle" font-size="13" fill="{label_fill}" font-family="Noto Sans, DejaVu Sans, sans-serif">{label}</text>
        '''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="600" viewBox="0 0 1060 600">
      <rect width="1060" height="600" fill="#ffffff"/>
      <text x="24" y="36" font-size="24" font-weight="700" fill="#14181f" font-family="Noto Sans, DejaVu Sans, sans-serif">{name}</text>
      {panel(20, '#f4f5f7', '#6b7280', 'sur fond clair')}
      {panel(550, '#14161a', '#9aa4b2', 'sur fond sombre')}
    </svg>'''

for key in GLYPHS:
    svg = page(key)
    open(f'{key}.svg','w').write(svg)
    subprocess.run(['magick','-background','white',f'{key}.svg',f'{key}.png'], check=True)
    print('wrote', key)
