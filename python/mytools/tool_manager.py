import nuke
import os
import sys
import shutil
from pathlib import Path

class ToolManager:
    def __init__(self):
        self.nuke_path = Path(os.path.expanduser("~/.nuke"))
        self.gizmos_path = self.nuke_path / "gizmos"
        self.python_path = self.nuke_path / "python"
        self.mytools_path = self.python_path / "mytools"
        self.icons_path = self.nuke_path / "icons"
        
        print("Initialized paths:")
        print(f"Gizmos path: {self.gizmos_path}")
        print(f"Python path: {self.python_path}")
        print(f"MyTools path: {self.mytools_path}")
        print(f"Icons path: {self.icons_path}")
        
        # Create necessary directories
        for path in [self.gizmos_path, self.python_path, self.mytools_path, self.icons_path]:
            path.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _python_menu_command(module_name):
        return (
            "import importlib\n"
            f"import {module_name} as tool_module\n"
            "tool_module = importlib.reload(tool_module)\n"
            "if hasattr(tool_module, 'run'):\n"
            "    tool_module.run()"
        )
            
    def create_menu(self):
        # Create menu and add tools
        mytools_menu = nuke.menu('Nodes').addMenu('MyTools', 
                                                 icon=str(self.icons_path / 'skull.png'))
        
        # Add standard tools
        mytools_menu.addCommand('Tool Manager', 'import mytools.tool_manager_ui\nmytools.tool_manager_ui.ToolManagerPanel().show()')

        # Add python tools from the root python folder.
        if self.python_path.exists():
            for file in sorted(self.python_path.iterdir()):
                if not file.is_file() or file.suffix != '.py':
                    continue

                tool_name = file.stem
                mytools_menu.addCommand(tool_name, self._python_menu_command(tool_name))
                print(f"Added python tool to menu: {tool_name}")
        
        # Add all gizmos and Nuke scripts from the gizmos directory.
        if self.gizmos_path.exists():
            for file in sorted(self.gizmos_path.iterdir()):
                if not file.is_file():
                    continue

                if file.suffix == '.gizmo':
                    gizmo_name = file.stem
                    mytools_menu.addCommand(gizmo_name, f'nuke.createNode("{gizmo_name}")')
                    print(f"Added gizmo to menu: {gizmo_name}")
                elif file.suffix == '.nk':
                    script_name = file.stem
                    mytools_menu.addCommand(script_name, f'nuke.nodePaste(r"{file}")')
                    print(f"Added Nuke script to menu: {script_name}")
    
    def add_tool(self, file_path, icon_path=None):
        file_path = Path(file_path)
        print(f"Adding tool from: {file_path}")
        
        # Determine tool type and destination
        if file_path.suffix in ['.gizmo', '.nk']:
            dest_folder = self.gizmos_path
            if file_path.suffix == '.gizmo':
                menu_command = f'nuke.createNode("{file_path.stem}")'
            else:
                menu_command = f'nuke.nodePaste(r"{dest_folder / file_path.name}")'
        elif file_path.suffix == '.py':
            dest_folder = self.python_path
            menu_command = self._python_menu_command(file_path.stem)
        else:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")
            
        dest_file = dest_folder / file_path.name
        print(f"Copying to: {dest_file}")

        if dest_file.exists():
            replace_tool = nuke.ask(
                f'"{file_path.name}" already exists.\n\nDo you want to replace it?'
            )
            if not replace_tool:
                print(f"Skipped replacing existing tool: {dest_file}")
                return {
                    'name': file_path.stem,
                    'command': menu_command,
                    'icon': None,
                    'replaced': False,
                    'skipped': True,
                }
        
        # Copy tool file
        shutil.copy2(file_path, dest_file)
        
        # Handle icon if provided
        icon_name = None
        if icon_path:
            icon_path = Path(icon_path)
            if icon_path.suffix.lower() == '.png':
                dest_icon = self.icons_path / icon_path.name
                if dest_icon.exists():
                    replace_icon = nuke.ask(
                        f'Icon "{icon_path.name}" already exists.\n\nDo you want to replace it?'
                    )
                    if replace_icon:
                        shutil.copy2(icon_path, dest_icon)
                        icon_name = icon_path.name
                    else:
                        print(f"Skipped replacing existing icon: {dest_icon}")
                else:
                    shutil.copy2(icon_path, dest_icon)
                    icon_name = icon_path.name
        
        print(f"Tool added: {file_path.stem}")
        return {
            'name': file_path.stem,
            'command': menu_command,
            'icon': icon_name,
            'replaced': True,
            'skipped': False,
        }

    def list_tools(self):
        tools = []

        if self.python_path.exists():
            for file in sorted(self.python_path.iterdir()):
                if file.is_file() and file.suffix == '.py':
                    tools.append(
                        {
                            'label': f"Python: {file.stem}",
                            'name': file.stem,
                            'path': file,
                            'type': 'python',
                        }
                    )

        if self.gizmos_path.exists():
            for file in sorted(self.gizmos_path.iterdir()):
                if not file.is_file():
                    continue

                if file.suffix == '.gizmo':
                    tools.append(
                        {
                            'label': f"Gizmo: {file.stem}",
                            'name': file.stem,
                            'path': file,
                            'type': 'gizmo',
                        }
                    )
                elif file.suffix == '.nk':
                    tools.append(
                        {
                            'label': f"Nuke Script: {file.stem}",
                            'name': file.stem,
                            'path': file,
                            'type': 'nk',
                        }
                    )

        return tools

    def remove_tool(self, tool_info):
        tool_path = Path(tool_info['path'])
        tool_label = tool_info['label']

        if not tool_path.exists():
            raise FileNotFoundError(f"Tool not found: {tool_path}")

        confirm_remove = nuke.ask(
            f'Remove "{tool_label}"?\n\nThis will delete the installed file from your .nuke folder.'
        )
        if not confirm_remove:
            print(f"Skipped removing tool: {tool_path}")
            return {'removed': False, 'name': tool_info['name'], 'label': tool_label}

        tool_path.unlink()
        print(f"Removed tool: {tool_path}")

        matching_icon = self.icons_path / f"{tool_info['name']}.png"
        if matching_icon.exists():
            confirm_icon = nuke.ask(
                f'Also remove the matching icon "{matching_icon.name}"?'
            )
            if confirm_icon:
                matching_icon.unlink()
                print(f"Removed icon: {matching_icon}")

        return {'removed': True, 'name': tool_info['name'], 'label': tool_label}

    def refresh_menu(self):
        print("Refreshing menu...")
        # Temporarily remove menu
        menu = nuke.menu('Nodes').findItem('MyTools')
        if menu:
            nuke.menu('Nodes').removeItem('MyTools')
        
        # Add gizmo path to Nuke's plugin paths
        nuke.pluginAddPath(str(self.gizmos_path))
        
        # Create new menu
        self.create_menu()
        print("Menu refresh complete")
