# Working with Ornith Sans

The exported UFO masters use **Ornith P11** as their internal working name. The shipping family name is **Ornith Sans**. The release build renames both styles after verifying the underlying font data. The OFL applies to the masters and the finished fonts.

The source archive preserves the inputs for a deterministic comparison build. It includes the baseline, edits for Vietnamese, the ð crossbar adjustments and the ₫ contour corrections. The expanded sources in [sources/editable](../sources/editable) are the resulting masters. Open either designspace in a UFO-compatible editor. Run `python extract.py` to reconstruct the unmodified masters in a checkout that lacks that directory.

The weight axis runs from 100 to 900. The upright and italic designs are separate files. Applications with OpenType stylistic sets can select the alternate lowercase g, full-size accidentals or raised chord symbols.

Ærin Gray directed the design and reviewed proofs, spacing and optical details. AI tools assisted with reconstruction of editable sources, programmatic drawing and corrections, build tools, testing, specimens and documentation. No third-party font outlines were used.
