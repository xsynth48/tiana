import subprocess

BASE = '#101319'
INK = '#f6f3ea'

DESIGNS = {
 'epais': '''
    <path d="M118 40 L118 158 Q118 200 152 200" fill="none" stroke="INK" stroke-width="44" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M56 108 L188 108" fill="none" stroke="INK" stroke-width="38" stroke-linecap="round"/>
 ''',
 'plume': '''
    <path d="M120 42 L120 150 Q120 196 158 196 Q176 196 184 178" fill="none" stroke="INK" stroke-width="32" stroke-linecap="round"/>
    <path d="M56 130 L190 92" fill="none" stroke="INK" stroke-width="24" stroke-linecap="round"/>
 ''',
 'boucle': '''
    <path d="M108 44 L108 148 A42 42 0 1 0 150 190" fill="none" stroke="INK" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M58 110 L178 110" fill="none" stroke="INK" stroke-width="24" stroke-linecap="round"/>
 ''',
 'droite': '''
    <path d="M114 44 L114 164 Q114 196 146 196 L180 196" fill="none" stroke="INK" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M64 110 L180 110" fill="none" stroke="INK" stroke-width="28" stroke-linecap="round"/>
 ''',
 'feutre': '''
    <path d="M112 46 C110 84 115 132 111 166 C108 190 130 202 150 198 C166 195 176 186 180 174" fill="none" stroke="INK" stroke-width="36" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M60 112 C82 106 126 116 182 106" fill="none" stroke="INK" stroke-width="26" stroke-linecap="round"/>
 ''',
 'haute': '''
    <path d="M114 34 L114 160 Q114 198 148 198 Q170 198 178 182" fill="none" stroke="INK" stroke-width="30" stroke-linecap="round"/>
    <path d="M58 74 L180 74" fill="none" stroke="INK" stroke-width="24" stroke-linecap="round"/>
 '''
}

TITLE = {'epais':'Épais','plume':'Plume','boucle':'Boucle','droite':'Droite','feutre':'Feutre','haute':'Haute'}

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
    open(f't-{key}.svg','w').write(page(key))
    subprocess.run(['magick','-background','white',f't-{key}.svg',f't-{key}.png'], check=True)
    print('wrote', key)
