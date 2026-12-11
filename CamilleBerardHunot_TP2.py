
import json
import maya.cmds as cmds
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox, QApplication, QCheckBox, QLineEdit


class OutlinerOrganization(QWidget): 
    def __init__(self):
        super().__init__() 
        self.setWindowTitle("Magic Outliner Organization")   
        self.create_ui()

    def create_ui(self):
        
        app = QApplication.instance() 
       
        layout = QVBoxLayout(self) 

        text_instruction = QLabel("enter JSON rule path")
        layout.addWidget(text_instruction) 

        self.texte = QLineEdit(self) 
        layout.addWidget(self.texte) 

        self.check_box_selection = QCheckBox("Apply on selection only", self)
        self.check_box_color = QCheckBox("Apply color", self)
        self.check_box_reorder = QCheckBox("Apply reorder", self)

        layout.addWidget(self.check_box_selection) 
        layout.addWidget(self.check_box_color)
        layout.addWidget(self.check_box_reorder)

        button = QPushButton("Organize Outliner", self) 
        layout.addWidget(button)
        button.clicked.connect(self.on_click) 

    def get_checkbox_states(self): 
        return {
            "selection": self.check_box_selection.isChecked(),
            "color": self.check_box_color.isChecked(),
            "reorder": self.check_box_reorder.isChecked()
        }   

    def read_json(self):
        json_path = self.texte.text().strip() 

        if not json_path:
            QMessageBox.warning(self, "Warning", "No json file path provided")
            self.texte.setStyleSheet("background-color: #ffd9d9; color: #155724;") 
            return False 

        try: 
            with open(json_path, "r") as f:
                self.rules = json.load(f) 
            self.texte.setStyleSheet("background-color: #D4EDDA; color: #155724;")
            return True 
        
        except Exception as e:
            self.texte.setStyleSheet("background-color: #ffd9d9; color: #155724;") 
            QMessageBox.warning(self, 
                                "Warning", "Could not load JSON file from path: \n" 
                                + json_path 
                                + "\n Please check the file path and try again") 
            return False  
            

    def on_click(self):
        
        self.read_json() 

        if not self.read_json(): 
            return
    
        checkbox_states = self.get_checkbox_states() 
        item_selected = [] 

        #//////////////////////////////////////// SELECTION ////////////////////////////////////////
    
        if checkbox_states["selection"]: #entre crochet on met le nom de la checkbox 
            item_selected= cmds.ls(selection=True) 

            if not item_selected: 
                QMessageBox.warning(self, "Warning", "Nothing selected in the outliner")
                return 
        else: 
                item_selected = cmds.ls(type="transform") 

            #//////////////////////////////////////// COLOR ////////////////////////////////////////
        cmds.undoInfo(openChunk=True)
        try : 
               

            if checkbox_states["color"]:
                
                for item in item_selected: 

                    for prefix, color in self.rules.items():
                        if item.startswith(prefix): 
                            try:
                                
                                cmds.setAttr(f"{item}.useOutlinerColor", True)


                                cmds.setAttr(f"{item}.outlinerColor", color[0], color[1], color[2], type="double3") 

                            except Exception as e: 
                                QMessageBox.warning(self, "Warning", f"Can't changecolor")
    
                cmds.refresh(force=True) 

            #//////////////////////////////////////// REORDER ////////////////////////////////////////

            if checkbox_states["reorder"]:

                rules_items = [item for item in item_selected if item.startswith(tuple(self.rules))]
                
                rules_items = sorted(rules_items, key=str.lower, reverse=True)

                for item in item_selected:
                    try:
                        cmds.reorder(item, front=True)
                        reordered_count += 1
                    
                    except Exception as e:
                        print(f"Impossible to reorganize {item} : {e}")

                QMessageBox.information(self, "Reorder", f"{reordered_count} / {len(rules_items)} reordered ")
        finally:
            cmds.undoInfo(closeChunk=True)

 
def main():
    global widget 

    try: 
        widget.close()
    except Exception:
        pass
    
    widget = OutlinerOrganization() 
    widget.show()
 
main()