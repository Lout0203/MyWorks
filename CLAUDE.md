# CLAUDE.md — MyWorks / UEFN MCP

Ce repo travaille avec le **MCP natif UEFN** (Unreal Editor for Fortnite) qui écoute sur `http://localhost:8000/mcp`.

## Ta mission

Piloter UEFN via ce MCP : édition Verse, placement d'actors, manipulation de devices Fortnite Creative, édition d'assets (materials, meshes, textures), etc. Toute la doc de référence est dans `uefn-mcp/`.

## Ce que tu DOIS savoir avant tout appel

Ce MCP a une architecture **dispatcher** : il n'expose que 3 méta-tools au niveau MCP (`list_toolsets`, `describe_toolset`, `call_tool`) et cache 381 vrais tools UEFN derrière `call_tool`.

**Toujours** :
1. `list_toolsets` pour voir les 29 toolsets disponibles
2. `describe_toolset {toolset_name}` pour découvrir les tools d'un toolset avant de l'utiliser
3. `call_tool {toolset_name, tool_name, arguments}` pour appeler un tool réel

Le handshake MCP nécessite `Mcp-Session-Id` (renvoyé par `initialize`) sur toutes les requêtes suivantes. Détails dans `uefn-mcp/README.md`.

## Le client Python prêt à l'emploi

`uefn-mcp/client.py` est un client complet qui gère le handshake, la session, et expose des helpers. Utilise-le via Bash — pas besoin de recoder le protocole :

```bash
# lister les toolsets
python uefn-mcp/client.py list

# decrire un toolset
python uefn-mcp/client.py describe ValkyrieToolset.VerseToolset

# appeler un tool (arguments en JSON)
python uefn-mcp/client.py call ValkyrieToolset.DeviceToolset SpawnDevice '{"deviceClass":"..."}'

# mode REPL interactif
python uefn-mcp/client.py repl
```

Le client est **idempotent** : chaque commande fait son propre handshake. Pas d'état à gérer.

## Fichiers du repo

- `CLAUDE.md` — ce fichier (auto-chargé)
- `uefn-mcp/README.md` — architecture, handshake, capabilities
- `uefn-mcp/catalog.md` — les 29 toolsets et leurs 381 tools, groupés par domaine
- `uefn-mcp/example-schemas.md` — exemple complet des schémas d'un toolset
- `uefn-mcp/client.py` — client Python (dependance : `requests`)
- `uefn-mcp/probe.ps1` — script PowerShell pour re-sonder le MCP et dumper tous les schémas

## Workflow type pour une tâche UEFN

1. Lis `uefn-mcp/catalog.md` pour identifier le(s) toolset(s) pertinent(s) pour la tâche.
2. `python uefn-mcp/client.py describe <toolset>` pour voir les tools et schémas exacts.
3. Construis l'appel `call_tool` avec les arguments qui matchent le `inputSchema`.
4. `python uefn-mcp/client.py call <toolset> <tool> '<json_args>'` pour l'exécuter.
5. Lis la réponse : le vrai résultat est dans `content[0].text` (souvent du JSON sérialisé à re-parser).

## Domaines et toolsets clés (rappel rapide)

- **UEFN Fortnite (Valkyrie)** — `VerseToolset` (10), `DeviceToolset` (9), `EntityToolset` (13), `SessionToolset` (8), `ValkyriePythonToolset` (2)
- **Level / Scene** — `SceneTools` (25), `ActorTools` (17), `ObjectTools` (6)
- **Éditeur Unreal** — `EditorAppToolset` (37), `LogsToolset` (4)
- **Assets** — `AssetTools` (17), `MaterialTools` (25), `StaticMeshTools` (16), `SkeletalMeshTools` (22), `TextureTools` (4)
- **UI** — `UMGToolSet` (21), `MVVMToolset` (15), `WidgetAnimationToolset` (10), `VerseFieldsToolset` (6)
- **VFX** — `NiagaraToolset_System` (46), `NiagaraToolset_Component` (4)

## Gotchas connus

- **`ObjectTools.list_properties` est obligatoire** avant tout `get_properties`/`set_properties` sur un widget UMG : les noms de propriétés varient par classe et ne peuvent pas être devinés.
- Les tools renvoient souvent des `UObject` sérialisés `{"refPath": "..."}` — à repasser tel quel en argument d'un autre tool.
- Le fully-qualified name d'un tool est `<Toolset>.<Tool>`. Dans `call_tool`, on split : `toolset_name` = préfixe, `tool_name` = suffixe sans préfixe.
- `notifications/initialized` doit être envoyé après `initialize` avant tout `tools/call`.
- `prompts/list` n'est pas supporté (`-32601`). `resources/list` renvoie une liste vide. Le GET sur `/mcp` (SSE) renvoie 405.

## Branche de travail

`claude/uefn-mcp-native-dhjpww` — tout push doit aller sur cette branche.
