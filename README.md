## 💖 Support This Project — Donations Keep It Free!

If you find this project useful, please consider supporting its development:

- **BTC:** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **SOL:** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

---

# Agent Config Manager

A configuration management system for AI agents with YAML/JSON configs, environment overrides, secrets handling, and hot-reload support.

## Features

- **Multi-format loading** — Load configs from YAML, JSON, environment variables, or Python dicts
- **Schema validation** — Define and enforce configuration schemas with Pydantic
- **Environment overrides** — Override any config value via environment variables with automatic type casting
- **Secrets management** — Secure handling of secrets with masking in logs and rotation support
- **Hot-reload** — Watch config files for changes and reload automatically
- **Config merging** — Deep-merge multiple configuration sources with priority ordering

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```python
from agent_config import ConfigManager

# Load configuration from a YAML file
manager = ConfigManager("config.yaml")
manager.load()

# Get values
api_key = manager.get("api.key")
model = manager.get("model.name", default="gpt-4")

# Set values
manager.set("model.temperature", 0.7)

# Validate against a schema
manager.validate()
```

## Environment Overrides

Override any config value using environment variables:

```bash
export AGENT_MODEL__NAME=gpt-4
export AGENT_MODEL__TEMPERATURE=0.9
```

```python
from agent_config import EnvOverride

overrides = EnvOverride(prefix="AGENT")
config = overrides.from_env()
# {'model': {'name': 'gpt-4', 'temperature': 0.9}}
```

## Secrets Management

```python
from agent_config import SecretsManager

secrets = SecretsManager()
secrets.set_secret("api_key", "sk-abc123")

# Retrieve secret
key = secrets.get_secret("api_key")

# Mask secrets in log output
safe_log = secrets.mask_in_logs("Using key sk-abc123 for request")
# "Using key ******* for request"
```

## Hot Reload

```python
from agent_config import ConfigManager, ConfigWatcher

manager = ConfigManager("config.yaml")
manager.load()

watcher = ConfigWatcher(manager)
watcher.on_change(lambda changes: print(f"Config updated: {changes}"))
watcher.watch()
```

## Schema Validation

```python
from agent_config import ConfigSchema

schema = ConfigSchema({
    "model": {
        "name": {"type": "str", "required": True},
        "temperature": {"type": "float", "default": 0.7, "min": 0.0, "max": 2.0},
    },
    "api": {
        "key": {"type": "str", "required": True},
        "timeout": {"type": "int", "default": 30},
    },
})

schema.validate(config_dict)
defaults = schema.get_defaults()
json_schema = schema.to_json_schema()
```

## Project Structure

```
agent-config-manager/
├── agent_config/
│   ├── __init__.py
│   ├── manager.py      # ConfigManager
│   ├── schema.py        # ConfigSchema
│   ├── secrets.py       # SecretsManager
│   ├── env.py           # EnvOverride
│   ├── watcher.py       # ConfigWatcher
│   └── loader.py        # ConfigLoader
├── examples/
│   ├── basic_config.py
│   └── hot_reload.py
├── requirements.txt
├── LICENSE
└── README.md
```

## License

MIT License - see [LICENSE](LICENSE) for details.
