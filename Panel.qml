import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Ui
import "Model.js" as Model

Panel {
  id: root
  moduleName: "jetbrains.toolbox"
  ipcTarget: "jetbrains.toolbox"
  manageIpc: false

  property Item anchorItem: null
  property QtObject hostWidget: null

  property string focusSection: "installed"
  property int itemIndex: 0
  property bool cursorActive: false

  readonly property color foreground: bar ? bar.foreground : Color.foreground
  readonly property color urgent: bar ? bar.urgent : Color.urgent
  readonly property color dim: Qt.darker(foreground, 1.55)
  readonly property string fontFamily: bar ? bar.fontFamily : Style.font.family

  function ensureCursor() {
    if (toolbox.installedTools.length > 0) {
      if (focusSection !== "installed" && focusSection !== "projects" && focusSection !== "catalog") {
        focusSection = "installed"
        itemIndex = 0
      }
    } else if (toolbox.recentProjects.length > 0) {
      if (focusSection !== "projects" && focusSection !== "catalog") {
        focusSection = "projects"
        itemIndex = 0
      }
    } else {
      focusSection = "catalog"
      if (itemIndex >= toolbox.catalog.length) itemIndex = 0
    }
  }

  function totalItemsInSection(section) {
    if (section === "installed") return toolbox.installedTools.length
    if (section === "projects") return toolbox.recentProjects.length
    if (section === "catalog") return toolbox.catalog.length
    return 0
  }

  function moveCursor(dx, dy) {
    cursorActive = true
    ensureCursor()
    if (dy === 0) return

    var count = totalItemsInSection(focusSection)
    if (dy > 0) {
      if (itemIndex + 1 < count) {
        itemIndex++
      } else {
        if (focusSection === "installed") {
          if (toolbox.recentProjects.length > 0) {
            focusSection = "projects"
            itemIndex = 0
          } else if (toolbox.catalog.length > 0) {
            focusSection = "catalog"
            itemIndex = 0
          }
        } else if (focusSection === "projects") {
          if (toolbox.catalog.length > 0) {
            focusSection = "catalog"
            itemIndex = 0
          }
        }
      }
    } else if (dy < 0) {
      if (itemIndex > 0) {
        itemIndex--
      } else {
        if (focusSection === "catalog") {
          if (toolbox.recentProjects.length > 0) {
            focusSection = "projects"
            itemIndex = Math.max(0, toolbox.recentProjects.length - 1)
          } else if (toolbox.installedTools.length > 0) {
            focusSection = "installed"
            itemIndex = Math.max(0, toolbox.installedTools.length - 1)
          }
        } else if (focusSection === "projects") {
          if (toolbox.installedTools.length > 0) {
            focusSection = "installed"
            itemIndex = Math.max(0, toolbox.installedTools.length - 1)
          }
        }
      }
    }
  }

  function activateCursor() {
    cursorActive = true
    ensureCursor()
    if (focusSection === "installed") {
      if (itemIndex >= 0 && itemIndex < toolbox.installedTools.length) {
        toolbox.launchTool(toolbox.installedTools[itemIndex])
        root.close()
      }
    } else if (focusSection === "projects") {
      if (itemIndex >= 0 && itemIndex < toolbox.recentProjects.length) {
        toolbox.openProject(toolbox.recentProjects[itemIndex])
        root.close()
      }
    } else if (focusSection === "catalog") {
      if (itemIndex >= 0 && itemIndex < toolbox.catalog.length) {
        var item = toolbox.catalog[itemIndex]
        if (item.installed) {
          toolbox.launch(item.cmd)
          root.close()
        } else {
          toolbox.install(item.code)
        }
      }
    }
  }

  onOpenedChanged: if (opened) {
    cursorActive = false
    ensureCursor()
    if (panelFlick) panelFlick.contentY = 0
    toolbox.refresh()
    Qt.callLater(function() { keyCatcher.forceActiveFocus() })
  }

  Service {
    id: toolbox
    settings: root.settings
  }

  IpcHandler {
    target: root.ipcTarget
    function open(): void { root.open() }
    function close(): void { root.close() }
    function show(): void { root.open() }
    function hide(): void { root.close() }
    function toggle(): void { root.toggle() }
    function refresh(): string { toolbox.refresh(); return "ok" }
    function status(): string { return toolbox.statusText }
  }

  KeyboardPanel {
    id: panel
    anchorItem: root.anchorItem || root
    owner: root
    bar: root.bar
    open: root.opened
    focusTarget: keyCatcher
    contentWidth: panel.fittedContentWidth(Style.space(420))
    contentHeight: panel.fittedContentHeight(column.implicitHeight, Style.space(640))

    PanelKeyCatcher {
      id: keyCatcher
      anchors.fill: parent

      onMoveRequested: function(dx, dy) {
        root.moveCursor(dx, dy)
      }
      onActivateRequested: root.activateCursor()
      onCloseRequested: root.close()
      onTabRequested: function(direction) { root.switchPanel(direction) }
      onTextKey: function(t) {
        if (t === "r" || t === "R") toolbox.refresh()
      }

      Flickable {
        id: panelFlick
        anchors.fill: parent
        contentWidth: width
        contentHeight: column.implicitHeight
        clip: true
        boundsBehavior: Flickable.StopAtBounds
        flickableDirection: Flickable.VerticalFlick
        interactive: contentHeight > height
        ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

        Column {
          id: column
          width: panelFlick.width
          spacing: Style.space(12)

          // ---------- Hero: JetBrains logo · title · refresh ----------
          PanelHero {
            id: hero
            width: parent.width
            title: "JetBrains IDEs"
            meta: toolbox.statusText || "Standalone IDE & Project Manager"
            foreground: root.foreground
            fontFamily: root.fontFamily

            iconComponent: Component {
              JetBrainsIcon {
                iconSize: Style.font.display
              }
            }

            trailingControl: Component {
              Button {
                text: toolbox.refreshing ? "Checking…" : "Refresh"
                iconText: "󰑐"
                iconSpinning: toolbox.refreshing
                bordered: true
                foreground: root.foreground
                fontFamily: root.fontFamily
                fontSize: Style.font.caption
                onClicked: toolbox.refresh()
              }
            }
          }

          // Active Download / Install Progress Box
          BorderSurface {
            visible: toolbox.installingCode !== ""
            width: parent.width
            implicitHeight: installBoxCol.implicitHeight + Style.spacing.md * 2
            color: Style.hoverFillFor(root.foreground, Color.accent)
            borderSpec: Border.controlSpec("normal", root.foreground, Color.accent)
            radius: Style.cornerRadius

            ColumnLayout {
              id: installBoxCol
              anchors.left: parent.left
              anchors.right: parent.right
              anchors.verticalCenter: parent.verticalCenter
              anchors.margins: Style.spacing.md
              spacing: Style.space(6)

              RowLayout {
                Layout.fillWidth: true
                Text {
                  text: "󰇚"
                  color: Color.accent
                  font.family: root.fontFamily
                  font.pixelSize: Style.font.body
                }
                Text {
                  Layout.fillWidth: true
                  text: toolbox.installMessage || "Installing..."
                  color: root.foreground
                  font.family: root.fontFamily
                  font.pixelSize: Style.font.body
                  font.bold: true
                  elide: Text.ElideRight
                }
                Text {
                  text: toolbox.installProgress + "%"
                  color: Color.accent
                  font.family: root.fontFamily
                  font.pixelSize: Style.font.caption
                  font.bold: true
                }
              }

              Rectangle {
                Layout.fillWidth: true
                height: Style.space(4)
                radius: height / 2
                color: Qt.darker(root.foreground, 2.5)

                Rectangle {
                  anchors.left: parent.left
                  anchors.top: parent.top
                  anchors.bottom: parent.bottom
                  width: parent.width * (Math.max(5, toolbox.installProgress) / 100.0)
                  radius: height / 2
                  color: Color.accent
                  Behavior on width { NumberAnimation { duration: 150 } }
                }
              }
            }
          }

          // Error notification if any
          BorderSurface {
            visible: toolbox.lastError !== ""
            width: parent.width
            implicitHeight: errorText.implicitHeight + Style.spacing.md * 2
            color: Qt.rgba(root.urgent.r, root.urgent.g, root.urgent.b, 0.12)
            borderSpec: Border.flat(Qt.rgba(root.urgent.r, root.urgent.g, root.urgent.b, 0.4), 1)
            radius: Style.cornerRadius

            Text {
              id: errorText
              anchors.left: parent.left
              anchors.right: parent.right
              anchors.verticalCenter: parent.verticalCenter
              anchors.margins: Style.spacing.md
              text: toolbox.lastError
              color: root.urgent
              font.family: root.fontFamily
              font.pixelSize: Style.font.caption
              wrapMode: Text.WordWrap
            }
          }

          // ---------- Installed IDEs Section ----------
          Column {
            id: installedSection
            visible: toolbox.installedTools.length > 0
            width: parent.width
            spacing: Style.space(6)

            PanelSectionHeader {
              text: "INSTALLED IDES (" + toolbox.installedTools.length + ")"
              foreground: root.foreground
              fontFamily: root.fontFamily
            }

            Repeater {
              model: toolbox.installedTools

              CursorSurface {
                id: toolRow
                required property var modelData
                required property int index

                width: installedSection.width
                implicitHeight: rowLayout.implicitHeight + Style.spacing.rowPaddingX
                hasCursor: root.cursorActive && root.focusSection === "installed" && root.itemIndex === index
                foreground: root.foreground

                MouseArea {
                  anchors.fill: parent
                  hoverEnabled: true
                  cursorShape: Qt.PointingHandCursor
                  onEntered: {
                    root.cursorActive = true
                    root.focusSection = "installed"
                    root.itemIndex = toolRow.index
                  }
                  onClicked: {
                    toolbox.launchTool(toolRow.modelData)
                    root.close()
                  }
                }

                RowLayout {
                  id: rowLayout
                  anchors.left: parent.left
                  anchors.right: parent.right
                  anchors.verticalCenter: parent.verticalCenter
                  anchors.leftMargin: Style.space(10)
                  anchors.rightMargin: Style.space(10)
                  spacing: Style.space(10)

                  Item {
                    id: toolIconBox
                    width: Style.font.display
                    height: Style.font.display
                    Layout.alignment: Qt.AlignVCenter

                    Image {
                      id: toolImg
                      anchors.fill: parent
                      source: Model.toolIcon(toolRow.modelData.id, toolRow.modelData.code, toolRow.modelData.iconPath)
                      sourceSize.width: Style.font.display * 2
                      sourceSize.height: Style.font.display * 2
                      fillMode: Image.PreserveAspectFit
                      smooth: true
                      mipmap: true
                      asynchronous: true
                      visible: status === Image.Ready
                    }

                    Text {
                      anchors.centerIn: parent
                      visible: toolImg.status !== Image.Ready
                      text: toolRow.modelData.glyph || Model.toolGlyph(toolRow.modelData.id)
                      color: Color.accent
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.title
                    }
                  }

                  ColumnLayout {
                    Layout.fillWidth: true
                    spacing: Style.space(1)

                    Text {
                      Layout.fillWidth: true
                      text: toolRow.modelData.name || "JetBrains Tool"
                      color: root.foreground
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.body
                      font.bold: true
                      elide: Text.ElideRight
                    }

                    Text {
                      Layout.fillWidth: true
                      text: (toolRow.modelData.version ? "v" + toolRow.modelData.version + "  ·  " : "") + (toolRow.modelData.desc || "Ready to launch")
                      color: root.dim
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.caption
                      elide: Text.ElideRight
                    }
                  }

                  Row {
                    spacing: Style.space(4)
                    Layout.alignment: Qt.AlignVCenter

                    PanelActionButton {
                      iconText: "󰐊"
                      foreground: root.foreground
                      fontFamily: root.fontFamily
                      onClicked: {
                        toolbox.launchTool(toolRow.modelData)
                        root.close()
                      }
                    }

                    PanelActionButton {
                      iconText: "󰩺"
                      foreground: root.urgent
                      fontFamily: root.fontFamily
                      onClicked: toolbox.uninstall(toolRow.modelData.code)
                    }
                  }
                }
              }
            }
          }

          // ---------- Recent Projects ----------
          PanelSeparator {
            visible: toolbox.recentProjects.length > 0
            foreground: root.foreground
          }

          Column {
            id: projectsSection
            visible: toolbox.recentProjects.length > 0
            width: parent.width
            spacing: Style.space(6)

            PanelSectionHeader {
              text: "RECENT PROJECTS"
              foreground: root.foreground
              fontFamily: root.fontFamily
            }

            Repeater {
              model: toolbox.recentProjects

              CursorSurface {
                id: projRow
                required property var modelData
                required property int index

                width: projectsSection.width
                implicitHeight: projLayout.implicitHeight + Style.spacing.rowPaddingX
                hasCursor: root.cursorActive && root.focusSection === "projects" && root.itemIndex === index
                foreground: root.foreground

                MouseArea {
                  anchors.fill: parent
                  hoverEnabled: true
                  cursorShape: Qt.PointingHandCursor
                  onEntered: {
                    root.cursorActive = true
                    root.focusSection = "projects"
                    root.itemIndex = projRow.index
                  }
                  onClicked: {
                    toolbox.openProject(projRow.modelData)
                    root.close()
                  }
                }

                RowLayout {
                  id: projLayout
                  anchors.left: parent.left
                  anchors.right: parent.right
                  anchors.verticalCenter: parent.verticalCenter
                  anchors.leftMargin: Style.space(10)
                  anchors.rightMargin: Style.space(10)
                  spacing: Style.space(10)

                  Item {
                    id: projIconBox
                    width: Style.font.heading
                    height: Style.font.heading
                    Layout.alignment: Qt.AlignVCenter

                    Image {
                      id: projImg
                      anchors.fill: parent
                      source: Model.projectIcon(projRow.modelData)
                      sourceSize.width: Style.font.heading * 2
                      sourceSize.height: Style.font.heading * 2
                      fillMode: Image.PreserveAspectFit
                      smooth: true
                      mipmap: true
                      asynchronous: true
                      visible: status === Image.Ready && source != ""
                    }

                    Text {
                      anchors.centerIn: parent
                      visible: !projImg.visible
                      text: projRow.modelData.glyph || ""
                      color: Color.accent
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.heading
                    }
                  }

                  ColumnLayout {
                    Layout.fillWidth: true
                    spacing: Style.space(1)

                    Text {
                      Layout.fillWidth: true
                      text: projRow.modelData.name || "Project"
                      color: root.foreground
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.body
                      font.bold: true
                      elide: Text.ElideRight
                    }

                    Text {
                      Layout.fillWidth: true
                      text: Model.cleanPath(projRow.modelData.path, toolbox.home)
                      color: root.dim
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.caption
                      elide: Text.ElideRight
                    }
                  }

                  Text {
                    text: projRow.modelData.ide || ""
                    color: root.dim
                    font.family: root.fontFamily
                    font.pixelSize: Style.font.caption
                    Layout.alignment: Qt.AlignVCenter
                  }
                }
              }
            }
          }

          // ---------- Standalone IDE Catalogue & Download ----------
          PanelSeparator {
            foreground: root.foreground
          }

          Column {
            id: catalogSection
            width: parent.width
            spacing: Style.space(6)

            PanelSectionHeader {
              text: "JETBRAINS IDES CATALOGUE"
              foreground: root.foreground
              fontFamily: root.fontFamily
            }

            Repeater {
              model: toolbox.catalog

              CursorSurface {
                id: catRow
                required property var modelData
                required property int index

                width: catalogSection.width
                implicitHeight: catLayout.implicitHeight + Style.spacing.rowPaddingX
                hasCursor: root.cursorActive && root.focusSection === "catalog" && root.itemIndex === index
                foreground: root.foreground

                MouseArea {
                  anchors.fill: parent
                  hoverEnabled: true
                  cursorShape: Qt.PointingHandCursor
                  onEntered: {
                    root.cursorActive = true
                    root.focusSection = "catalog"
                    root.itemIndex = catRow.index
                  }
                  onClicked: {
                    if (catRow.modelData.installed) {
                      toolbox.launch(catRow.modelData.cmd)
                      root.close()
                    } else {
                      toolbox.install(catRow.modelData.code)
                    }
                  }
                }

                RowLayout {
                  id: catLayout
                  anchors.left: parent.left
                  anchors.right: parent.right
                  anchors.verticalCenter: parent.verticalCenter
                  anchors.leftMargin: Style.space(10)
                  anchors.rightMargin: Style.space(10)
                  spacing: Style.space(10)

                  Item {
                    id: catIconBox
                    width: Style.font.display
                    height: Style.font.display
                    Layout.alignment: Qt.AlignVCenter

                    Image {
                      id: catImg
                      anchors.fill: parent
                      source: Model.toolIcon(catRow.modelData.id, catRow.modelData.code, catRow.modelData.iconPath)
                      sourceSize.width: Style.font.display * 2
                      sourceSize.height: Style.font.display * 2
                      fillMode: Image.PreserveAspectFit
                      smooth: true
                      mipmap: true
                      asynchronous: true
                      visible: status === Image.Ready
                    }

                    Text {
                      anchors.centerIn: parent
                      visible: catImg.status !== Image.Ready
                      text: catRow.modelData.glyph || Model.toolGlyph(catRow.modelData.id)
                      color: catRow.modelData.installed ? Color.accent : root.dim
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.title
                    }
                  }

                  ColumnLayout {
                    Layout.fillWidth: true
                    spacing: Style.space(1)

                    RowLayout {
                      spacing: Style.space(6)
                      Text {
                        text: catRow.modelData.name || ""
                        color: root.foreground
                        font.family: root.fontFamily
                        font.pixelSize: Style.font.body
                        font.bold: true
                        elide: Text.ElideRight
                      }
                      Text {
                        visible: catRow.modelData.latestVersion !== ""
                        text: "v" + catRow.modelData.latestVersion
                        color: root.dim
                        font.family: root.fontFamily
                        font.pixelSize: Style.font.caption
                      }
                    }

                    Text {
                      Layout.fillWidth: true
                      text: catRow.modelData.desc || ""
                      color: root.dim
                      font.family: root.fontFamily
                      font.pixelSize: Style.font.caption
                      elide: Text.ElideRight
                    }
                  }

                  // Action Button: Install / Update / Launch
                  Button {
                    Layout.alignment: Qt.AlignVCenter
                    text: catRow.modelData.hasUpdate ? "Update" : (catRow.modelData.installed ? "Launch" : "Install")
                    iconText: catRow.modelData.hasUpdate ? "󰚰" : (catRow.modelData.installed ? "󰐊" : "󰉍")
                    bordered: true
                    foreground: catRow.modelData.installed ? Color.accent : root.foreground
                    fontSize: Style.font.caption
                    fontFamily: root.fontFamily
                    onClicked: {
                      if (catRow.modelData.hasUpdate || !catRow.modelData.installed) {
                        toolbox.install(catRow.modelData.code)
                      } else {
                        toolbox.launch(catRow.modelData.cmd)
                        root.close()
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
