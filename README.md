# JetBrains IDE Manager for Omarchy

A standalone, native Quickshell bar widget and manager panel for JetBrains IDEs in [Omarchy](https://omarchy.org/).

**100% self-standing — does NOT require JetBrains Toolbox app.**

![Preview](assets/jetbrains.svg)

## Features

- **Status Bar Integration**: Clean, crisp JetBrains vector icon matching Omarchy bar dimensions and theme.
- **Direct Official JetBrains Releases API**: Live catalogue of official JetBrains IDEs directly from JetBrains Data Services.
- **1-Click Download & Install**: Downloads official Linux archives, extracts them to `~/.local/share/JetBrains/apps/`, symlinks launcher binaries into `~/.local/bin/`, and automatically registers `.desktop` application shortcuts.
- **Seamless 1-Click Updates**: Detects new IDE releases and updates installed tools in place.
- **Recent Projects Discovery**: Automatically surfaces recent projects across JetBrains IDEs and dev folders for instant 1-click launching.
- **Keyboard & Mouse Navigation**: Full support for arrow keys ($\uparrow$/$\downarrow$), `Enter` to launch/install, `Esc` to close, and `r` to refresh.
- **Zero Daemon Overhead**: No background electron or multiplatform GUI processes eating memory.

## Supported JetBrains Products

- **RustRover** (`RR`)
- **WebStorm** (`WS`)
- **IntelliJ IDEA Ultimate** (`IIU`) & **Community** (`IIC`)
- **PyCharm Professional** (`PCP`) & **Community** (`PCC`)
- **CLion** (`CL`)
- **GoLand** (`GO`)
- **Rider** (`RD`)
- **DataGrip** (`DG`)
- **PhpStorm** (`PS`)
- **RubyMine** (`RM`)

## Installation

1. Copy or clone this folder into your Omarchy plugins directory:
   ```bash
   git clone <repo-url> ~/.config/omarchy/plugins/jetbrains.toolbox
   ```

2. Add `{"id": "jetbrains.toolbox"}` to your bar layout in `~/.config/omarchy/shell.json`:
   ```json
   {
     "bar": {
       "layout": {
         "right": [
           { "id": "jetbrains.toolbox" }
         ]
       }
     }
   }
   ```

3. (Optional) Bind it to the Omarchy command menu in `~/.config/omarchy/extensions/omarchy-menu.jsonc`:
   ```jsonc
   {
     "jetbrains-toolbox": {
       "icon": "",
       "label": "JetBrains IDEs",
       "description": "Manage JetBrains IDEs & projects",
       "action": "omarchy-shell jetbrains.toolbox toggle"
     }
   }
   ```

## License

MIT
