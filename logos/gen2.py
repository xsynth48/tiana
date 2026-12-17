import subprocess

DESIGNS = {}

DESIGNS['minuscule'] = dict(
    base='#101319',
    body='''
    <path d="M112 46 L112 164 Q112 200 148 200 Q170 200 178 182" fill="none" stroke="#f6f3ea" stroke-width="30" stroke-linecap="round"/>
    <path d="M62 110 L178 110" fill="none" stroke="#f6f3ea" stroke-width="24" stroke-linecap="round"/>
    ''',
    desc="Lettre t dessinée à la main, pied courbe et barre fine : du caractère, pas de la géométrie.")

DESIGNS['union'] = dict(
    base='#12151b',
    body='''
    <circle cx="92" cy="104" r="54" fill="#f2b544"/>
    <circle cx="164" cy="104" r="54" fill="#f2b544"/>
    <circle cx="128" cy="162" r="54" fill="#f2b544"/>
    ''',
    desc="Trois disques fondus en une seule forme pleine : le rassemblement, sans détail.")

DESIGNS['gamme'] = dict(
    base='#f7f7f5',
    body='''
    <rect x="58" y="156" width="32" height="40" rx="6" fill="#14181f"/>
    <rect x="102" y="130" width="32" height="66" rx="6" fill="#14181f"/>
    <rect x="146" y="100" width="32" height="96" rx="6" fill="#14181f"/>
    <rect x="190" y="66" width="32" height="130" rx="6" fill="#14181f"/>
    ''',
    desc="Quatre barres de hauteurs croissantes : une gradation de formes, aucun effet.")

DESIGNS['aimant'] = dict(
    base='#0f1116',
    body='''
    <path d="M78 74 L78 148 A50 50 0 0 0 178 148 L178 74" fill="none" stroke="#e8402a" stroke-width="42"/>
    <rect x="57" y="50" width="42" height="26" fill="#f5f5f5"/>
    <rect x="157" y="50" width="42" height="26" fill="#f5f5f5"/>
    ''',
    desc="Aimant en fer à cheval, pôles blancs : inattendu, mais lisible même à 16 px.")

DESIGNS['contraste'] = dict(
    base='#0a0a0a',
    body='''
    <circle cx="128" cy="118" r="90" fill="#ffd60a"/>
    <path d="M0 148 H256 V200 A56 56 0 0 1 200 256 H56 A56 56 0 0 1 0 200 Z" fill="#0a0a0a"/>
    ''',
    desc="Deux couleurs brutes, jaune sur noir, un demi-disque barré : le plus visible de loin.")

DESIGNS['corne'] = dict(
    base='#f0ede6',
    body='''
    <rect x="40" y="40" width="176" height="176" rx="34" fill="#14171d"/>
    <path d="M216 146 L216 216 L146 216 Z" fill="#e8663d"/>
    ''',
    desc="Le carré arrondi joue avec lui-même : un coin corné, comme une page pliée.")

TITLE = {'minuscule':'Minuscule','union':'Union','gamme':'Gamme','aimant':'Aimant','contraste':'Contraste','corne':'Corne'}

def icon_svg(key, size, x, y):
    g = DESIGNS[key]; s = size/256.0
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

for key in DESIGNS:
    open(f'{key}.svg','w').write(page(key))
    subprocess.run(['magick','-background','white',f'{key}.svg',f'{key}.png'], check=True)
    print('wrote', key)
