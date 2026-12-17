import subprocess

BASE = '#101319'
INK = '#f6f3ea'

DESIGNS = {
# 1. Didone: high contrast, hairline bar, curved hairline foot with droplet terminal
'didone': '''
    <rect x="97" y="44" width="42" height="6" fill="INK"/>
    <path d="M108 50 C107 104 107 148 109 180 H127 C129 148 129 104 128 50 Z" fill="INK"/>
    <rect x="66" y="106" width="106" height="6" fill="INK"/>
    <path d="M127 168 H158 Q176 168 176 184 Q176 199 160 199 H109 V193 H158 Q170 193 170 184 Q170 174 158 174 H127 Z" fill="INK"/>
''',
# 2. Slab serif: heavy rectangular serifs on the bar ends and a wide flat foot
'slab': '''
    <rect x="104" y="44" width="30" height="140" fill="INK"/>
    <rect x="74" y="98" width="90" height="26" fill="INK"/>
    <rect x="66" y="90" width="14" height="42" fill="INK"/>
    <rect x="158" y="90" width="14" height="42" fill="INK"/>
    <rect x="92" y="184" width="92" height="14" fill="INK"/>
''',
# 3. Grotesque: monolinear, flared bar, foot turning right with a flat cut
'grotesque': '''
    <rect x="105" y="44" width="28" height="140" fill="INK"/>
    <path d="M105 168 H166 V196 H105 Z" fill="INK"/>
    <path d="M68 98 L172 94 L172 116 L68 120 Z" fill="INK"/>
''',
# 4. Humanist: angled stem top, soft contrast, open curved foot
'humaniste': '''
    <path d="M105 58 L129 46 L129 160 Q129 182 150 182 Q164 182 172 170 L184 180 Q172 196 148 196 Q105 196 105 158 Z" fill="INK"/>
    <path d="M64 112 L172 104" fill="none" stroke="INK" stroke-width="18" stroke-linecap="butt"/>
''',
# 5. Calligraphic: broad nib, entry wedge at the top, thin rising bar, exit swash
'calligraphique': '''
    <path d="M94 56 Q108 44 132 48 L138 50 L138 166 Q168 168 182 146 L192 154 Q178 190 134 194 L106 194 Z" fill="INK"/>
    <path d="M58 118 L174 100" fill="none" stroke="INK" stroke-width="11" stroke-linecap="butt"/>
''',
# 6. Geometric: exact rectangles, foot as a perfect quarter circle
'geometrique': '''
    <rect x="104" y="44" width="28" height="124" fill="INK"/>
    <rect x="68" y="96" width="100" height="28" fill="INK"/>
    <path d="M118 168 A28 28 0 0 0 146 196" fill="none" stroke="INK" stroke-width="28" stroke-linecap="butt"/>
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
