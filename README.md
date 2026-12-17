# Tiana AI

ChatGPT, Claude, Gemini, Grok, DeepSeek, WhatsApp et Telegram dans une seule fenêtre Windows.

Tiana AI est une coquille Electron : chaque service s'ouvre dans sa propre session
persistante (partition séparée), donc on se connecte une fois et on reste
connecté. Pas de clé API, pas de compte intermédiaire, aucune donnée ne transite
ailleurs que vers le site officiel du service.

## Fonctionnalités

- Barre latérale en deux groupes (IA / Messagerie), une vue par service
- Session isolée et persistante par service (`persist:chatgpt`, `persist:claude`, …)
- User-agent Chrome standard pour éviter les blocages d'intégration
- Liens externes ouverts dans le navigateur par défaut ; fenêtres de connexion
  (Google, Apple, Microsoft) gardées dans l'app
- Téléchargements enregistrés dans le dossier Téléchargements
- Raccourcis : `Ctrl+1..7`, `Ctrl+Tab`, `Ctrl+Maj+Tab`, `Ctrl+R`, `Ctrl+D`
- Icône de tray (fermer la fenêtre laisse l'app dans la zone de notification)
- Dernier onglet mémorisé, thème clair/sombre mémorisé

## Développement

```bash
npm install
npm start          # lance l'app (Electron)
```

## Build Windows (depuis Linux ou macOS)

```bash
bash build-win.sh  # produit dist/Tiana-AI-1.0.3-win64.zip
```

Le script télécharge le runtime Electron win32-x64, copie `app/` dans
`resources/app`, renomme `electron.exe` en `Tiana.exe`, applique l'icône et les
métadonnées de version au PE (resedit, sans wine), puis zippe le dossier.

## Vérifications déjà passées

- Les sept onglets chargent les vrais sites (titres relevés dans les captures)
- Session : cookie + `localStorage` écrits dans `persist:chatgpt`, app fermée,
  relancée, valeurs relues (`test/persist.js`)
- `Tiana.exe` : PE32+ x86-64 GUI valide, ressources et icône présentes
- Une seule entrée dans la barre des tâches : pas d'AppUserModelID custom,
  l'identité Windows reste celle du chemin de l'exe (voir app/main.js)

## Licence

MIT
