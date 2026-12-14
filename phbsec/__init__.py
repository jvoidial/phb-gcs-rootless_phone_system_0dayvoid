"""PHB security primitives: application firewall, post-quantum identity, vault."""

from . import geoip, irondome, pqid

__all__ = ["geoip", "irondome", "pqid", "vault"]


def __getattr__(name):
    if name == "vault":
        import importlib

        return importlib.import_module(f"{__name__}.vault")
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
