# Projet_Assistante

Assistant desktop Python (Tkinter) pour automatiser la creation de videos courtes: lecture de scripts, voix IA, generation de clips, montage et suivi de production.

## Objectif

Accelerer un workflow de production de contenu video court avec un pipeline semi-automatique et une interface unique.

## Fonctionnalites

- Interface graphique pour piloter la generation.
- Gestion de progression via `progress.json`.
- Configuration centralisee via `config.json`.
- Pipeline en plusieurs etapes (script -> audio -> clips -> video finale).
- Option d'upload YouTube (si credentials disponibles).

## Structure actuelle

```text
main.py
config.json
progress.json
requirements.txt
.gitignore
.github/
```

Important: `main.py` importe des modules dans `src/` (`voice_generator`, `image_generator`, `video_ai_generator`, `video_editor`, `script_manager`, `youtube_uploader`).

Si ce dossier `src/` est absent, l'application ne peut pas demarrer.

## Prerequis

- Python 3.10+
- FFmpeg installe et disponible dans le PATH
- Cle API ElevenLabs
- Optionnel: credentials Google API pour upload YouTube

## Installation

```bash
python -m venv .venv
./.venv/Scripts/Activate.ps1
pip install -r requirements.txt
```

## Configuration

Remplir `config.json` avec les champs minimaux:

- `elevenlabs_api_key`
- `scripts_folder`
- `output_folder`
- `voice_id` (optionnel mais recommande)

Exemple:

```json
{
  "elevenlabs_api_key": "YOUR_API_KEY",
  "scripts_folder": "Scripts-Yakuza-Lycee",
  "output_folder": "output_videos",
  "voice_id": "pNInz6obpgDQGcFmaJgB"
}
```

## Lancement

```bash
python main.py
```

## Workflow conseille

1. Ouvrir l'application et verifier la configuration.
2. Sauvegarder la cle API.
3. Charger le script courant.
4. Lancer la creation video.
5. Verifier le resultat dans le dossier de sortie.
6. Mettre a jour la progression.

## Securite

- Ne jamais pousser de cle API reelle.
- Conserver credentials et tokens hors depot.
- Eviter de versionner les videos generees et fichiers temporaires.

## Probleme connus

- Dossier `src/` manquant dans cette version du depot.
- Dependance forte a FFmpeg et aux API externes.
- Les erreurs reseau/API interrompent le pipeline.

## Feuille de route

- Reintegrer `src/` complet.
- Ajouter des tests de disponibilite des services.
- Ajouter mode CLI.
- Ajouter gestion d'erreurs plus robuste et reprise automatique.
