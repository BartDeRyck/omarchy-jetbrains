import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import "Model.js" as Model

Item {
  id: root

  property var settings: ({})
  property string home: Quickshell.env("HOME")

  property bool installed: true
  property bool refreshing: false
  property var installedTools: []
  property var catalog: []
  property var recentProjects: []
  property string statusText: ""
  property string lastError: ""

  property string installingCode: ""
  property int installProgress: 0
  property string installMessage: ""
  readonly property bool isBusy: installProcess.running || statusProcess.running

  readonly property int refreshIntervalSec: intSetting("refreshIntervalSec", 30, 5, 600)
  readonly property string managerPath: Qt.resolvedUrl("manager.py").toString().replace(/^file:\/\//, "")

  function setting(name, fallback) {
    var value = settings ? settings[name] : undefined
    return value === undefined || value === null ? fallback : value
  }

  function intSetting(name, fallback, min, max) {
    var n = parseInt(String(setting(name, fallback)), 10)
    if (!isFinite(n)) n = fallback
    if (n < min) n = min
    if (n > max) n = max
    return n
  }

  function refresh() {
    if (statusProcess.running) return
    refreshing = true
    statusProcess.command = ["python3", managerPath, "status"]
    statusProcess.running = true
  }

  function install(code) {
    if (!code || isBusy) return
    installingCode = code
    installProgress = 5
    installMessage = "Starting installation..."
    lastError = ""
    installProcess.command = ["python3", managerPath, "install", code]
    installProcess.running = true
  }

  function uninstall(code) {
    if (!code || isBusy) return
    lastError = ""
    installProcess.command = ["python3", managerPath, "uninstall", code]
    installProcess.running = true
  }

  function launch(cmd) {
    if (!cmd) return
    Quickshell.execDetached(["uwsm-app", "--", cmd])
  }

  function launchTool(tool) {
    if (!tool) return
    var cmd = tool.launchCommand || tool.cmd || tool.installLocation || tool.id
    if (!cmd) return
    Quickshell.execDetached(["uwsm-app", "--", cmd])
  }

  function openProject(project, toolCmd) {
    if (!project || !project.path) return
    if (toolCmd) {
      Quickshell.execDetached(["uwsm-app", "--", toolCmd, project.path])
    } else if (installedTools.length > 0 && installedTools[0].launchCommand) {
      Quickshell.execDetached(["uwsm-app", "--", installedTools[0].launchCommand, project.path])
    } else {
      Quickshell.execDetached(["xdg-open", project.path])
    }
  }

  function applyStatus(raw) {
    var parsed = Model.parseStatus(raw)
    if (!parsed.ok) {
      lastError = parsed.lastError || "Failed to parse JetBrains status"
      return
    }
    installedTools = parsed.installedTools || []
    catalog = parsed.catalog || []
    recentProjects = parsed.recentProjects || []
    statusText = String(parsed.statusText || "")
    lastError = ""
  }

  function handleInstallOutput(line) {
    var str = String(line || "").trim()
    if (!str) return
    try {
      var data = JSON.parse(str)
      if (data.type === "progress") {
        if (typeof data.percent === "number") installProgress = data.percent
        if (data.message) installMessage = data.message
      } else if (data.ok === false) {
        lastError = data.error || "Action failed"
      }
    } catch (e) {
      if (str.indexOf("Error") !== -1 || str.indexOf("Failed") !== -1) {
        lastError = str
      }
    }
  }

  Timer {
    id: refreshTimer
    interval: root.refreshIntervalSec * 1000
    repeat: true
    running: true
    triggeredOnStart: true
    onTriggered: root.refresh()
  }

  Process {
    id: statusProcess
    running: false
    command: []
    stdout: StdioCollector {
      id: statusStdout
      waitForEnd: true
    }
    stderr: StdioCollector {
      id: statusStderr
      waitForEnd: true
    }
    onExited: function(exitCode) {
      root.refreshing = false
      var stdout = String(statusStdout.text || "")
      var stderr = String(statusStderr.text || "")
      if (exitCode === 0 && stdout) {
        root.applyStatus(stdout)
      } else {
        root.lastError = stderr || stdout || "Status scanner error"
      }
    }
  }

  Process {
    id: installProcess
    running: false
    command: []
    stdout: SplitParser {
      onRead: function(data) {
        root.handleInstallOutput(data)
      }
    }
    stderr: StdioCollector {
      id: installStderr
      waitForEnd: true
    }
    onExited: function(exitCode) {
      root.installingCode = ""
      root.installProgress = 0
      root.installMessage = ""
      if (exitCode !== 0 && !root.lastError) {
        root.lastError = String(installStderr.text || "Operation failed")
      }
      root.refresh()
    }
  }
}
