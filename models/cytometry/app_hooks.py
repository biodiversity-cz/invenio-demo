"""Invenio app hooks for the cytometry model."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask


def finalize_app(app: Flask) -> None:
    """Reserved hook; no runtime patching needed after the 1.0 schema cutover."""
    return
