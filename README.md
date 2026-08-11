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
    Web search router addon for kshell.
</p>
<p align="center">
    <img src="https://img.shields.io/badge/python-3.12+-blue?style=flat-square" alt="Python">
    <img src="https://img.shields.io/badge/platform-macOS-lightgrey?style=flat-square" alt="Platform">
</p>

⠀

## What is ksearch?

`ksearch` is a lightning-fast web query router for your `kshell` dashboard. Instead of opening a browser, clicking the address bar, and typing, you simply summon the shell, type your query, and let `ksearch` dispatch it directly to your default browser. 

### Core Features
* **Multi-Engine**: Seamlessly toggle between search engines (Google, Yandex, YouTube, GitHub) using the `Tab` key.
* **Direct Routing**: Leverages Python's native `webbrowser` module to instantly construct and dispatch URL queries to your default browser, bypassing intermediate redirects.
* **Customizable Config**: Fully supports custom search endpoints via a local `.json` configuration.

⠀

## Screenshots section

<img src="ksearch.png" alt="Screenshot" width="600">

⠀

## How to Use (For Users)

1. Make sure you have the **kshell** plugin installed and enabled in `ktools` first, as `ksearch` mounts directly into its interface.
2. Download the `ksearch` `.zip` archive from the Releases page.
3. Open the **ktools Plugin Manager** from your menu bar and click **import plugins** to install it.
4. Hit `Cmd + Space` to open `kshell` and navigate to the `search` tab. 
5. Type your query, hit `Tab` to cycle through the available search engines, and press `Enter` to launch your browser.

### Adding Custom Search Engines

You can add your own search engines (like DuckDuckGo or Wikipedia) by editing the plugin's configuration file.

1. In the **ktools Plugin Manager**, click **open config.json** under `kshelladdon_search` (or edit `kshelladdon_ksearch.json` directly).
2. Locate the `"engines"` array. `ksearch` is smart enough to parse two different JSON structures. You can define a custom engine in either format:

**Format A (Array-based, compact):**
```json
{
    "engines": [
        ["google", "https://google.com/search?q="],
        ["duckduckgo", "https://duckduckgo.com/?q="]
    ]
}
```

**Format B (Object-based, readable):**
```json
{
    "engines": [
        {
            "name": "google",
            "url": "https://google.com/search?q="
        },
        {
            "name": "duckduckgo",
            "url": "https://duckduckgo.com/?q="
        }
    ]
}
```

3. Save the file and reload the plugin. 
*Note: Make sure your `url` string ends exactly where the search query should be injected.*

⠀

by kriaiss.
