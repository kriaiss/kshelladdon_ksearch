import os
import json
import subprocess
import urllib.parse
import webbrowser
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit
from PyQt6.QtCore import Qt, QTimer, QEvent

class SearchTab(QWidget):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.engines = self.config.get("engines", [])
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.cur_idx = 0
        self.title = QLabel(f">{self.engines[0][0]}" if self.engines else ">search")
        self.title.setStyleSheet("font-size: 48px; font-weight: bold; margin-bottom: 2px;")
        
        self.hint = QLabel("change it on tab")
        self.hint.setObjectName("SearchHint")
        
        self.input = QLineEdit()
        self.input.setPlaceholderText("search ready...")
        self.input.setFixedWidth(450)
        
        layout.addWidget(self.title, 0, Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.hint, 0, Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.input, 0, Qt.AlignmentFlag.AlignCenter)
        self.input.installEventFilter(self)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self.input.setFocus)

    def mousePressEvent(self, event):
        self.input.setFocus()
        super().mousePressEvent(event)

    def reset_search(self):
        self.input.clear()

    def update_display(self):
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Tab:
                if self.engines:
                    self.cur_idx = (self.cur_idx + 1) % len(self.engines)
                    self.title.setText(f">{self.engines[self.cur_idx][0]}")
                return True
            if event.key() == Qt.Key.Key_Return and self.input.text() and self.engines:
                win = self.window()
                if win and hasattr(win, 'ktools'):
                    # workaround to prevent windows getting stuck when opening urls
                    win.ktools.skip_focus_restore = True
                
                webbrowser.open(self.engines[self.cur_idx][1] + urllib.parse.quote(self.input.text()))
                
                if win:
                    if hasattr(win, 'ktools'):
                        win.ktools.toggle_plugin("kshell")
                    elif hasattr(win, 'hide_anim'):
                        win.hide_anim()
                    else:
                        win.hide()
                return True
        return False


class Plugin:
    def __init__(self, ktools):
        self.ktools = ktools
        self.name = "kshelladdon_search"
        self.config_path = os.path.join(os.path.dirname(__file__), "kshelladdon_ksearch.json")
        self.config = {}
        
        self._load_config()
        self.widget = None
        self._unloaded = False
        QTimer.singleShot(200, self.register)

    def get_actions(self):
        return []

    def update_theme(self):
        if self.widget and hasattr(self.widget, "update_display"):
            self.widget.update_display()

    def unload(self):
        self._unloaded = True
        if self.widget:
            kshell_plugin = self.ktools.plugins.get("kshell")
            if kshell_plugin and hasattr(kshell_plugin, "shell") and kshell_plugin.shell:
                kshell_plugin.shell.unregister_tab("search")
                
            try:
                self.widget.deleteLater()
            except Exception:
                pass
            self.widget = None

    def _load_config(self):
        default_engines = [
            ("google", "https://google.com/search?q="), 
            ("yandex", "https://yandex.ru/search/?text="), 
            ("youtube", "https://youtube.com/results?search_query="), 
            ("github", "https://github.com/search?q=")
        ]
        
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    engines = []
                    for item in data.get("engines", []):
                        if isinstance(item, list) and len(item) == 2:
                            engines.append(tuple(item))
                        elif isinstance(item, dict) and "name" in item and "url" in item:
                            engines.append((item["name"], item["url"]))
                    self.config["engines"] = engines if engines else default_engines
            except Exception as e:
                print(f"ksearch: failed to load config: {e}")
                self.config["engines"] = default_engines
        else:
            self.config["engines"] = default_engines
            self._save_config()

    def _save_config(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"ksearch: failed to save config {e}")

    def register(self):
        if getattr(self, "_unloaded", False):
            return
        kshell_plugin = self.ktools.plugins.get("kshell")
        if kshell_plugin and hasattr(kshell_plugin, "shell") and kshell_plugin.shell:
            if not self.widget:
                self.widget = SearchTab(self.config)
                kshell_plugin.shell.register_tab("search", "search", self.widget)
        else:
            QTimer.singleShot(200, self.register)

    def open_config(self):
        if not os.path.exists(self.config_path):
            self._save_config()
        subprocess.Popen(["open", "-e", self.config_path])