"""fcanim: keyframe animation, collision checking and GIF output for FreeCAD documents.

Generic package; nothing in it knows about a particular project. A project supplies a
configuration module (see ../tucson_config.py) that names the moving parts, their
parameters and the animation sequences.

Modules
  timeline   keyframe sequences and cosine easing            (pure Python)
  gif        PNG frames -> animated GIF with Pillow          (pure Python + Pillow)
  rig        moving parts driven by a spreadsheet + Expressions   (FreeCAD)
  collision  interference checks with OpenCASCADE booleans        (FreeCAD)
  camera     view styling and envelope-based camera framing       (FreeCAD GUI)
  render     batch rendering of numbered PNG frames + metadata    (FreeCAD GUI)
  playback   interactive playback with a Qt timer                 (FreeCAD GUI)
"""
