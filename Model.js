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
  if (id.indexOf("idea") !== -1) return "";
  if (id.indexOf("pycharm") !== -1) return "";
  if (id.indexOf("webstorm") !== -1) return "";
  if (id.indexOf("rustrover") !== -1) return "";
  if (id.indexOf("clion") !== -1) return "";
  if (id.indexOf("goland") !== -1) return "";
  if (id.indexOf("rider") !== -1) return "";
  if (id.indexOf("datagrip") !== -1) return "󰆼";
  if (id.indexOf("fleet") !== -1) return "󱂬";
  if (id.indexOf("phpstorm") !== -1) return "";
  if (id.indexOf("rubymine") !== -1) return "";
  if (id.indexOf("android") !== -1) return "";
  return "";
}
