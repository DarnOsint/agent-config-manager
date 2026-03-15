"""ConfigSchema - Define and validate configuration schemas."""

from __future__ import annotations

from copy import deepcopy
from typing import Any


_TYPE_MAP = {
    "str": str,
    "int": int,
    "float": float,
    "bool": bool,
    "list": list,
    "dict": dict,
}


class ConfigSchema:
    """Define, validate, and inspect configuration schemas.

    A schema is a nested dict where leaf nodes are field descriptors::

        {
            "model": {
                "name": {"type": "str", "required": True},
                "temperature": {"type": "float", "default": 0.7, "min": 0.0, "max": 2.0},
            }
        }
    """

    def __init__(self, schema: dict[str, Any] | None = None) -> None:
        self._schema: dict[str, Any] = schema or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def define(self, schema: dict[str, Any]) -> None:
        """Set or replace the schema definition."""
        self._schema = deepcopy(schema)

    def validate(self, config: dict[str, Any]) -> list[str]:
        """Validate *config* against the schema.

        Returns a list of error strings (empty means valid).
        """
        errors: list[str] = []
        self._validate_level(self._schema, config, "", errors)
        return errors

    def get_defaults(self) -> dict[str, Any]:
        """Return a dict populated with every default defined in the schema."""
        return self._defaults_level(self._schema)

    def to_json_schema(self) -> dict[str, Any]:
        """Convert the internal schema to a JSON-Schema-like representation."""
        properties, required = self._json_schema_level(self._schema)
        result: dict[str, Any] = {
            "type": "object",
            "properties": properties,
        }
        if required:
            result["required"] = required
        return result

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _is_field_descriptor(value: Any) -> bool:
        return isinstance(value, dict) and "type" in value

    def _validate_level(
        self,
        schema: dict[str, Any],
        config: dict[str, Any],
        path: str,
        errors: list[str],
    ) -> None:
        for key, descriptor in schema.items():
            full_path = f"{path}.{key}" if path else key
            if self._is_field_descriptor(descriptor):
                self._validate_field(descriptor, config.get(key), full_path, errors)
            elif isinstance(descriptor, dict):
                sub = config.get(key)
                if sub is None:
                    # Check if any child field is required
                    if self._has_required(descriptor):
                        errors.append(f"{full_path}: required section is missing")
                elif not isinstance(sub, dict):
                    errors.append(f"{full_path}: expected a mapping")
                else:
                    self._validate_level(descriptor, sub, full_path, errors)

    def _validate_field(
        self,
        descriptor: dict[str, Any],
        value: Any,
        path: str,
        errors: list[str],
    ) -> None:
        if value is None:
            if descriptor.get("required", False) and "default" not in descriptor:
                errors.append(f"{path}: required field is missing")
            return

        expected_type = _TYPE_MAP.get(descriptor["type"])
        if expected_type and not isinstance(value, expected_type):
            # Allow int where float is expected
            if expected_type is float and isinstance(value, int):
                pass
            else:
                errors.append(
                    f"{path}: expected {descriptor['type']}, got {type(value).__name__}"
                )
                return

        if "min" in descriptor and value < descriptor["min"]:
            errors.append(f"{path}: value {value} is below minimum {descriptor['min']}")
        if "max" in descriptor and value > descriptor["max"]:
            errors.append(f"{path}: value {value} is above maximum {descriptor['max']}")

    def _has_required(self, schema: dict[str, Any]) -> bool:
        for value in schema.values():
            if self._is_field_descriptor(value):
                if value.get("required", False) and "default" not in value:
                    return True
            elif isinstance(value, dict):
                if self._has_required(value):
                    return True
        return False

    def _defaults_level(self, schema: dict[str, Any]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, descriptor in schema.items():
            if self._is_field_descriptor(descriptor):
                if "default" in descriptor:
                    result[key] = deepcopy(descriptor["default"])
            elif isinstance(descriptor, dict):
                sub = self._defaults_level(descriptor)
                if sub:
                    result[key] = sub
        return result

    def _json_schema_level(
        self, schema: dict[str, Any]
    ) -> tuple[dict[str, Any], list[str]]:
        properties: dict[str, Any] = {}
        required: list[str] = []
        _json_type_map = {
            "str": "string",
            "int": "integer",
            "float": "number",
            "bool": "boolean",
            "list": "array",
            "dict": "object",
        }
        for key, descriptor in schema.items():
            if self._is_field_descriptor(descriptor):
                prop: dict[str, Any] = {
                    "type": _json_type_map.get(descriptor["type"], descriptor["type"])
                }
                if "default" in descriptor:
                    prop["default"] = descriptor["default"]
                if "min" in descriptor:
                    prop["minimum"] = descriptor["min"]
                if "max" in descriptor:
                    prop["maximum"] = descriptor["max"]
                properties[key] = prop
                if descriptor.get("required", False):
                    required.append(key)
            elif isinstance(descriptor, dict):
                sub_props, sub_req = self._json_schema_level(descriptor)
                sub: dict[str, Any] = {"type": "object", "properties": sub_props}
                if sub_req:
                    sub["required"] = sub_req
                properties[key] = sub
        return properties, required
