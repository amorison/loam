"""Internal helpers."""

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import typing

if typing.TYPE_CHECKING:
    from argparse import ArgumentParser, Namespace
    from collections.abc import Mapping

    from .base import Section


class Switch(argparse.Action):
    """Inherited from argparse.Action, store True/False to a +/-arg.

    The `switch_opt` function allows you to easily create a
    [loam.base.Entry] using this action.
    """

    def __call__(
        self,
        parser: ArgumentParser,
        namespace: Namespace,
        values: object,
        option_string: str | None = None,
    ) -> None:
        """Set args attribute to True or False."""
        if option_string is None:
            raise ValueError("Switch action is not suitable for positional arguments.")
        setattr(namespace, self.dest, bool("-+".index(option_string[0])))


class SectionContext:
    """Context manager to locally change option values.

    It is reusable but not reentrant.

    Args:
        section: configuration section to be managed.
        options: mapping between option names and their values in the context.
    """

    def __init__(self, section: Section, options: Mapping[str, object]) -> None:
        self._section: Section = section
        self._options: Mapping[str, object] = options
        self._old_values: dict[str, object] = {}

    def __enter__(self) -> None:
        self._old_values = {opt: getattr(self._section, opt) for opt in self._options}
        try:
            self._section.update_from_dict_(self._options)
        except Exception:
            self._restore()
            raise

    def _restore(self) -> None:
        for opt, value in self._old_values.items():
            setattr(self._section, opt, value)

    def __exit__(self, e_type: type[BaseException] | None, *_: object) -> bool:
        self._restore()
        return e_type is None


def zsh_version() -> tuple[int, ...]:
    """Try to guess zsh version, return (0, 0) on failure."""
    try:
        out = subprocess.run(
            shlex.split("zsh --version"), check=True, stdout=subprocess.PIPE
        ).stdout
    except (FileNotFoundError, subprocess.CalledProcessError):
        return (0, 0)
    v_match = re.search(rb"[0-9]+\.[0-9]+", out)
    return tuple(map(int, v_match.group(0).split(b"."))) if v_match else (0, 0)
