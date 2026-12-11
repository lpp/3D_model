import FreeCAD as App
import Part
import math

# ============================================================
# ПАРАМЕТРЫ
# ============================================================
OUTER_DIAMETER = 123.0      # наружный диаметр кольца, мм
INNER_DIAMETER = 105.0      # внутренний диаметр кольца, мм
THICKNESS = 2.0             # толщина кольца, мм

MAGNET_DIAMETER = 6.0       # диаметр углубления под магнит, мм
MAGNET_DEPTH = 1.0          # глубина углубления, мм
MAGNET_ANGLES = [0.0, 120.0, 240.0]  # углы расположения

# Средний радиус кольца (по центру стенки)
R_MEAN = (OUTER_DIAMETER + INNER_DIAMETER) / 4.0  # = (R_out + R_in)/2
# ============================================================
# СОЗДАНИЕ ДОКУМЕНТА
# ============================================================
doc = App.newDocument("RingWithMagnets")

# ============================================================
# КОЛЬЦО (цилиндр с отверстием)
# ============================================================
outer_cyl = Part.makeCylinder(
    OUTER_DIAMETER / 2.0,
    THICKNESS,
    App.Vector(0, 0, 0),
    App.Vector(0, 0, 1)
)

inner_cyl = Part.makeCylinder(
    INNER_DIAMETER / 2.0,
    THICKNESS + 2.0,          # чуть длиннее для чистого вырезания
    App.Vector(0, 0, -1.0),
    App.Vector(0, 0, 1)
)

ring = outer_cyl.cut(inner_cyl)

# ============================================================
# УГЛУБЛЕНИЯ ПОД МАГНИТЫ
# ============================================================
cutters = []
for angle_deg in MAGNET_ANGLES:
    a = math.radians(angle_deg)
    x = R_MEAN * math.cos(a)
    y = R_MEAN * math.sin(a)

    # Цилиндр-вырез: верх на уровне z = THICKNESS, глубина MAGNET_DEPTH
    cutter = Part.makeCylinder(
        MAGNET_DIAMETER / 2.0,
        MAGNET_DEPTH,
        App.Vector(x, y, THICKNESS - MAGNET_DEPTH),
        App.Vector(0, 0, 1)
    )
    cutters.append(cutter)

# Объединение всех вырезов и вычитание из кольца
for cutter in cutters:
    ring = ring.cut(cutter)

# ============================================================
# ФИНАЛЬНЫЙ ОБЪЕКТ В ДОКУМЕНТЕ
# ============================================================
obj = doc.addObject("Part::Feature", "Ring")
obj.Shape = ring

# Красивый вид
obj.ViewObject.ShapeColor = (0.75, 0.75, 0.78)
obj.ViewObject.LineColor = (0.2, 0.2, 0.2)

doc.recompute()

# Подгонка вида
try:
    import FreeCADGui
    FreeCADGui.ActiveDocument.ActiveView.fitAll()
    FreeCADGui.ActiveDocument.ActiveView.viewAxonometric()
except Exception:
    pass
