# MyTools — A Tool Manager for Foundry Nuke

**MyTools** is a lightweight tool/asset manager for [Foundry Nuke](https://www.foundry.com/products/nuke-family/nuke). It gives you a custom **MyTools** menu inside Nuke and a UI panel for installing, listing, and removing your own gizmos, Python scripts, and `.nk` snippets — without ever leaving the application.

Drop a `.gizmo`, `.py`, or `.nk` file into the panel and MyTools copies it into the right place inside your `.nuke` folder, registers it in the menu, and (if you provide a matching `.png`) wires up an icon. Python tools are reloaded on every launch, so you can edit them and re-run without restarting Nuke.

---

## Features

- **One-click install** of `.gizmo`, `.py`, and `.nk` files from anywhere on disk.
- **Automatic menu registration** — every installed tool appears under `Nodes ▸ MyTools`.
- **Hot-reload for Python tools** — each launch does an `importlib.reload(...)` and calls the tool's `run()` function.
- **Icon support** — drop a `.png` next to your tool with the same base name and it's picked up automatically.
- **Safe removal** — uninstall tools (and their icons) from the panel with confirmation prompts.
- **Refresh menu** without restarting Nuke.

---

## Requirements

- Foundry Nuke 12+ (tested with PySide2 — should work on any modern Nuke release)
- Python 3.7+ (whatever ships with your Nuke version)

---

## Installation

### 1. Copy the package into your `.nuke` folder

Your `.nuke` folder lives at:

- **Windows:** `C:\Users\<you>\.nuke`
- **macOS / Linux:** `~/.nuke`

Copy the `python/mytools/` folder from this repo into `<your-.nuke>/python/`, so you end up with:

```
~/.nuke/
└── python/
    └── mytools/
        ├── __init__.py
        ├── tool_manager.py
        └── tool_manager_ui.py
```

### 2. Wire it up in your `menu.py`

Edit (or create) `~/.nuke/menu.py` and add the snippet below. A complete reference example is in [`example_menu.py`](example_menu.py).

```python
import os
import sys
import nuke

# Make the python/ folder importable
nuke_path = os.path.dirname(__file__)
python_path = os.path.join(nuke_path, 'python')
if python_path not in sys.path:
    sys.path.append(python_path)

# Boot MyTools
from mytools.tool_manager import ToolManager
from mytools.tool_manager_ui import ToolManagerPanel

tool_manager = ToolManager()
nuke.pluginAddPath(str(tool_manager.gizmos_path))  # so gizmos resolve
tool_manager.create_menu()
```

### 3. Launch Nuke

Open Nuke and look under the node graph's **MyTools** menu (skull icon). You'll see **Tool Manager** as the first entry — click it to open the install/remove panel.

---

## Usage

### Installing a tool

1. Open `Nodes ▸ MyTools ▸ Tool Manager`.
2. Click **Select File** and pick a `.gizmo`, `.py`, or `.nk` file.
3. (Optional) Place a `.png` icon next to the tool with the same base name (e.g. `myTool.py` + `myTool.png`) — it will be installed automatically.
4. Click **Import / Install Tool**.
5. Click **Refresh Menu** to make the new entry appear.

The file is copied into the right destination based on its extension:

| Extension | Destination | Menu action |
|-----------|-------------|-------------|
| `.gizmo`  | `~/.nuke/gizmos/` | `nuke.createNode("<name>")` |
| `.nk`     | `~/.nuke/gizmos/` | `nuke.nodePaste(...)` |
| `.py`     | `~/.nuke/python/` | `importlib.reload` + `tool_module.run()` |
| `.png`    | `~/.nuke/icons/`  | (icon for matching tool) |

### Writing a Python tool that works with MyTools

Python tools must expose a top-level `run()` function:

```python
# myTool.py
def run():
    import nuke
    nuke.message("Hello from myTool!")
```

When the user clicks the menu entry, MyTools imports the module, hot-reloads it, and calls `run()`.

### Removing a tool

1. Open the **Tool Manager** panel.
2. Pick the tool from the **Installed Tools** dropdown.
3. Click **Remove Selected Tool**. You'll be asked to confirm, and offered to remove a matching icon if present.

---

## Folder layout MyTools owns

On first launch, MyTools ensures these directories exist inside your `.nuke` folder:

```
~/.nuke/
├── gizmos/      # .gizmo and .nk files
├── icons/       # .png icons (matched by basename)
└── python/
    └── mytools/ # the package itself
```

Anything else in `~/.nuke/python/` that's a top-level `.py` is also auto-registered in the menu (handy for one-off scripts you drop in by hand).

---

## Author

**Andre HBC** — [github.com/andrehbc](https://github.com/andrehbc)

Issues, PRs, and suggestions welcome.
