import nuke
import nukescripts
import os
import sys
from PySide2.QtWidgets import QWidget
from PySide2.QtCore import Qt
from .tool_manager import ToolManager

class ToolManagerPanel(nukescripts.PythonPanel):
    def __init__(self):
        nukescripts.PythonPanel.__init__(self, 'Tool Manager')
        
        # Initialize tool manager
        self.tool_manager = ToolManager()
        
        # Begin tab group
        self.begin_tab = nuke.BeginTabGroup_Knob('Begin_Tab', '')
        self.addKnob(self.begin_tab)
        
        # Main tab
        self.main_tab = nuke.Tab_Knob('Main', 'Tool Manager')
        self.addKnob(self.main_tab)
        
        # File Browser
        self.file_path_knob = nuke.File_Knob('file_path', 'Select File')
        self.addKnob(self.file_path_knob)

        # Install Button
        self.install_btn = nuke.PyScript_Knob('install', 'Import / Install Tool')
        self.addKnob(self.install_btn)
        
        # Divider
        self.div1 = nuke.Text_Knob('div1', '')
        self.addKnob(self.div1)
        
        # Info Text
        self.info = nuke.Text_Knob('info', 'Supported Files')
        self.addKnob(self.info)
        
        self.info1 = nuke.Text_Knob('info1', '', '• Gizmos (.gizmo)')
        self.addKnob(self.info1)
        
        self.info2 = nuke.Text_Knob('info2', '', '• Python Scripts (.py)')
        self.addKnob(self.info2)
        
        self.info3 = nuke.Text_Knob('info3', '', '• Nuke Scripts (.nk)')
        self.addKnob(self.info3)
        
        # Divider
        self.div2 = nuke.Text_Knob('div2', '')
        self.addKnob(self.div2)
        
        # Added Tools List
        self.tool_list = nuke.Multiline_Eval_String_Knob('tools', 'Added Tools')
        self.addKnob(self.tool_list)

        # Installed Tools selector
        self.installed_tools = nuke.Enumeration_Knob(
            'installed_tools',
            'Installed Tools',
            ['No installed tools found'],
        )
        self.addKnob(self.installed_tools)

        # Remove Button
        self.remove_btn = nuke.PyScript_Knob('remove', 'Remove Selected Tool')
        self.addKnob(self.remove_btn)
        
        # Divider
        self.div3 = nuke.Text_Knob('div3', '')
        self.addKnob(self.div3)
        
        # Refresh Button
        self.refresh_btn = nuke.PyScript_Knob('refresh', 'Refresh Menu')
        self.addKnob(self.refresh_btn)
        
        # End tab group
        self.end_tab = nuke.EndTabGroup_Knob('End_Tab', '')
        self.addKnob(self.end_tab)

        self._installed_tool_map = {}
        self.refresh_installed_tools()
        
    def knobChanged(self, knob):
        if knob is self.install_btn:
            self.process_selected_file()
        elif knob is self.remove_btn:
            self.remove_selected_tool()
        elif knob is self.refresh_btn:
            self.refresh_menu()
            
    def process_selected_file(self):
        file_path = self.file_path_knob.value()
        if not file_path:
            nuke.message("Select a file before importing it.")
            return

        try:
            # Look for matching icon
            icon_path = file_path.rsplit('.', 1)[0] + '.png'
            icon_path = icon_path if os.path.exists(icon_path) else None
            
            # Add tool
            tool_info = self.tool_manager.add_tool(file_path, icon_path)
            
            # Update tool list
            current_tools = self.tool_list.value().split('\n') if self.tool_list.value() else []
            if tool_info.get('skipped'):
                current_tools.append(f"Skipped: {tool_info['name']} already exists")
            elif tool_info.get('replaced'):
                current_tools.append(f"Installed: {tool_info['name']}")
            else:
                current_tools.append(f"Added: {tool_info['name']}")
            self.tool_list.setValue('\n'.join(filter(None, current_tools)))
            self.refresh_installed_tools()
            
            # Clear the file path after a successful import
            self.file_path_knob.setValue('')
        except Exception as e:
            nuke.message(f"Error adding tool: {str(e)}")

    def refresh_installed_tools(self):
        tools = self.tool_manager.list_tools()
        self._installed_tool_map = {tool['label']: tool for tool in tools}

        labels = list(self._installed_tool_map.keys()) or ['No installed tools found']
        self.installed_tools.setValues(labels)
        self.installed_tools.setValue(labels[0])

    def remove_selected_tool(self):
        selected_label = self.installed_tools.value()
        tool_info = self._installed_tool_map.get(selected_label)

        if not tool_info:
            nuke.message("There is no installed tool selected to remove.")
            return

        try:
            result = self.tool_manager.remove_tool(tool_info)
            current_tools = self.tool_list.value().split('\n') if self.tool_list.value() else []

            if result.get('removed'):
                current_tools.append(f"Removed: {result['name']}")
            else:
                current_tools.append(f"Skipped removal: {result['name']}")

            self.tool_list.setValue('\n'.join(filter(None, current_tools)))
            self.refresh_installed_tools()
        except Exception as e:
            nuke.message(f"Error removing tool: {str(e)}")
        
    def refresh_menu(self):
        try:
            self.tool_manager.refresh_menu()
            self.refresh_installed_tools()
            nuke.message("Menu refreshed successfully!")
        except Exception as e:
            nuke.message(f"Error refreshing menu: {str(e)}")
