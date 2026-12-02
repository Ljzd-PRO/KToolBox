# Migration vers v1

KToolBox v1 introduit des changements incompatibles du serveur et de l'API de la bibliothèque.

## Mettre à niveau depuis v1.0.0 ou v1.1.0-beta.1

Utilisez la même méthode d’installation pour la mise à niveau, puis rouvrez le même répertoire de projet. Conservez `ktoolbox.toml`, `.env`, `prod.env` et `.ktoolbox/`. La mise à niveau seule n’exige ni de répéter la migration depuis v0 décrite ci-dessous, ni de convertir les téléchargements.

Depuis v1.0.0 : les heures de publication tiennent désormais compte du fuseau horaire de la plateforme. Pour réutiliser une arborescence Kemono existante, gardez ses modèles de nommage d’origine et définissez `KTOOLBOX_PUBLISHED_TIME__TARGET_TIMEZONE=UTC`. Si les dates utilisées dans une arborescence Pawchive existante changent, consultez l’aperçu de la conversion en suivant le [guide de nommage](naming.md) avant de déplacer des fichiers.

Depuis v1.1.0-beta.1 : conservez vos réglages de fuseau horaire et de nommage. Les fichiers temporaires encore disponibles sont traités automatiquement. L’exclusion des fichiers déjà signalés manquants est facultative et s’applique uniquement à la [synchronisation en ligne de commande](commands/guide.md).

## Parcours de migration recommandé

1. Sauvegardez l'ancienne configuration et les répertoires téléchargés.
2. Installez et démarrez la [WebUI](webui.md) dans le répertoire du projet existant.
3. Examinez chaque ancien réglage détecté dans l'assistant avant d'accepter une modification.
4. Prévisualisez la conversion des répertoires, puis lancez une petite synchronisation avant d'activer des programmes ou une archive complète.

La WebUI crée les sauvegardes, vérifie les conflits et sépare la migration de configuration de la conversion facultative des répertoires. Les tableaux détaillés ci-dessous restent utiles aux scripts et intégrations Python.

## Avant la mise à niveau

1. Sauvegardez votre fichier `.env` ou `prod.env`.
2. Terminez ou annulez tout téléchargement v0 en cours.
3. Testez la synchronisation limitée d'un créateur avec `--length=1` avant une synchronisation complète.

## Changements nécessaires

| Comportement v0 | Comportement v1 |
| --- | --- |
| Serveurs Kemono/Coomer | Pawchive uniquement |
| Python 3.8+ | Python 3.10-3.14 |
| `KTOOLBOX_API__SESSION_KEY` | `KTOOLBOX_DOWNLOADER__SESSION_KEY` |
| Serveurs d'API et de fichiers mélangés dans la configuration de l'API | Serveurs d'API et statique dans `api` ; serveur de fichiers dans `downloader` |
| Requête de détail d'une révision | Obtenir la liste des révisions, puis sélectionner par `revision_id` |
| Réponses enveloppées comme `.data.post` | Modèles typés `Post`, `Revision` et autres modèles Pydantic directement |
| Interface de commandes Python Fire | Arbre de commandes Cyclopts avec options à traits d'union et codes de sortie explicites |
| Un créateur par synchronisation | Nombre quelconque de cibles ou liste activée du projet |
| Uniquement `keywords_exclude` global | Règles `field-match` ordonnées, globales et propres à un créateur |

Les nouvelles valeurs par défaut sont :

```dotenv
KTOOLBOX_API__NETLOC=pawchive.pw
KTOOLBOX_API__STATICS_NETLOC=pawchive.pw
KTOOLBOX_API__PATH=/api/v1
KTOOLBOX_DOWNLOADER__FILES_NETLOC=file.pawchive.pw
KTOOLBOX_DOWNLOADER__FILE_PATH_PREFIX=/data
```

## Commandes CLI

Des alias masqués permettent temporairement aux automatisations existantes de continuer à fonctionner, mais chaque appel affiche un avertissement d'obsolescence :

| Commande v0 | Commande v1 |
| --- | --- |
| `download-post` | `download` |
| `sync-creator` | `sync` |
| `search-creator` | `creator search` |
| `search-creator-post` | `post search` |
| `get-post` | `post show` |
| `config-editor` | `config edit` |
| `example-env` | `config example` |

