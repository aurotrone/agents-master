import typing
from typing import Any

if typing.TYPE_CHECKING:
    from aakash.library.aakash import Aakash  # noqa: E402

# noinspection PyUnresolvedReferences
__all__ = ["Aakash"]


def __getattr__(name: str) -> Any:
    """Lazily import Aakash."""
    if name == "Aakash":
        from aakash.library.aakash import Aakash  # noqa: PLC0415

        globals()["Aakash"] = Aakash
        return Aakash
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
