# JetBrains IDE Manager for Omarchy

A standalone, native Quickshell bar widget and manager panel for JetBrains IDEs in [Omarchy](https://omarchy.org/).

**100% self-standing — does NOT require the JetBrains Toolbox app.**

![Preview](assets/jetbrains.svg)

## Features

- **Status Bar Integration**: Clean, minimal JetBrains vector icon matching Omarchy bar dimensions and active theme colors.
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

Install directly using the Omarchy plugin manager:

```bash
omarchy plugin add https://github.com/BartDeRyck/omarchy-jetbrains.git --enable
```

*(This automatically clones, validates, and adds the widget to your status bar).*

### (Optional) Omarchy Menu Integration

To open the panel from the Omarchy command menu (`SUPER + SPACE`), add an entry to `~/.config/omarchy/extensions/omarchy-menu.jsonc`:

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

## Updating

Update the plugin to the latest release:

```bash
omarchy plugin update jetbrains.toolbox
```

## Uninstallation

To remove the plugin from Omarchy:

```bash
omarchy plugin remove jetbrains.toolbox
```

*(This automatically disables the widget, removes it from your status bar, and cleans up the plugin directory).*

### Optional: Remove Downloaded IDEs

If you also wish to delete installed IDE binaries and cached downloads:

```bash
rm -rf ~/.local/share/JetBrains/apps ~/.cache/jetbrains-downloads
rm -f ~/.local/share/applications/jetbrains-*.desktop
```

## License

MIT