Les options s'affichent sous la forme `--creator-id`, sans les traits de soulignement du style Python. Les anciennes graphies avec traits de soulignement restent acceptées par les alias de compatibilité. L'aide s'affiche directement et ne nécessite plus de quitter un afficheur paginé.

Les échecs de la CLI utilisent désormais l'état du processus : `0` pour le succès, `1` pour un échec distant, de créateur ou de téléchargement, `2` pour un échec d'argument ou de configuration et `130` pour une interruption. Les données JSON et les tableaux utilisent stdout ; la progression et les journaux utilisent stderr.

## Paramètres du projet, créateurs et règles d'exclusion

`ktoolbox.toml` regroupe désormais le dossier de téléchargement par défaut, le format de nommage, les plans de synchronisation automatique, la liste réutilisable des créateurs et les règles d'exclusion structurées. En son absence, la CLI peut démarrer avec les valeurs intégrées ; WebUI crée un fichier de projet minimal après un avertissement.

```toml
schema_version = 5
default_output = "downloads"

[naming]
sequential_filename = true

[[creators]]
service = "fanbox"
creator_id = "123"
alias = "studio-a"
enabled = true
```

Les chemins de sortie relatifs sont résolus depuis le dossier du projet. Consultez le [format de nommage](naming.md) avant de déplacer les téléchargements existants et ne configurez la [synchronisation automatique](automatic-sync.md) qu'après avoir vérifié la liste et le dossier de sortie.

Déplacez les valeurs non vides de `KTOOLBOX_JOB__KEYWORDS_EXCLUDE` vers une condition de titre `field-match` globale. L'ancien réglage reste actif comme règle implicite et affiche un avertissement, mais KToolBox ne réécrit pas les fichiers locaux. Consultez le [guide de configuration](configuration/guide.md#post-blockers).

`KTOOLBOX_JOB__CREATOR_CONCURRENCY` vaut `4` par défaut et limite les producteurs de créateurs. Le réglage existant `KTOOLBOX_JOB__COUNT` continue de limiter les travailleurs de fichiers.

## Migrer avec la WebUI

La version 1 ajoute un nouveau panneau HeroUI ; elle ne migre ni ne réutilise l'ancienne branche expérimentale `webui`. Installez `ktoolbox[webui]` et sélectionnez un répertoire de projet. Un fichier `ktoolbox.toml` absent est créé automatiquement après un avertissement. Sans compte configuré, chaque démarrage affiche le nom `admin` et un nouveau mot de passe aléatoire ; configurez un compte unique pour conserver des identifiants stables.

```bash
ktoolbox webui hash-password
ktoolbox webui /path/to/project --host 127.0.0.1
```

`.env` et `prod.env` sont maintenant des fichiers locaux ignorés plutôt que des exemples suivis par le contrôle de version. Conservez-y les identifiants et les sessions du téléchargeur, utilisez `example.env` comme modèle public et vérifiez tout ancien fichier dotenv suivi avant la mise à niveau. La WebUI crée `.ktoolbox/webui.sqlite3` et un verrou de projet ; aucun des deux ne modifie les formats de sortie des téléchargements de la CLI.

Les modèles de nommage et la sortie par défaut appartiennent désormais au Schema v5 ; les anciens emplacements servent uniquement à la conversion. Si la WebUI détecte d’anciennes clés, le démarrage se limite à un avertissement. Après connexion, l’utilisateur examine les différences champ par champ et confirme explicitement la migration atomique avec sauvegarde avant toute modification. L’analyse des répertoires reste une étape séparée et explicite. Consultez le [guide du nommage](naming.md).

Consultez le [guide de la WebUI](webui.md) pour les risques du déploiement HTTP et le fonctionnement des tâches persistantes.

## API de la bibliothèque

Les anciens `BaseAPI`, invocateurs de classe, fonctions `get_*` au niveau du module, `APIRet` et enveloppes de réponse Kemono ont été supprimés sans alias de compatibilité. Utilisez une instance du client asynchrone :

```python
import asyncio

from ktoolbox.api import PawchiveClient


async def main() -> None:
    async with PawchiveClient() as client:
        profile = await client.get_creator_profile("fanbox", "6570768")
        posts = await client.list_creator_posts(profile.service, profile.id, offset=0)
        print(profile.name, len(posts))


asyncio.run(main())
```

Les appels réussis renvoient des modèles Pydantic v2. Les échecs déclenchent des sous-classes typées de `PawchiveError` ; consultez la [documentation de l'API](api.md).
