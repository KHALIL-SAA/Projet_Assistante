# Assistant de Creation de Videos Courtes

Application Python avec interface Tkinter pour automatiser une chaine de creation de videos courtes (generation audio, generation de clips IA, assemblage video, suivi de progression).

## 1. Objectif

Le projet vise a industrialiser une production de contenu court en automatisant:

- la lecture de scripts texte,
- la generation de voix via ElevenLabs,
- la generation de clips video IA,
- l'assemblage final en MP4,
- le suivi de progression de la serie.

## 2. Fonctionnalites principales

- Interface graphique desktop avec journal d'execution.
- Gestion de progression (`progress.json`) pour reprendre la serie.
- Configuration centralisee (`config.json`).
- Pipeline en 5 etapes depuis un script jusqu'a une video finale.
- Option d'upload YouTube (si credentials disponibles).

## 3. Structure actuelle

Le depot actuel contient:

```text
Projet_Assistante/
|- main.py
|- config.json
|- progress.json
|- requirements.txt
|- README.md
|- .gitignore
`- .github/
```

Important: `main.py` importe des modules sous `src/` (`voice_generator`, `script_manager`, `video_editor`, etc.). Si ce dossier n'est pas present localement, l'application ne pourra pas se lancer tant qu'il n'est pas ajoute.

## 4. Prerequis

- Python 3.10+
- FFmpeg installe et accessible depuis le PATH
- Cle API ElevenLabs
- Optionnel: credentials Google pour upload YouTube

## 5. Installation

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 6. Configuration

Editer `config.json` et renseigner au minimum:

- `elevenlabs_api_key`
- `scripts_folder`
- `output_folder`

Exemple minimal:

```json
{
  "elevenlabs_api_key": "YOUR_KEY",
  "scripts_folder": "Scripts-Yakuza-Lycee",
  "output_folder": "output_videos",
  "voice_id": "pNInz6obpgDQGcFmaJgB"
}
```

## 7. Utilisation

Lancer l'interface:

```bash
python main.py
```

Workflow recommande:

1. Renseigner et sauvegarder la configuration API.
2. Verifier le script courant.
3. Lancer la creation de video.
4. Verifier la sortie dans le dossier de sortie configure.
5. Mettre a jour la progression.

## 8. Probleme connus

- Si `src/` est absent: erreur d'import immediate.
- Si FFmpeg est absent: echec de traitement audio/video.
- Si la cle API est invalide: echec de generation de voix.

## 9. Securite GitHub

- Aucune cle API ne doit etre versionnee.
- Garder `config.json` hors Git (deja dans `.gitignore`).
- Ne jamais pousser `credentials.json`, tokens, ou dossiers de sortie.

## 10. Roadmap technique

- Reintegrer proprement le dossier `src/` manquant.
- Ajouter des tests minimaux (imports + validation config).
- Ajouter un mode CLI sans interface graphique.
- Ajouter un export des logs en fichier.
