.pragma library

function parseStatus(raw) {
  if (!raw || typeof raw !== "string") {
    return { ok: false, lastError: "Empty response from Toolbox scanner" };
  }
  try {
    var data = JSON.parse(raw);
    if (!data || typeof data !== "object") {
      return { ok: false, lastError: "Invalid JSON response" };
    }
    return data;
  } catch (e) {
    return { ok: false, lastError: "JSON parse error: " + e.message };
  }
}

function cleanPath(path, home) {
  if (!path) return "";
  var str = String(path);
  if (home && str.indexOf(home) === 0) {
    return "~" + str.substring(home.length);
  }
  return str;
}

function toolGlyph(toolId) {
  var id = String(toolId || "").toLowerCase();
  if (id.indexOf("rustrover") !== -1 || id === "rr") return "";
  if (id.indexOf("webstorm") !== -1 || id === "ws") return "";
  if (id.indexOf("pycharm") !== -1 || id === "pcp" || id === "pcc") return "";
  if (id.indexOf("idea") !== -1 || id === "iiu" || id === "iic") return "";
  if (id.indexOf("clion") !== -1 || id === "cl") return "";
  if (id.indexOf("goland") !== -1 || id === "go") return "";
  if (id.indexOf("rider") !== -1 || id === "rd") return "";
  if (id.indexOf("datagrip") !== -1 || id === "dg") return "󰆼";
  if (id.indexOf("fleet") !== -1 || id === "fl") return "󱂬";
  if (id.indexOf("phpstorm") !== -1 || id === "ps") return "";
  if (id.indexOf("rubymine") !== -1 || id === "rm") return "";
  if (id.indexOf("android") !== -1 || id === "ai") return "";
  if (id.indexOf("aqua") !== -1 || id === "qa") return "";
  if (id.indexOf("dataspell") !== -1 || id === "ds") return "󰆼";
  if (id.indexOf("gateway") !== -1 || id === "gw") return "󰒍";
  return "";
}

function toolIcon(toolId, toolCode, explicitPath) {
  if (explicitPath && typeof explicitPath === "string" && explicitPath.length > 0) {
    if (explicitPath.indexOf("file://") === 0 || explicitPath.indexOf("qrc:/") === 0) {
      return explicitPath;
    }
    if (explicitPath.indexOf("/") === 0) {
      return "file://" + explicitPath;
    }
    return explicitPath;
  }

  var id = String(toolId || "").toLowerCase();
  var code = String(toolCode || "").toUpperCase();

  if (code === "RR" || id.indexOf("rustrover") !== -1) {
    return Qt.resolvedUrl("assets/icons/rustrover.svg");
  }
  if (code === "WS" || id.indexOf("webstorm") !== -1) {
    return Qt.resolvedUrl("assets/icons/webstorm.svg");
  }
  if (code === "IIU" || id.indexOf("idea-u") !== -1 || id.indexOf("idea-ultimate") !== -1 || id === "idea") {
    return Qt.resolvedUrl("assets/icons/idea-ultimate.svg");
  }
  if (code === "IIC" || id.indexOf("idea-c") !== -1 || id.indexOf("idea-community") !== -1 || id.indexOf("idea-ce") !== -1) {
    return Qt.resolvedUrl("assets/icons/idea-community.svg");
  }
  if (id.indexOf("idea") !== -1) {
    return Qt.resolvedUrl("assets/icons/idea.svg");
  }
  if (code === "PCP" || id.indexOf("pycharm-p") !== -1 || id.indexOf("pycharm-professional") !== -1) {
    return Qt.resolvedUrl("assets/icons/pycharm-professional.svg");
  }
  if (code === "PCC" || id.indexOf("pycharm-c") !== -1 || id.indexOf("pycharm-community") !== -1 || id.indexOf("pycharm-ce") !== -1) {
    return Qt.resolvedUrl("assets/icons/pycharm-community.svg");
  }
  if (id.indexOf("pycharm") !== -1) {
    return Qt.resolvedUrl("assets/icons/pycharm.svg");
  }
  if (code === "CL" || id.indexOf("clion") !== -1) {
    return Qt.resolvedUrl("assets/icons/clion.svg");
  }
  if (code === "GO" || id.indexOf("goland") !== -1) {
    return Qt.resolvedUrl("assets/icons/goland.svg");
  }
  if (code === "RD" || id.indexOf("rider") !== -1) {
    return Qt.resolvedUrl("assets/icons/rider.svg");
  }
  if (code === "DG" || id.indexOf("datagrip") !== -1) {
    return Qt.resolvedUrl("assets/icons/datagrip.svg");
  }
  if (code === "PS" || id.indexOf("phpstorm") !== -1) {
    return Qt.resolvedUrl("assets/icons/phpstorm.svg");
  }
  if (code === "RM" || id.indexOf("rubymine") !== -1) {
    return Qt.resolvedUrl("assets/icons/rubymine.svg");
  }
  if (code === "FL" || id.indexOf("fleet") !== -1) {
    return Qt.resolvedUrl("assets/icons/fleet.svg");
  }
  if (code === "AI" || id.indexOf("android") !== -1) {
    return Qt.resolvedUrl("assets/icons/android-studio.svg");
  }
  if (code === "GW" || id.indexOf("gateway") !== -1) {
    return Qt.resolvedUrl("assets/icons/gateway.svg");
  }
  if (code === "QA" || id.indexOf("aqua") !== -1) {
    return Qt.resolvedUrl("assets/icons/aqua.svg");
  }
  if (code === "DS" || id.indexOf("dataspell") !== -1) {
    return Qt.resolvedUrl("assets/icons/dataspell.svg");
  }
  if (id.indexOf("toolbox") !== -1) {
    return Qt.resolvedUrl("assets/icons/toolbox.svg");
  }

  return Qt.resolvedUrl("assets/icons/jetbrains.svg");
}

