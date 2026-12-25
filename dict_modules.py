"""SALOME module names kept in their original English.

These strings are product/module identifiers shown in the module toolbar,
launcher, module menus, preferences tabs, and dialogs. They are intentionally
NOT translated (including when they appear outside the module toolbar), so
that SALOME's module naming stays consistent with upstream documentation.

Add a name here if you want it to remain in English everywhere.
"""

# Exact English labels declared by */share/salome/resources/*/SalomeApp.xml
# (plus SHAPER's "Shaper"). Comparison is case-sensitive for exact matches.
PROTECTED_MODULES = frozenset({
    "Shaper",
    "Geometry",       # GEOM
    "Mesh",           # SMESH
    "ParaViS",        # PARAVIS
    "ParaVis",        # PARAVIS (some catalogs)
    "YACS",
    "JobManager",
    "Eficas",
    "ADAO",
    "HexaBlock",      # HEXABLOCK
    "Homard",
    "Fields",         # FIELDS
    "Hello",          # HELLO
    "PyHello",
    "PERSALYS",
    "Calculator",     # CALCULATOR
    "PyCalculator",   # PYCALCULATOR
    "Component",      # COMPONENT
})

# Source keys in official .qm catalogs that denote a module name rather than
# a generic noun. Used when a catalog provides only a bare uppercase key as
# its <source>, so the correct English module label is still emitted.
MODULE_KEYS = {
    "GEOM_MEN_COMPONENT": "Geometry",
    "MEN_PREFERENCES_GEOM": "Geometry",
    "SMESH_GEOM": "Geometry",
    "MEN_MESH": "Mesh",
    "SMESH_MESH": "Mesh",
    "SMESH_INIT": "Mesh",
    "PREF_TAB_MESH": "Mesh",
    "HEXABLOCK": "HexaBlock",
    "HEXA_INFO": "HexaBlock",
    "MEN_HELLO": "Hello",
    "MEN_FILE_HELLO": "Hello",
    "MEN_OP_HELLO": "Hello",
    "TOOL_HELLO": "Hello",
    "INF_HELLO_TITLE": "Hello",
}
