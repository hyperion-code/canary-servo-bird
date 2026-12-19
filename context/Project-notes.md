# Project notes

## Model and joint

The supplied image was a single 224 × 224 pixel view. The profile follows the bird’s domed head, eye, short beak, raised wing and overlapping tail points. The post, base and background from the photograph are omitted. The back is flat. The depth and mechanism were designed for printing.

| Feature | Nominal value |
| --- | --- |
| Body, including tail | 52.05 × 80 × 11.2 mm |
| Wing, including post | 25.55 × 52.37 × 16.15 mm |
| Wing face thickness | 4.8 mm |
| Eye diameter | 3.64 mm before edge rounding |
| Shaft and bore diameters | 7.0 mm and 7.6 mm |
| Radial clearance | 0.30 mm per side |
| Tab and slot widths | 4.6 mm and 5.4 mm |
| Wing stand-off at the shoulder | 0.60 mm |
| Nominal axial travel before the tab catches | About 0.45 mm |

The narrow slot allows the tab through during insertion. Once seated, the post rotates in the circular bore. The tab sweeps inside a tapered recess on the rear of the body, retaining the wing away from the insertion angle. The joint can turn fully and has no hard travel stop. Alignment with the slot allows release.

## Verification

- The 3MF reopened as two closed mesh objects. The STEP reopened as two valid solids. The combined print STL has two disconnected shells.
- The assembly was checked at 72 angles spaced 5 degrees apart. The aligned insertion path was checked at 48 positions. The parts cleared each other in these samples.
- With the wing folded, lifting by 0.44 mm produced no overlap. A 0.46 mm lift produced a small overlap as the tab engaged the seat. At the insertion angle of 180 degrees, the tab can exit.
- Sampled sections at 0.20 mm and 0.24 mm layer heights remained connected within each piece. No area extended beyond the previous section’s 45-degree allowance plus 0.012 mm numerical tolerance. These checks support the intended support-free layout.
- Bambu Studio displayed the two objects side by side after loading geometry. The software showed a Bambu Lab H2D profile and a 0.24 mm process during import. The supplied 3MF does not embed these settings. No print job was sent.
- The [joint check log](joint-checks.txt) records a rerun against the archived meshes. Printed tolerances, friction and strength have not been measured.

## File map

- `outputs/` contains the final moving-wing design, print layout, assembled CAD, render and assembly animation.
- `reference/` contains the original JPEG. `work/detail.png` is the enlarged inspection view.
- `work/body.stl` and `work/wing.stl` are individual print layouts. `work/folded.stl`, `work/open.stl` and `work/keyed.stl` are assembled examples at 0, 65 and 180 degrees. Use the print layout for fabrication.
- `work/motion0.png` through `motion3.png` are assembly illustrations. `work/motion.png` is a copy of the final yellow render.
- `work/initial-fixed-wing/` contains the superseded one-piece model. `work/Canary.stl`, `front.png`, `angle.png` and `canary.png` are earlier development files.
- The original Python scripts, rendering logs and Bambu CLI diagnostic files are retained. The two empty text files are the original empty CLI output streams. The diagnostic `result.json` is not a slicing report. Compiled Python caches were omitted.

## Rebuilding the design

The supplied model files are ready to open. Rebuilding is optional. Use an extracted working copy because the scripts write files with the original names. Run the commands from the directory containing `work` and `outputs`.

```powershell
py work\pivot.py release
py work\pack.py
py work\test_joint.py
py work\motion.py test
py work\motion.py
```

`bird.py` defines shared coordinates and the original one-piece version. `pivot.py` builds the moving parts, exports the STEP and STL files and generates the poses. `pack.py` writes the 3MF. `test_joint.py` checks the meshes and motion. `motion.py` uses Windows Segoe UI fonts and offscreen rendering to produce the assembly illustrations and GIF.

To regenerate the yellow comparison render with Blender 4.4, adjust its executable path for your installation.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P work\look.py -- work\folded.stl motion hi
Copy-Item -LiteralPath 'work\motion.png' -Destination 'outputs\Canary - Wing Motion.png'
```

The original environment used Windows, Python 3.13 and Blender 4.4.3. The [package inventory](environment.txt) lists the main libraries for reference. A fresh installation was not tested.