function projectIcon(project) {
  if (!project) return "";
  if (project.iconPath) {
    var p = String(project.iconPath);
    if (p.indexOf("file://") === 0) return p;
    if (p.indexOf("/") === 0) return "file://" + p;
    return p;
  }
  var ide = String(project.ide || "").toLowerCase();
  var name = String(project.name || "").toLowerCase();
  var path = String(project.path || "").toLowerCase();

  if (ide.indexOf("rust") !== -1 || path.indexOf("rust") !== -1) return Qt.resolvedUrl("assets/icons/rustrover.svg");
  if (ide.indexOf("webstorm") !== -1 || ide.indexOf("web") !== -1) return Qt.resolvedUrl("assets/icons/webstorm.svg");
  if (ide.indexOf("pycharm") !== -1 || ide.indexOf("python") !== -1) return Qt.resolvedUrl("assets/icons/pycharm.svg");
  if (ide.indexOf("idea") !== -1 || ide.indexOf("intellij") !== -1) return Qt.resolvedUrl("assets/icons/idea.svg");
  if (ide.indexOf("clion") !== -1 || ide.indexOf("c++") !== -1) return Qt.resolvedUrl("assets/icons/clion.svg");
  if (ide.indexOf("goland") !== -1 || ide.indexOf("go") !== -1) return Qt.resolvedUrl("assets/icons/goland.svg");
  if (ide.indexOf("rider") !== -1 || ide.indexOf(".net") !== -1) return Qt.resolvedUrl("assets/icons/rider.svg");
  if (ide.indexOf("datagrip") !== -1 || ide.indexOf("database") !== -1) return Qt.resolvedUrl("assets/icons/datagrip.svg");
  if (ide.indexOf("phpstorm") !== -1 || ide.indexOf("php") !== -1) return Qt.resolvedUrl("assets/icons/phpstorm.svg");
  if (ide.indexOf("rubymine") !== -1 || ide.indexOf("ruby") !== -1) return Qt.resolvedUrl("assets/icons/rubymine.svg");
  if (ide.indexOf("fleet") !== -1) return Qt.resolvedUrl("assets/icons/fleet.svg");
  if (ide.indexOf("android") !== -1) return Qt.resolvedUrl("assets/icons/android-studio.svg");

  return "";
}
