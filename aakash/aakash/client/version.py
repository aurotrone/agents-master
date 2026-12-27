from importlib import metadata

try:
    __version__ = metadata.version("aakash")
except Exception:
    __version__ = "0.0.0"
