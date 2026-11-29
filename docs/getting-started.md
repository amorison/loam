Getting started
===============


Installation
------------

The loam package is available on [PyPI](https://pypi.org/project/loam/). You
can install it with most Python package managers. For example, to add it to
your project with [uv](https://docs.astral.sh/uv/):

```sh title="shell"
uv add loam
```


Basic usage
-----------

The following code is a very simple example showing how to use loam to create a
configuration object with no config file nor argument parsing management.

```py
from dataclasses import dataclass
from typing import Optional

from loam.base import entry, Section, ConfigBase


# Dataclasses define the options and their default values.
@dataclass
class SectionA(Section):
    option_a: str = "foo"
    option_b: int = 42
    option_c: str = "bar"


# You can attach metadata to each option, such as an explanation
@dataclass
class SectionB(Section):
    option_d: int = entry(val=0, doc="some number")
    # you can have the same option name living in two different sections
    option_a: float = entry(val=3.14159, doc="some float")


# A ConfigBase dataclass groups the sections
@dataclass
class Config(ConfigBase):
    section_a: SectionA
    section_b: SectionB


conf = Config.default_()

# You can access options value and modify them
assert conf.section_a.option_a == "foo"
conf.section_b.option_d = 3
```

Warnings with `RUF009`
----------------------

If you use [the ruff linter](https://docs.astral.sh/ruff/), you will get
[`RUF009`
warnings](https://docs.astral.sh/ruff/rules/function-call-in-dataclass-default-argument/)
related to function calls used for default values of dataclass fields. loam
calls `field()` in the background, so this warning is a false positive as long
as you use `val_factory` when building mutable default values via
[entry][loam.base.entry]. You can disable this diagnostics where you declare
the configuration dataclasses with

```py
# ruff: noqa: RUF009
```
