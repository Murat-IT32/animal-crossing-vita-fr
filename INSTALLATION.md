# Installer Animal Crossing Vita FR 1.0

## Avant de commencer

Prépare une PS Vita configurée pour les applications homebrew avec VitaShell et la mémoire étendue requise par le [portage d’origine](https://github.com/Brendonm17/ACGC-Vita-Port/releases). Sur ton ordinateur, installe [Python 3.9 ou supérieur](https://www.python.org/downloads/) et garde au moins 1,5 Go libres à côté de ton ISO.

Utilise une copie personnelle **USA GAFE01** au format ISO brut. La version européenne et les formats RVZ, GCZ et CISO ne peuvent pas servir d’entrée au kit. Garde une copie de tes sauvegardes avant de remplacer ton installation.

## 1. Préparer l’ISO française

1. Récupère `Animal_Crossing_Vita_FR_1.0.zip` et `ACGC_Vita_0.5.0_FR.vpk` dans les fichiers de la version 1.0.
2. Extrais tout le ZIP dans un même dossier. Laisse les fichiers de données à côté de `patch.py`.
3. Sous Windows, glisse ton ISO sur `Installer.bat`. Tu peux aussi double-cliquer sur ce fichier pour choisir l’ISO.
4. Sous macOS ou Linux, ouvre un terminal dans le dossier extrait et lance `python3 patch.py "/chemin/Animal Crossing (USA).iso"`.
5. Attends la confirmation de vérification. Le fichier `Animal_Crossing_FR_1.0.iso` apparaît à côté de l’original, qui reste intact. Si le jeu est déjà à jour, le programme le signale sans créer de copie.

## 2. Transférer et installer sur la Vita

1. Dans VitaShell, lance une connexion USB ou FTP avec SELECT selon ta configuration.
2. Copie le VPK dans `ux0:download/` et l’ISO française dans `ux0:data/AnimalCrossing/rom/`. Crée les dossiers manquants.
3. Si une ancienne ISO est présente, déplace-la hors du dossier de jeu pour éviter qu’elle soit chargée. Ne supprime pas tes sauvegardes.
4. Termine le transfert. Dans VitaShell, ouvre le VPK et confirme son installation.
5. Lance Animal Crossing depuis le LiveArea. Vérifie que le menu affiche **Jouer** et que les dialogues sont en français. Tu peux reprendre ta partie existante.

## En cas de problème

- **Python introuvable** — sous Windows, active l’ajout de Python au PATH lors de l’installation, puis rouvre le dossier.
- **Version non reconnue** — repars de l’ISO USA GAFE01 originale non modifiée.
- **Le menu est français mais les dialogues sont anglais** — vérifie l’ISO chargée. Un chemin personnalisé `rom_path` dans `ux0:data/AnimalCrossing/settings.ini` peut pointer vers une ancienne copie.
- **Une expression d’habitant reste en anglais** — certaines expressions sont conservées dans les anciennes sauvegardes.
