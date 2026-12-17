<div align="center">
    <pre>
    __                                          .__     
    |  | __  ______ ____ _____ _______   ____  |  |__  
    |  |/ / /  ___// __ \\__  \\_  __ \_/ ___\ |  |  \ 
    |    <  \___ \\  ___/ / __ \|  | \/\  \___ |   Y  \
    |__|_ \/____  >\___  >____  /__|    \___  >|___|  /
        \/     \/     \/     \/            \/      \/ 
    </pre>
</div>
<p align="center">
    Tab-switched web search bar tab for kshell.
</p>
<p align="center">
    <img src="https://img.shields.io/badge/python-3.9+-blue?style=flat-square" alt="Python">
    <img src="https://img.shields.io/badge/platform-macOS-lightgrey?style=flat-square" alt="Platform">
    <img src="https://img.shields.io/badge/ktools-2.0.0+-brightgreen?style=flat-square" alt="ktools">
</p>

⠀

## What is ksearch?
ksearch is a `kshell` tab plugin providing a single-line web search bar where you can cycle engines with `Tab` and open results directly in your browser.

## Screenshots section

<div align="center">
<table>
  <tr>
    <td align="center"><b>Light Mode</b><br><img src="ksearch_light.png" alt="Light Mode" width="420"></td>
    <td align="center"><b>Dark Mode</b><br><img src="ksearch_dark.png" alt="Dark Mode" width="420"></td>
  </tr>
</table>
</div>

## Features
- **Instant Engine Switching:** Press `Tab` to cycle through `google`, `yandex`, `youtube`, `github`, or any custom engines you add.
- **Direct Browser Launch:** Submits queries straight into your default browser and closes `kshell` right away.
- **Custom Engines Config:** Open the configuration file from Plugin Manager (`open config`) to customize engines while keeping changes preserved across updates.

## How to Use (For Users)
1. Install both `kshell` and `kshelladdon_ksearch` into your ktools `plugins` directory and restart ktools.
2. Open `kshell` (`Alt + Space` by default) and switch to the `search` tab.
3. Type a query, press `Tab` to switch search engines, and press `Return` to open the search page in your default browser.
4. *(Optional)* Click `open config` under Plugin Manager -> `kshelladdon ksearch` to add or reorder entries in `kshelladdon_ksearch.json`:
   ```json
   {
       "engines": [
           ["google", "https://google.com/search?q="],
           ["yandex", "https://yandex.ru/search/?text="],
           ["youtube", "https://youtube.com/results?search_query="],
           ["github", "https://github.com/search?q="]
       ]
   }
   ```

---

## For Developers

### 1. Architecture & Implementation
`kshelladdon_ksearch` registers `SearchTab(QWidget)` into `kshell` with zero background workers or network calls of its own:

- **Tab Registration:** `Plugin.__init__` loads `kshelladdon_ksearch.json` and calls `QTimer.singleShot(200, self.register)`, retrying every `200 ms` until `ktools.plugins["kshell"].shell` is ready, then calls `shell.register_tab("search", "search", self.widget)`.
- **Search UI & Key Interception (`SearchTab`):** Displays a `48 px` `>{engine}` header (`QLabel`), `"change it on tab"` hint (`#SearchHint`), and a `450 px` `QLineEdit` with an `eventFilter()` installed on `self.input`:
  - `Qt.Key.Key_Tab`: Advances `cur_idx = (cur_idx + 1) % len(self.engines)` and updates the header text.
  - `Qt.Key.Key_Return`: When input text and `engines` are non-empty, sets `win.ktools.skip_focus_restore = True`, opens `engine_url + urllib.parse.quote(text)` via `webbrowser.open(...)`, and hides `kshell` via `win.ktools.toggle_plugin("kshell")` (falling back to `hide_anim()` / `hide()`).
- **Shell Integration Hooks:** `showEvent()` focuses `self.input` on `QTimer.singleShot(0, self.input.setFocus)`, `reset_search()` clears `self.input`, and `update_display()` triggers `style().unpolish/polish` + `update()`.

### 2. Configuration, Dependencies & Hooks
- **Manifest (`inf.json`):**
  - `name`: `"kshelladdon ksearch"`
  - `ktools_version`: `"2.0.0"`
  - `preserve`: `["kshelladdon_ksearch.json"]`
  - `settings`: `["open config"]`
  - `dependencies`: `[]` (uses standard library `webbrowser` and `urllib.parse`)
- **Config Parsing (`kshelladdon_ksearch.json`):** Stored in the plugin directory. `_load_config()` reads `"engines"` entries formatted either as 2-item arrays `["name", "url"]` or `{"name": ..., "url": ...}` objects, falling back to Google, Yandex, YouTube, and GitHub defaults if missing, empty, or malformed.
- **`settings` Callback (`open_config()`):** Creates `kshelladdon_ksearch.json` if missing and launches `subprocess.Popen(["open", "-e", self.config_path])`.
- **Lifecycle & Cleanup (`unload()`):** `get_actions()` returns `[]`. `update_theme()` forwards to `self.widget.update_display()`. `unload()` sets `_unloaded = True`, unregisters `"search"` from `kshell.shell`, calls `self.widget.deleteLater()`, and clears `self.widget`.
