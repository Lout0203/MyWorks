# UEFN MCP — Catalogue des toolsets

29 toolsets, 381 tools au total. Trié par nombre de tools décroissant.

## Vue synthétique

| # | Toolset | Tools | Domaine |
|---|---------|-------|---------|
| 1 | `NiagaraToolsets.NiagaraToolset_System` | 46 | VFX Niagara — édition complète des systèmes |
| 2 | `EditorToolset.EditorAppToolset` | 37 | Éditeur Unreal — PIE, viewport, cvars, content browser |
| 3 | `editor_toolset.toolsets.scene.SceneTools` | 25 | Level — placement d'actors, outliner, camera, data layers |
| 4 | `editor_toolset.toolsets.material.MaterialTools` | 25 | Materials + MaterialFunctions |
| 5 | `editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools` | 22 | Skeletal meshes, bones, sockets |
| 6 | `UMGToolSet.UMGToolSet` | 21 | UMG widgets — création et tree |
| 7 | `editor_toolset.toolsets.actor.ActorTools` | 17 | Actors — transforms, labels, hiérarchie, composants |
| 8 | `editor_toolset.toolsets.asset.AssetTools` | 17 | Assets — find/load, lifecycle, metadata, deps |
| 9 | `PhysicsToolsets.PhysicsAssetToolset` | 17 | Physics Assets — bodies, constraints, shapes |
| 10 | `editor_toolset.toolsets.static_mesh.StaticMeshTools` | 16 | Static meshes |
| 11 | `MVVMToolset.MVVMToolset` | 15 | MVVM bindings sur Widget Blueprints |
| 12 | `editor_toolset.toolsets.material_instance.MaterialInstanceTools` | 14 | Material Instance Constants |
| 13 | `ValkyrieToolset.EntityToolset` | 13 | **UEFN — Entités Fortnite Creative** |
| 14 | `editor_toolset.toolsets.data_table.DataTableTools` | 11 | DataTable assets |
| 15 | `ValkyrieToolset.VerseToolset` | 10 | **UEFN — Édition Verse** |
| 16 | `editor_toolset.toolsets.curve_table.CurveTableTools` | 10 | CurveTable assets |
| 17 | `WidgetAnimationToolset.WidgetAnimationToolset` | 10 | UWidgetAnimation (UMG) |
| 18 | `ValkyrieToolset.DeviceToolset` | 9 | **UEFN — Devices Creative** |
| 19 | `ValkyrieToolset.SessionToolset` | 8 | **UEFN — Sessions** |
| 20 | `editor_toolset.toolsets.object.ObjectTools` | 6 | UObject/UClass — properties, subclasses (BASE) |
| 21 | `VerseFieldsToolset.VerseFieldsToolset` | 6 | Verse fields sur Widget Blueprints + MVVM bindings |
| 22 | `NiagaraToolsets.NiagaraToolset_Component` | 4 | Niagara Components (runtime) |
| 23 | `EditorToolset.LogsToolset` | 4 | Unreal output log + verbosité |
| 24 | `GameplayTagsToolset.GameplayTagsToolset` | 4 | Gameplay tags (INI, GameplayTagsManager) |
| 25 | `editor_toolset.toolsets.primitive.PrimitiveTools` | 4 | Primitive geometry components |
| 26 | `editor_toolset.toolsets.texture.TextureTools` | 4 | Texture2D — import/export/inspect |
| 27 | `NiagaraToolsets.NiagaraToolset_Assets` | 3 | UNiagaraScript assets (asset registry) |
| 28 | `ValkyrieToolset.ValkyriePythonToolset` | 2 | **UEFN — Python hook** |
| 29 | `NiagaraToolsets.NiagaraToolset_Info` | 1 | Niagara enums + info générale |

## Descriptions officielles

### `EditorToolset.EditorAppToolset` (37 tools)
Tools for querying and modifying Unreal Editor state: console variables, asset imaging, actor and asset selection, scene outliner folder selection, viewport camera, content browser navigation, content browser collections, and Play-In-Editor session control.

