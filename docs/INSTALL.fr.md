# Guide d'installation (débutant)

[English](INSTALL.md) | **Français**

Le plus simple est la démo en ligne (lien dans le README). Pour lancer l'app sur votre ordinateur :

## 1. Prérequis
| Outil | Version | Téléchargement |
|-------|---------|----------------|
| Python | 3.10 ou plus | https://www.python.org/downloads/ (Windows : cochez « Add Python to PATH ») |
| Node.js | 18 ou plus (inclut npm) | https://nodejs.org/ (version LTS) |

Vérifiez dans un terminal : `python --version` (ou `python3 --version`) et `npm --version`.

## 2. Récupérer le code
Sur GitHub, cliquez sur **Code > Download ZIP** puis décompressez, ou `git clone https://github.com/youssouf-saouli/cinesense.git`.

## 3. Tout démarrer
- **Windows :** double-cliquez sur `scripts\run.bat`. Deux fenêtres s'ouvrent (API et site) et le navigateur ouvre http://localhost:5173.
- **macOS / Linux :** ouvrez un terminal dans le dossier, lancez `chmod +x scripts/run.sh && scripts/run.sh`, puis ouvrez http://localhost:5173.

Le premier lancement prend 1 à 2 minutes (installation des dépendances). Les suivants sont rapides.

## 4. Utilisation
Tapez un pseudo (par exemple `demo`) en haut à droite et cliquez sur **Connexion**. Parcourez, notez, commentez. Le bouton EN/FR change la langue.

## Démarrage manuel (si les scripts échouent)
```bash
python -m venv .venv
# Windows : .venv\Scripts\activate    macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # Windows : copy .env.example .env
python backend/app.py                 # API sur http://localhost:5000
# nouveau terminal :
cd frontend && npm install && npm run dev
```

## Clés secrètes
Sur votre ordinateur, rien à faire : une clé aléatoire est créée à chaque démarrage, il faut donc se reconnecter après un redémarrage.

**Sur Vercel, rien à faire non plus.** La construction du site crée une nouvelle clé aléatoire à chaque déploiement (`buildCommand` dans `vercel.json`). Elle n'est jamais dans git et personne ne la voit. Après un nouveau déploiement, tout le monde se reconnecte.

Sur un autre hébergeur, définissez la variable d'environnement `JWT_SECRET_KEY` (32 caractères ou plus) : `python -c "import secrets; print(secrets.token_hex(32))"`. Celui qui connaît cette clé peut agir au nom de n'importe qui : ne l'écrivez jamais dans le code, un message ou une capture d'écran. Sans clé, l'API refuse de démarrer.

`ADMIN_KEY` est facultative (16 caractères ou plus, créée de la même façon). Avec elle, le propriétaire peut ouvrir `/movies/add`, taper la clé et ajouter des films. Sans elle, personne ne le peut.

## Dépannage
| Problème | Solution |
|----------|----------|
| `python` / `npm` n'est pas reconnu | Réinstallez en cochant « Add to PATH », puis ouvrez un nouveau terminal |
| `Port 5000 already in use` (AirPlay sur macOS) | Désactivez le récepteur AirPlay dans Réglages Système, ou arrêtez l'autre programme |
| `run.sh: permission denied` | `chmod +x scripts/run.sh` |
| Liste de films vide / erreur réseau | Vérifiez que la fenêtre de l'API tourne (http://localhost:5000/movies doit afficher du JSON) |
| `JWT_SECRET_KEY is missing…` | Lancez avec `python backend/app.py`, ou créez la clé (voir *Clés secrètes*) |
| Réinitialiser les données de démo | Arrêtez l'app, supprimez le dossier `backend/instance/`, relancez |
| PowerShell bloque les scripts | Utilisez `scripts\run.bat` (cmd) plutôt que d'activer le venv dans PowerShell |
