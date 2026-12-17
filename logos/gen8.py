import subprocess

BASE = '#101319'
INK = '#f6f3ea'

DESIGNS = {
# 1. Didone: hairline bar and foot, thick stem, droplet terminal
'didone': '''
    <rect x="98" y="52" width="40" height="6" fill="INK"/>
    <path d="M108 58 C107 106 107 152 109 184 H127 C129 152 129 106 128 58 Z" fill="INK"/>
    <rect x="74" y="100" width="92" height="6" fill="INK"/>
    <rect x="104" y="192" width="30" height="6" fill="INK"/>
    <rect x="126" y="186" width="38" height="6" fill="INK"/>
    <circle cx="168" cy="189" r="8" fill="INK"/>
''',
# 2. Slab serif: rectangular serifs on the bar ends, flat wide foot
'slab': '''
    <rect x="104" y="52" width="30" height="134" fill="INK"/>
    <rect x="76" y="88" width="88" height="24" fill="INK"/>
    <rect x="68" y="80" width="14" height="40" fill="INK"/>
    <rect x="158" y="80" width="14" height="40" fill="INK"/>
    <rect x="96" y="184" width="80" height="20" fill="INK"/>
''',
# 3. Grotesque: monolinear, flared bar, straight foot with flat cut
'grotesque': '''
    <rect x="105" y="52" width="28" height="130" fill="INK"/>
    <rect x="105" y="178" width="64" height="26" fill="INK"/>
    <path d="M78 100 L164 94 L164 116 L78 122 Z" fill="INK"/>
''',
# 4. Humanist: angled top, soft contrast, open curved foot
'humaniste': '''
    <path d="M105 66 L129 52 L129 164 Q129 186 150 186 Q165 186 173 173 L186 183 Q173 200 148 200 Q105 200 105 160 Z" fill="INK"/>
    <path d="M74 108 L164 100" fill="none" stroke="INK" stroke-width="18" stroke-linecap="butt"/>
''',
# 5. Calligraphic: broad nib, angled cuts, thin rising bar, exit swash
'calligraphique': '''
    <path d="M102 64 L136 50 L136 176 Q160 178 172 158 L185 167 Q168 196 130 196 L102 190 Z" fill="INK"/>
    <path d="M70 116 Q118 104 160 95 L162 104 Q120 113 72 124 Z" fill="INK"/>
''',
# 6. Geometric: exact rectangles, foot closed by a perfect quarter circle
'geometrique': '''
    <rect x="104" y="52" width="28" height="126" fill="INK"/>
    <rect x="76" y="92" width="88" height="26" fill="INK"/>
    <path d="M104 178 H150 A26 26 0 0 1 176 204 H104 Z" fill="INK"/>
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
