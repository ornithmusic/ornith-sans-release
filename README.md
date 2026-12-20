# Ornith Sans

Designed by Ærin Gray for teaching materials, musical writing and everyday text. The upright and italic variable fonts span weights 100–900. The family includes Latin, Greek and Vietnamese, with alternate forms for musical accidentals and chord symbols.

![Ornith Sans upright and italic specimen](documentation/specimen.png)

[Variable fonts](fonts/variable) · [Editable masters](sources/editable) · [Design and build notes](documentation/README.md)

## Version 2.001

The italic *fo* pair is tighter in words such as *before* across all nine weights. Upright spacing and all outlines are unchanged. [revision.py](revision.py) verifies the 2.000 baseline, applies the spacing and version changes, and checks both fonts against the approved 2.001 files.

## Build from source

Use Ubuntu 24.04 on x86-64 with Python 3.11.9 or later in the 3.11 series, DejaVu Sans, and network access for the pinned Fontspector release.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
bash sources/build.sh
```

The build writes both fonts to `fonts/variable`. The current UFO masters and designspaces are also checked in under `sources/editable`. The two source archive parts contain the baseline masters, source changes and production tools. Inspect them directly with `cat source.tar.xz.aa source.tar.xz.ab | tar -xJf -` in a separate directory. Intermediate names and review notes describe earlier stages. The script rebuilds those stages to verify the approved shapes and spacing before setting the family name and license. The checks are specific to this revision. Editing the exported masters requires a separate build with updated checks.

## Credits and license

Copyright 2026 The Ornith Sans Project Authors. Ornith Music holds the copyright. Ærin Gray directed the design and reviewed the letterforms and spacing. AI tools assisted with source reconstruction, engineering, validation, specimens and documentation. See [OFL.txt](OFL.txt) for the SIL Open Font License 1.1.
