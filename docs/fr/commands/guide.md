# Guide des commandes

!!! tip "WebUI recommandée"
    Pour les téléchargements et synchronisations ordinaires, commencez par la [WebUI](../webui.md). Utilisez la ligne de commande pour les scripts, l'automatisation Shell ou un parcours exclusivement en terminal.

KToolBox utilise des commandes Cyclopts avec des options conventionnelles à traits d'union et l'aide Rich. L'aide est affichée directement et n'ouvre jamais d'afficheur paginé.

```bash
ktoolbox --help
ktoolbox sync --help
```

![Aperçu des commandes KToolBox](../../assets/cli-overview.png)

Les options globales peuvent précéder ou suivre une commande :

```bash
ktoolbox --config ./ktoolbox.toml --plain sync
ktoolbox creator list --json --config ./ktoolbox.toml
```

Utilisez `--verbose` pour les journaux de diagnostic, `--quiet` pour masquer la progression et les journaux ordinaires, `--plain` pour une progression stable ligne par ligne et `--no-color` pour conserver la disposition interactive sans couleurs ANSI.

## Télécharger une publication

Transmettez l'URL d'une page Pawchive ou les trois valeurs d'identification :

```bash
ktoolbox download https://pawchive.pw/fanbox/user/6570768/post/1836570

ktoolbox download \
  --service fanbox \
  --creator-id 6570768 \
  --post-id 1836570
```

Sans `--output`, KToolBox utilise l’emplacement de téléchargement par défaut du projet. Ajoutez `--output` uniquement pour cette exécution ; les chemins absolus hors du projet sont acceptés.

Utilisez `--revision-id` pour sélectionner une révision. KToolBox récupère la liste des révisions et recherche cet ID, car Pawchive ne possède aucun point d'accès aux détails d'une seule révision. Définissez `KTOOLBOX_JOB__INCLUDE_REVISIONS=True` pour inclure toutes les révisions lors du téléchargement de la publication actuelle.

Relancez la même commande après une interruption. Les téléchargements ordinaires ignorent les fichiers complets et reprennent les fichiers partiels compatibles grâce aux requêtes HTTP Range. Les [fichiers temporaires de Pawchive](../about-pawchive.md) sont téléchargés de nouveau depuis le début si le lien est toujours utilisable. La commande explicite `download` n’applique pas les règles d’exclusion de la synchronisation.

## Synchroniser les créateurs

`sync` accepte un nombre quelconque d'URL de créateur, d'identités `service:id` ou d'alias enregistrés dans la liste du projet :

```bash
# Une synchronisation limitée d'un créateur.
ktoolbox sync fanbox:123 --length 1

# Plusieurs créateurs partagent un même pool de téléchargement simultané.
ktoolbox sync fanbox:123 patreon:456 studio-c --length 10
```

Omettre `--length` parcourt toutes les pages disponibles. À la frontière de la CLI, `--offset` est un index de publication ; KToolBox le convertit en décalages de pages Pawchive de 50 éléments.

```bash
ktoolbox sync fanbox:123 --offset 10 --length 5
ktoolbox sync fanbox:123 --start-time 2025-01-01 --end-time 2025-03-01
```

Chaque créateur est stocké sous la forme `Creator name [service-creator_id]`. Au plus `job.creator_concurrency` producteurs de créateurs s'exécutent simultanément. Leurs files limitées alimentent un planificateur équitable en tourniquet, tandis que `job.count` contrôle le nombre de transferts de fichiers simultanés. Les téléchargements commencent dès que les premières tâches existent, sans attendre tous les créateurs.

L'échec d'un créateur n'efface pas le travail terminé pour les autres. Les créateurs en échec conservent leur index précédent et la commande finale se termine avec l'état `1` après avoir affiché un résumé.

