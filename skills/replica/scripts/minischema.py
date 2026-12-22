"""A small JSON Schema validator for the replica map schemas (stdlib only).

It supports the subset the schemas use and refuses any other keyword, so a schema
cannot quietly depend on something this validator ignores.
"""

import json
import re
from pathlib import Path

CHECKED = {"type", "enum", "const", "pattern", "minLength", "minItems", "uniqueItems", "items",
           "required", "properties", "additionalProperties", "oneOf", "$ref"}
ANNOTATION = {"$schema", "$id", "$defs", "title", "description"}
TYPES = {
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "array": lambda v: isinstance(v, list),
    "object": lambda v: isinstance(v, dict),
    "null": lambda v: v is None,
}
NAMES = {"string": "字符串", "integer": "整数", "number": "数字", "boolean": "布尔值", "array": "列表",
         "object": "映射", "null": "空值"}


def kind(value):
    return next((n for n in ("boolean", "integer", "number", "string", "array", "object", "null")
                 if TYPES[n](value)), type(value).__name__)


class Validator:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.docs = {}

    def doc(self, name):
        if name not in self.docs:
            self.docs[name] = json.loads((self.directory / name).read_text(encoding="utf-8"))
        return self.docs[name]

    def resolve(self, ref, current):
        name, _, pointer = ref.partition("#")
        name = name or current
        node = self.doc(name)
        for part in [p for p in pointer.split("/") if p]:
            node = node[part]
        return node, name

    def validate(self, value, schema_name):
        return self.walk(value, self.doc(schema_name), schema_name, "$")

    def walk(self, value, schema, current, at):
        unsupported = set(schema) - CHECKED - ANNOTATION
        if unsupported:
            raise ValueError(f"{current}: unsupported schema keyword {sorted(unsupported)}")
        if "$ref" in schema:
            target, name = self.resolve(schema["$ref"], current)
            return self.walk(value, target, name, at)
        errors = []
        if "type" in schema and not TYPES[schema["type"]](value):
            hint = "，数字或日期请加引号写成字符串" if schema["type"] == "string" and kind(value) in ("integer", "number") else ""
            return [f"{at}: 应为{NAMES[schema['type']]}，实际是{NAMES.get(kind(value), kind(value))}{hint}"]
        if "const" in schema and value != schema["const"]:
            errors.append(f"{at}: 必须是 {schema['const']!r}，实际是 {value!r}")
        if "enum" in schema and not any(type(e) is type(value) and e == value for e in schema["enum"]):
            errors.append(f"{at}: {value!r} 不在允许值 {schema['enum']} 内")
        if isinstance(value, str):
            if "minLength" in schema and len(value) < schema["minLength"]:
                errors.append(f"{at}: 不能为空")
            if "pattern" in schema and not re.search(schema["pattern"], value):
                errors.append(f"{at}: {value!r} 不符合格式 {schema['pattern']}")
        if isinstance(value, list):
            if "minItems" in schema and len(value) < schema["minItems"]:
                errors.append(f"{at}: 至少需要 {schema['minItems']} 项")
            if schema.get("uniqueItems") and len({json.dumps(v, sort_keys=True, ensure_ascii=False) for v in value}) != len(value):
                errors.append(f"{at}: 有重复项")
            if "items" in schema:
                for i, item in enumerate(value):
                    errors += self.walk(item, schema["items"], current, f"{at}[{i}]")
        if isinstance(value, dict):
            props = schema.get("properties", {})
            for key in schema.get("required", []):
                if key not in value:
                    errors.append(f"{at}: 缺少必填键 {key!r}")
            for key, item in value.items():
                if key in props:
                    errors += self.walk(item, props[key], current, f"{at}.{key}")
                elif schema.get("additionalProperties") is False:
                    errors.append(f"{at}: 不允许的键 {key!r}（允许：{sorted(props)}）。"
                                  "需要新字段请改技能的 schema，或写到 ext/")
        if "oneOf" in schema:
            results = [self.walk(value, branch, current, at) for branch in schema["oneOf"]]
            passed = [r for r in results if not r]
            if len(passed) > 1:
                errors.append(f"{at}: 同时匹配多个分支")
            elif not passed:
                best = min(results, key=len)
                errors += best
        return errors