### `EditorToolset.LogsToolset` (4 tools)
Provides tools for reading the Unreal Engine output log and controlling log category verbosity.

### `GameplayTagsToolset.GameplayTagsToolset` (4 tools)
Provides tools for reading and managing gameplay tags in INI tag source files via the project's GameplayTagsManager.

### `NiagaraToolsets.NiagaraToolset_Info` (1 tool)
Niagara Toolset for general Niagara information and guidance. Provides enum value lookups and general usage information.

### `NiagaraToolsets.NiagaraToolset_Component` (4 tools)
Niagara Toolset for Niagara Component operations. Runtime Niagara system manipulation, user variable overrides on component instances, FX-related operations in levels or blueprints.

### `NiagaraToolsets.NiagaraToolset_System` (46 tools)
Niagara Toolset for Niagara System operations. Comprehensive access to Niagara System editing:
- System, emitter, and module creation and modification
- Schema discovery for understanding structure
- Topology and Summary inspection for viewing current configuration
- Data access for reading and writing properties
- Dependency rollups via GetSystemDependencies
- Dynamic-input chain traversal via GetDynamicInputChain

### `NiagaraToolsets.NiagaraToolset_Assets` (3 tools)
Niagara Toolset for asset-registry-backed discovery and metadata editing of UNiagaraScript assets. Read paths use the asset registry only; write paths load the script and refresh registry tags.

### `MVVMToolset.MVVMToolset` (15 tools)
Toolset for authoring ModelViewViewModel (MVVM) data on UMG Widget Blueprints:
- Author ViewModel Blueprints derived from UMVVMViewModelBase and add typed properties
- Discover ViewModels on disk, attach to WidgetBlueprints, list attached ViewModels
- Create/list/remove property-to-property view bindings, optionally with conversion function
- Create event bindings from widget multicast delegates to ViewModel handlers
- Repair MVVM state by regenerating binding graphs

### `PhysicsToolsets.PhysicsAssetToolset` (17 tools)
Provides tools for creating and managing Physics Assets. Known tools (extraits du grep) : `AddBody`, `AddConstraint`, `CreateFromMesh`, `GetBodyMassScale`, `GetBodyNames`, `GetBodyPhysicsMode`, `GetBodyShapes`, `GetConstraints`, `RemoveBody`, `RemoveConstraint`, `RemoveShape`, `SetBodyMassScale`, `SetBodyPhysicsMode`, `SetBox`, `SetCapsule`, `SetConstraintLimits`, `SetSphere`.

### `VerseFieldsToolset.VerseFieldsToolset` (6 tools)
Authors Verse fields on a Widget Blueprint and binds widget properties to them via MVVM. Listing, adding, editing, removing, duplicating fields, plus creating the view binding that drives a widget property from a field's value.

### `UMGToolSet.UMGToolSet` (21 tools)
UMG widget toolset for AI-driven widget creation and tree manipulation.

**Workflow important** — pour chaque widget/slot renvoyé :
1. `ObjectTools.list_properties(widget)` pour découvrir les noms de propriétés exacts
2. `ObjectTools.get_properties(widget, [...])` avec ces noms exacts
3. `ObjectTools.set_properties(widget, {...})` avec ces noms exacts

Les noms de propriétés varient par classe de widget et **ne peuvent pas être devinés** — `list_properties` est obligatoire.

### `WidgetAnimationToolset.WidgetAnimationToolset` (10 tools)
UMG Widget Animation toolset pour l'authoring de UWidgetAnimation. UWidgetAnimation hérite de UMovieSceneSequence, donc toute méthode `SequencerTools` / `SequencerKeyframingTools` / `SequencerConditionTools` acceptant `UMovieSceneSequence`, `MovieSceneTrack`, `MovieSceneSection`, ou `MovieSceneChannel` fonctionne sur les widget animations. **Note** : ces toolsets Sequencer ne sont PAS exposés par ce MCP.

### `ValkyrieToolset.ValkyriePythonToolset` (2 tools)
Valkyrie Python Toolset — hook Python.

### `ValkyrieToolset.VerseToolset` (10 tools)
**UEFN — Verse Toolset**. Édition de code Verse. À explorer.