En cas d’échec, le bilan distingue les réponses HTTP 404 des téléchargements ordinaires, les échecs pouvant être retentés et les autres échecs. Le journal indique l’identifiant de la publication et le chemin du fichier. La synchronisation en ligne de commande mémorise dans le projet les réponses 404 obtenues directement auprès du serveur de fichiers, même sans `--skip-missing`, mais revérifie ces fichiers par défaut. Lancez `ktoolbox sync fanbox:123 --skip-missing` pour ignorer les fichiers signalés manquants dans les sept derniers jours. Les fichiers ignorés sont comptés à part et ne provoquent pas d’échec ; une réponse 404 reçue pendant l’exécution en cours donne toujours le code de sortie `1`. Omettez l’option pour revérifier immédiatement. Les échecs de fichiers temporaires et les réponses 404 du proxy inverse de téléchargement configuré ou obtenues après une redirection ne sont pas mémorisés.

## Gérer une liste de créateurs

```bash
ktoolbox creator add fanbox:123 --alias studio-a
ktoolbox creator add https://pawchive.pw/patreon/user/456 --alias studio-b
ktoolbox creator disable studio-b
ktoolbox creator list
ktoolbox creator enable studio-b
ktoolbox creator remove studio-b
```

Exécutez `ktoolbox sync` sans cible pour synchroniser toutes les entrées activées de la liste. Un créateur désactivé explicitement nommé est tout de même exécuté. Les identités `service:id` sont uniques, les alias sont facultatifs et uniques, et les écritures de configuration conservent les commentaires.

## Exclure les publications qui ne sont pas des œuvres

Définissez des règles ordonnées sur les champs dans `ktoolbox.toml`. Elles peuvent s'appliquer globalement ou seulement à certains créateurs `service:id`, et examiner les titres, le contenu, les étiquettes, les noms de fichiers, les ID et les chemins de listes imbriquées. La première règle correspondante exclut la publication avant la création des détails, révisions, métadonnées, répertoires ou tâches de téléchargement.

Consultez le [guide de configuration](../configuration/guide.md#post-blockers) pour des exemples complets. `KTOOLBOX_JOB__KEYWORDS_EXCLUDE` demeure une ancienne règle globale sur les titres réservée à la migration.

## Examiner les données publiques

```bash
ktoolbox creator search --name example --service fanbox
ktoolbox post search --creator-id 6570768 --service fanbox --query preview --offset 0
ktoolbox post show fanbox 6570768 1836570
```

Les commandes de requête utilisent par défaut des tableaux Rich compacts. Ajoutez `--json` pour obtenir des données lisibles par une machine sur stdout ; les journaux et la progression restent sur stderr. `--dump path.json` écrit également les modèles validés dans un fichier.

## Utilitaires de configuration

```bash
ktoolbox config path
ktoolbox config validate
ktoolbox config example
ktoolbox config edit
ktoolbox site-version
```

L'éditeur nécessite la dépendance facultative `urwid`. Il modifie les réglages dotenv et le document de projet contenant la liste et les règles, puis les valide avant l'enregistrement.

## Exécuter le panneau de projet facultatif

Après avoir installé `ktoolbox[webui]`, liez le panneau à un répertoire de projet. Vous pouvez configurer un compte ou utiliser le nom `admin` et le mot de passe aléatoire affichés dans le terminal pour cette exécution. Un fichier `ktoolbox.toml` absent est créé automatiquement après un avertissement :

```bash
ktoolbox webui . --host 127.0.0.1
```

Le panneau présente les mêmes processus de téléchargement, synchronisation, liste, règles d'exclusion, requête et configuration comme actions gérées du projet, avec une progression et des commandes de tâches persistantes. Consultez le [guide de la WebUI](../webui.md) avant d'écouter sur une interface réseau.

## État de sortie

| Code | Signification |
| --- | --- |
| `0` | La commande s'est terminée correctement. |
| `1` | Une opération distante, un créateur ou un téléchargement a échoué ; les fichiers partiels sont conservés. |
| `2` | Les arguments ou la configuration sont incorrects. |
| `130` | L'utilisateur a interrompu la commande. |

Les échecs attendus sont affichés sans trace d'appels Python.
