# Exemple complet — schémas d'un toolset

Extrait brut de `describe_toolset` sur `EditorToolset.LogsToolset` (le plus petit, pour illustrer le format).

Ce toolset contient **4 tools**, chacun avec `description`, `inputSchema` et parfois `outputSchema` en JSON Schema.

## `EditorToolset.LogsToolset.SetVerbosity`
Sets the verbosity level for a log category.

**inputSchema :**
```json
{
  "type": "object",
  "properties": {
    "category": {
      "type": "string",
      "description": "The log category name, e.g. \"LogTemp\".",
      "default": "LogsToolset"
    },
    "verbosity": {
      "type": "string",
      "description": "The verbosity level: one of \"NoLogging\", \"Fatal\", \"Error\", \"Warning\", \"Display\", \"Log\", \"Verbose\", or \"VeryVerbose\"."
    }
  },
  "required": ["verbosity"]
}
```

## `EditorToolset.LogsToolset.GetVerbosity`
Returns the current verbosity level for a log category.

**inputSchema :**
```json
{
  "type": "object",
  "properties": {
    "category": {
      "type": "string",
      "description": "The log category name, e.g. \"LogTemp\".",
      "default": "LogsToolset"
    }
  }
}
```

**outputSchema :**
```json
{
  "type": "object",
  "properties": {
    "returnValue": {
      "type": "string",
      "description": "The verbosity level as a string. Raises a script error if the category is not found."
    }
  },
  "required": ["returnValue"]
}
```

## `EditorToolset.LogsToolset.GetLogEntries`
Returns log entries from the current session's log file.

**inputSchema :**
```json
{
  "type": "object",
  "properties": {
    "category":   { "type": "string", "description": "If non-empty, only entries from this category.", "default": "LogsToolset" },
    "pattern":    { "type": "string", "description": "If non-empty, only entries matching this regex.", "default": "" },
    "maxEntries": { "type": "integer", "description": "Max entries from end of log. 0 = no limit.", "default": 1000 }
  }
}
```

**outputSchema :**
```json
{
  "type": "object",
  "properties": {
    "returnValue": {
      "type": "array",
      "items": { "type": "string" },
      "description": "A list of matching log entries in chronological order."
    }
  },
  "required": ["returnValue"]
}
```

## `EditorToolset.LogsToolset.GetLogCategories`
Returns a sorted list of registered log categories.

**inputSchema :**
```json
{
  "type": "object",
  "properties": {
    "filter": { "type": "string", "description": "Substring filter on category names.", "default": "" }
  }
}
```

**outputSchema :**
```json
{
  "type": "object",
  "properties": {
    "returnValue": {
      "type": "array",
      "items": { "type": "string" },
      "description": "A sorted list of log category names (e.g. [\"LogBlueprint\", \"LogTemp\"])."
    }
  },
  "required": ["returnValue"]
}
```

---

## Exemple d'appel via le dispatcher

Pour appeler `GetLogEntries` :

```json
POST /mcp
Headers: Content-Type: application/json, Accept: application/json, text/event-stream, Mcp-Session-Id: <sid>
Body:
{
  "jsonrpc": "2.0",
  "id": 42,
  "method": "tools/call",
  "params": {
    "name": "call_tool",
    "arguments": {
      "toolset_name": "EditorToolset.LogsToolset",
      "tool_name": "GetLogEntries",
      "arguments": {
        "category": "LogTemp",
        "pattern": "error",
        "maxEntries": 50
      }
    }
  }
}
```

Réponse (schéma déduit) :

```json
{
  "jsonrpc": "2.0",
  "id": 42,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"returnValue\":[\"...\", \"...\"]}"
      }
    ]
  }
}
```

Le résultat utile est **du JSON sérialisé en string dans `content[0].text`** — il faut re-parser (comme pour `describe_toolset`).

## Convention de nommage constatée

- Les noms de tools sont **fully-qualified** : `<ToolsetName>.<ToolName>` (ex. `EditorToolset.LogsToolset.GetVerbosity`).
- Dans `call_tool`, on passe `toolset_name` = le préfixe et `tool_name` = juste le suffix sans le préfixe.
- Les schémas suivent **JSON Schema draft 2020-12** (types simples, `enum` via description, `default` fréquent).
- Beaucoup de tools renvoient des `UObject` pointers sérialisés `{"refPath": "..."}` — à repasser tel quel comme argument à un autre tool.