### `ValkyrieToolset.SessionToolset` (8 tools)
**UEFN — Session Toolset**. Gestion des sessions UEFN. À explorer.

### `ValkyrieToolset.DeviceToolset` (9 tools)
**UEFN — Device Toolset**. Manipulation des devices Fortnite Creative. À explorer.

### `ValkyrieToolset.EntityToolset` (13 tools)
**UEFN — Entity Toolset**. Manipulation des entités du monde. À explorer.

### `editor_toolset.toolsets.actor.ActorTools` (17 tools)
Provides tools for inspecting and modifying actors, including their transforms, labels, parent-child relationships, and components.

### `editor_toolset.toolsets.asset.AssetTools` (17 tools)
Generic, type-agnostic operations on project assets: finding and loading them, managing the asset and folder lifecycle, inspecting class, tags, metadata, and dependencies, and reading and writing text files on disk.

### `editor_toolset.toolsets.curve_table.CurveTableTools` (10 tools)
Provides tools for creating and editing CurveTable assets.

### `editor_toolset.toolsets.data_table.DataTableTools` (11 tools)
Provides tools for creating and editing DataTable assets.

### `editor_toolset.toolsets.material.MaterialTools` (25 tools)
Provides tools for creating and editing Material and MaterialFunction assets.

### `editor_toolset.toolsets.material_instance.MaterialInstanceTools` (14 tools)
Provides tools for creating and modifying MaterialInstanceConstant assets.

### `editor_toolset.toolsets.object.ObjectTools` (6 tools)
**Toolset de base** — inspection et modification des propriétés d'Unreal Objects et Classes, y compris dans les Blueprints. Sert aussi à découvrir les classes et sous-classes disponibles. **Prérequis pour beaucoup d'autres toolsets** (UMG notamment).

### `editor_toolset.toolsets.primitive.PrimitiveTools` (4 tools)
Provides tools for adding primitive geometry components to actors.

### `editor_toolset.toolsets.scene.SceneTools` (25 tools)
Provides tools for working with the currently loaded level: loading levels, placing and removing actors, controlling the level camera, organizing actors in the outliner, looking up an OFPA actor's asset path, and managing the world's data layers.

### `editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools` (22 tools)
Provides tools for inspecting and modifying skeletal mesh assets, including the mesh/materials, bone hierarchies, and sockets.

### `editor_toolset.toolsets.static_mesh.StaticMeshTools` (16 tools)
Provides tools for inspecting and modifying static mesh assets.

### `editor_toolset.toolsets.texture.TextureTools` (4 tools)
Provides tools for importing, inspecting, reading, and exporting Texture2D assets.

## Groupes par domaine d'usage UEFN

### Cœur UEFN / Fortnite Creative (`Valkyrie*` — 42 tools)
`VerseToolset` (10) · `EntityToolset` (13) · `DeviceToolset` (9) · `SessionToolset` (8) · `ValkyriePythonToolset` (2)

### Level / Scene / Actors (58 tools)
`SceneTools` (25) · `ActorTools` (17) · `PrimitiveTools` (4) · `ObjectTools` (6) · `LogsToolset` (4) · `GameplayTagsToolset` (4)

### Assets & I/O (65 tools)
`AssetTools` (17) · `TextureTools` (4) · `MaterialTools` (25) · `MaterialInstanceTools` (14) · `DataTableTools` (11) · `CurveTableTools` (10) · `AssetTools` Niagara (3)

### Meshes & Physics (55 tools)
`StaticMeshTools` (16) · `SkeletalMeshTools` (22) · `PhysicsAssetToolset` (17)

### UI (52 tools)
`UMGToolSet` (21) · `MVVMToolset` (15) · `WidgetAnimationToolset` (10) · `VerseFieldsToolset` (6)

### VFX Niagara (54 tools)
`NiagaraToolset_System` (46) · `NiagaraToolset_Component` (4) · `NiagaraToolset_Assets` (3) · `NiagaraToolset_Info` (1)

### App / éditeur / logs (41 tools)
`EditorAppToolset` (37) · `LogsToolset` (4)
