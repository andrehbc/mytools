"""
Example ~/.nuke/menu.py snippet for booting MyTools.

Copy the contents of this file into your own ~/.nuke/menu.py
(or merge with your existing one).
"""

import os
import sys
import nuke

# 1) Make ~/.nuke/python/ importable so Python is able to find the mytools package.
nuke_path = os.path.dirname(__file__)
python_path = os.path.join(nuke_path, 'python')
if python_path not in sys.path:
    sys.path.append(python_path)

# 2) Verify PySide2 is available (the Tool Manager UI uses it).
try:
    from PySide2.QtWidgets import QWidget  # noqa: F401
    print("PySide2 imported successfully")
except ImportError as e:
    print(f"Error importing PySide2: {e}")

# 3) Boot the Tool Manager.
try:
    from mytools.tool_manager import ToolManager
    from mytools.tool_manager_ui import ToolManagerPanel  # noqa: F401  (registered via menu)

    tool_manager = ToolManager()

    # Make gizmos discoverable by Nuke and build the menu in one place.
    nuke.pluginAddPath(str(tool_manager.gizmos_path))
    tool_manager.create_menu()
    print("MyTools Tool Manager loaded successfully")

except ImportError as e:
    print(f"Error importing MyTools: {e}")
    nuke.message(f"Error setting up MyTools: {str(e)}")
