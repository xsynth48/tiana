import subprocess

BASE = '#101319'
INK = '#f6f3ea'

DESIGNS = {
# 1. Didone: strong thick/thin contrast, hairline bar, droplet-ish terminal
'didone': '''
    <rect x="94" y="44" width="46" height="8" fill="INK"/>
    <path d="M107 52 C103 96 103 148 107 186 L127 186 C131 148 131 96 127 52 Z" fill="INK"/>
    <rect x="58" y="103" width="126" height="8" fill="INK"/>
    <rect x="104" y="186" width="78" height="8" fill="INK"/>
    <circle cx="182" cy="190" r="7" fill="INK"/>
    <rect x="104" y="186" width="8" height="14" fill="INK"/>
''',
# 2. Slab serif: monolinear, heavy rectangular serifs everywhere
'slab': '''
    <rect x="104" y="44" width="30" height="156" fill="INK"/>
    <rect x="68" y="98" width="122" height="30" fill="INK"/>
    <rect x="60" y="84" width="16" height="58" fill="INK"/>
    <rect x="182" y="84" width="16" height="58" fill="INK"/>
    <rect x="88" y="186" width="102" height="16" fill="INK"/>
''',
# 3. Grotesque: monolinear, no serifs, slightly flared bar, straight foot
'grotesque': '''
    <rect x="106" y="44" width="26" height="134" fill="INK"/>
    <rect x="106" y="176" width="76" height="24" fill="INK"/>
    <path d="M62 102 L176 96 L176 116 L62 122 Z" fill="INK"/>
''',
# 4. Humanist: angled stem top, soft contrast, open curved foot
'humaniste': '''
    <path d="M104 56 L128 44 L128 168 Q128 190 152 190 Q168 190 176 176 L188 186 Q176 202 150 202 Q104 202 104 166 Z" fill="INK"/>
    <path d="M60 116 L178 104" fill="none" stroke="INK" stroke-width="18" stroke-linecap="butt"/>
''',
# 5. Calligraphic: broad-nib, thick stem, thin rising bar, entry and exit strokes
'calligraphique': '''
    <path d="M100 46 Q116 44 128 50 L134 52 L134 176 Q170 178 184 154 L192 162 Q176 196 132 196 L104 196 Z" fill="INK"/>
    <path d="M56 118 L178 100" fill="none" stroke="INK" stroke-width="13" stroke-linecap="butt"/>
''',
# 6. Constructed geometric: exact rectangles, foot as a perfect circular arc
'geometrique': '''
    <rect x="106" y="44" width="28" height="140" fill="INK"/>
    <rect x="64" y="98" width="124" height="28" fill="INK"/>
    <path d="M120 184 A62 62 0 0 0 182 122" fill="none" stroke="INK" stroke-width="28" stroke-linecap="round"/>
''',
}

TITLE = {'didone':'Didone','slab':'Égyptienne','grotesque':'Grotesque','humaniste':'Humaniste','calligraphique':'Calligraphique','geometrique':'Géométrique'}

def icon_svg(key, size, x, y):
    s = size/256.0
    body = DESIGNS[key].replace('INK', INK)
    return f'''<g transform="translate({x},{y}) scale({s})">
      <rect x="0" y="0" width="256" height="256" rx="56" fill="{BASE}"/>
      {body}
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

for key in DESIGNS:
    open(f'{key}.svg','w').write(page(key))
    subprocess.run(['magick','-background','white',f'{key}.svg',f'{key}.png'], check=True)
    print('wrote', key)
