import QtQuick
import QtQuick.Shapes
import qs.Commons

Item {
  id: root

  property color color: Color.foreground
  property real iconSize: Style.bar.iconCanvas

  width: iconSize
  height: iconSize
  implicitWidth: iconSize
  implicitHeight: iconSize

  Shape {
    id: shape
    anchors.fill: parent
    antialiasing: true
    layer.enabled: true
    layer.samples: 4

    // Outer rounded square frame
    ShapePath {
      strokeColor: root.color
      strokeWidth: Math.max(1.2, root.width * 0.085)
      fillColor: "transparent"
      capStyle: ShapePath.RoundCap
      joinStyle: ShapePath.RoundJoin

      startX: root.width * 0.22
      startY: root.height * 0.12
      PathLine { x: root.width * 0.78; y: root.height * 0.12 }
      PathArc { x: root.width * 0.88; y: root.height * 0.22; radiusX: root.width * 0.1; radiusY: root.height * 0.1 }
      PathLine { x: root.width * 0.88; y: root.height * 0.78 }
      PathArc { x: root.width * 0.78; y: root.height * 0.88; radiusX: root.width * 0.1; radiusY: root.height * 0.1 }
      PathLine { x: root.width * 0.22; y: root.height * 0.88 }
      PathArc { x: root.width * 0.12; y: root.height * 0.78; radiusX: root.width * 0.1; radiusY: root.height * 0.1 }
      PathLine { x: root.width * 0.12; y: root.height * 0.22 }
      PathArc { x: root.width * 0.22; y: root.height * 0.12; radiusX: root.width * 0.1; radiusY: root.height * 0.1 }
    }

    // Underscore cursor in lower left
    ShapePath {
      strokeColor: root.color
      strokeWidth: Math.max(1.4, root.width * 0.1)
      fillColor: "transparent"
      capStyle: ShapePath.RoundCap

      startX: root.width * 0.24
      startY: root.height * 0.74
      PathLine { x: root.width * 0.46; y: root.height * 0.74 }
    }

    // Letter 'J'
    ShapePath {
      strokeColor: root.color
      strokeWidth: Math.max(1.2, root.width * 0.085)
      fillColor: "transparent"
      capStyle: ShapePath.RoundCap
      joinStyle: ShapePath.RoundJoin

      startX: root.width * 0.24
      startY: root.height * 0.28
      PathLine { x: root.width * 0.38; y: root.height * 0.28 }
      PathMove { x: root.width * 0.34; y: root.height * 0.28 }
      PathLine { x: root.width * 0.34; y: root.height * 0.48 }
      PathArc { x: root.width * 0.24; y: root.height * 0.54; radiusX: root.width * 0.1; radiusY: root.height * 0.08 }
    }

    // Letter 'B'
    ShapePath {
      strokeColor: root.color
      strokeWidth: Math.max(1.2, root.width * 0.085)
      fillColor: "transparent"
      capStyle: ShapePath.RoundCap
      joinStyle: ShapePath.RoundJoin

      startX: root.width * 0.48
      startY: root.height * 0.58
      PathLine { x: root.width * 0.48; y: root.height * 0.28 }
      PathLine { x: root.width * 0.62; y: root.height * 0.28 }
      PathArc { x: root.width * 0.62; y: root.height * 0.43; radiusX: root.width * 0.12; radiusY: root.height * 0.075 }
      PathLine { x: root.width * 0.48; y: root.height * 0.43 }
      PathLine { x: root.width * 0.64; y: root.height * 0.43 }
      PathArc { x: root.width * 0.64; y: root.height * 0.58; radiusX: root.width * 0.13; radiusY: root.height * 0.075 }
      PathLine { x: root.width * 0.48; y: root.height * 0.58 }
    }
  }
}
