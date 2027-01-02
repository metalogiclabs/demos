# Above-initial annotations for GABC 2.0

This patch adds one or two lines of plain text above the initial in [Eric Taucher’s renderer](https://github.com/EricGT/Gregorian-2.0-/tree/8db42b55b2cb7fda23fba4950aebbf080b7f577d). It changes only `src/chant/gtex.py`. An explicit annotation stays fixed when the mode changes. With no explicit annotation, the renderer still uses the mode.

## Apply on Windows, macOS or Linux

1. [Download above-initial.patch](https://raw.githubusercontent.com/metalogiclabs/demos/gabc-annotation-fix/gabc/above-initial.patch) and save it in the top folder of your Gregorian-2.0- checkout, alongside `examples` and `src`.
2. Open a terminal in that folder. Run the first command and proceed only if it succeeds.

```sh
git apply --check above-initial.patch
git apply above-initial.patch
```

## Try it on 378

In `examples/378.chant`, insert this line immediately after `chant-body {` and before the clef.

```text
  annotation "8." placement above_initial
```

Using the upstream setup, run

```sh
python tools/render/render_chant_pdf.py examples/378.chant
```

Open `output/378/378.pdf`. Change only the mode from 8 to 7 and rerun. The annotation should still read **8.** Remove the annotation to recover the automatic mode label. A second annotation line is supported. A third is rejected.

To undo the code change, run `git apply -R above-initial.patch`. Remove any example lines you added separately.

## Verification

Tested on Ubuntu 24.04 with Python 3.12.3, TeX Live 2026 and GregorioTeX 6.2.0. For example 378, one- and two-line explicit annotations gave identical 150 dpi grayscale pages across the mode change. Without annotations, both modes matched their respective unpatched pages. This check covers this example and plain labels. Windows was not tested.

Patch for Eric Taucher’s unofficial GABC 2.0 project. Distributed under [GPL-3.0-or-later](https://github.com/EricGT/Gregorian-2.0-/blob/8db42b55b2cb7fda23fba4950aebbf080b7f577d/LICENSE), matching upstream.
