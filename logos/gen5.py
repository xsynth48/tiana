import subprocess

BASE = '#101319'
INK = '#f6f3ea'

DESIGNS = {
# 1. Didone: high thick/thin contrast, hairline bar, droplet terminal on the foot
'didone': '''
    <rect x="96" y="44" width="44" height="7" fill="INK"/>
    <path d="M107 51 C106 100 106 140 108 178 H126 C128 140 128 100 127 51 Z" fill="INK"/>
    <rect x="62" y="107" width="120" height="7" fill="INK"/>
    <rect x="104" y="178" width="34" height="7" fill="INK"/>
    <rect x="126" y="170" width="44" height="7" fill="INK"/>
    <circle cx="172" cy="174" r="7" fill="INK"/>
''',
# 2. Slab serif: heavy rectangular serifs on the bar ends and the foot
'slab': '''
    <rect x="105" y="44" width="28" height="138" fill="INK"/>
    <rect x="72" y="100" width="110" height="26" fill="INK"/>
    <rect x="64" y="92" width="14" height="42" fill="INK"/>
    <rect x="176" y="92" width="14" height="42" fill="INK"/>
    <rect x="88" y="182" width="96" height="15" fill="INK"/>
''',
# 3. Grotesque: monolinear, no serifs, slightly flared bar, short straight foot
'grotesque': '''
    <rect x="106" y="44" width="26" height="150" fill="INK"/>
    <rect x="106" y="168" width="58" height="26" fill="INK"/>
    <path d="M64 104 L176 99 L176 119 L64 124 Z" fill="INK"/>
''',
# 4. Humanist: angled stem top, soft contrast, open curved foot
'humaniste': '''
    <path d="M104 58 L128 46 L128 164 Q128 188 150 188 Q166 188 174 176 L186 188 Q174 200 148 200 Q104 200 104 162 Z" fill="INK"/>
    <path d="M62 114 L176 106" fill="none" stroke="INK" stroke-width="17" stroke-linecap="butt"/>
''',
# 5. Calligraphic: broad-nib, thick stem with entry wedge, thin rising bar, exit swash
'calligraphique': '''
    <path d="M96 54 Q110 44 130 48 L136 50 L136 170 Q166 172 180 148 L190 157 Q176 190 132 192 L104 192 Z" fill="INK"/>
    <path d="M58 118 L176 101" fill="none" stroke="INK" stroke-width="11" stroke-linecap="butt"/>
''',
# 6. Constructed geometric: exact rectangles, foot as a perfect circular arc
'geometrique': '''
    <rect x="106" y="44" width="28" height="122" fill="INK"/>
    <rect x="64" y="99" width="124" height="28" fill="INK"/>
    <path d="M120 166 A34 34 0 0 0 154 200" fill="none" stroke="INK" stroke-width="28" stroke-linecap="butt"/>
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
