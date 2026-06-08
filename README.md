# PCB Schematic → 2D Drawing Prototype (JSON netlist → SVG)

Overview
--------
This is a small prototype that converts a structured JSON netlist (component list
and nets) into a simple 2D PCB-style drawing (SVG). The scope is intentionally
small: we support a limited set of component types (resistor, capacitor, LED,
IC/connector), place them on a board grid, and draw simple connections between
pins.

What I implemented
-------------------
- `netlist_to_svg.py`: Main converter that reads a JSON netlist and writes an
  SVG drawing showing component outlines, labels, and net lines.
- `examples/`: Three example JSON netlists and generated SVG outputs.
- `requirements.txt`: small dependency list (svgwrite, numpy).

Assumptions
-----------
- Input is a clean JSON description listing components with ids, types, values,
  and pin nets. This avoids the complexity of parsing KiCad files or images.
- We support a small set of component footprints and place them on a regular
  grid for a readable layout (no advanced placement or routing).
- Nets are drawn as straight lines between component pin coordinates (no
  orthogonal routing). This keeps the output simple and easy to inspect.

How to run
----------

```powershell
cd C:\Users\299799\Desktop\Learning\pcb_mvp
pip install -r requirements.txt
python netlist_to_svg.py examples/netlist1.json examples/output1.svg
python netlist_to_svg.py examples/netlist2.json examples/output2.svg
python netlist_to_svg.py examples/netlist3.json examples/output3.svg
```

Files
-----
- `netlist_to_svg.py` - main script
- `examples/netlist1.json` - simple LED + resistor + power
- `examples/netlist2.json` - small IC with decoupling caps and connector
- `examples/netlist3.json` - mixed components
- `requirements.txt`

Limitations & next steps
------------------------
- No DRC, no multi-layer support, no real routing.
- Future improvements: add orthogonal routing, basic DRC checks, layout
  optimization, support for KiCad netlist import, vision-based schematic OCR.
