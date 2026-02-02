import os
import json
import tempfile
import pprint

def write_dict_to_file(obj: dict, path: str, fmt: str | None = None,
                       *, indent: int = 2, encoding: str = "utf-8",
                       ensure_dir: bool = True, atomic: bool = True) -> None:
    if not isinstance(obj, dict):
        raise TypeError("obj must be a dict")

    # infer format
    if fmt is None:
        ext = os.path.splitext(path)[1].lower()
        fmt = {".json": "json", ".yaml": "yaml", ".yml": "yaml",
               ".toml": "toml", ".py": "py", ".txt": "txt"}.get(ext, "json")

    if ensure_dir:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    target_dir = os.path.dirname(path) or "."
    write_path = path
    if atomic:
        fd, write_path = tempfile.mkstemp(dir=target_dir, suffix=".tmp")
        os.close(fd)

    try:
        if fmt == "json":
            with open(write_path, "w", encoding=encoding) as f:
                json.dump(obj, f, ensure_ascii=False, indent=indent)
        elif fmt == "yaml":
            try:
                import yaml
            except ImportError:
                raise RuntimeError("PyYAML is required for YAML output (pip install pyyaml)")
            with open(write_path, "w", encoding=encoding) as f:
                yaml.safe_dump(obj, f, sort_keys=False)
        elif fmt == "toml":
            try:
                import toml
            except ImportError:
                raise RuntimeError("toml package required for TOML output (pip install toml)")
            with open(write_path, "w", encoding=encoding) as f:
                toml.dump(obj, f)
        elif fmt == "py":
            with open(write_path, "w", encoding=encoding) as f:
                f.write("# Auto-generated\nDATA = ")
                pprint.pprint(obj, stream=f)
        else:  # txt or fallback
            with open(write_path, "w", encoding=encoding) as f:
                f.write(str(obj))

        if atomic:
            os.replace(write_path, path)
    finally:
        if atomic and os.path.exists(write_path):
            try:
                os.remove(write_path)
            except Exception:
                pass