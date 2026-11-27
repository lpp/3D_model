import FreeCAD as App
import Part

# ─── Параметры (мм) ────────────────────────────────────────────────
STEM_SIDE     = 9.5
STEM_HEIGHT   = 2.5
CAP_SIDE      = 15
CAP_HEIGHT    = 3.0
CAVITY_RADIUS = 2.5
CAVITY_DEPTH  = 1.0
ROUND_RADIUS  = 2.0

# ─── Параметры паза ────────────────────────────────────────────────
SLOT_WIDTH = 1.0   # ширина паза (радиально, от поверхности ножки наружу)
SLOT_DEPTH = 0.8   # глубина паза (вертикально, вниз в шляпку)

# ─── Документ ──────────────────────────────────────────────────────
doc = App.newDocument("LenovoU410_Foot")

# 1. Шляпка со скруглённым низом
cap = Part.makeBox(CAP_SIDE, CAP_SIDE, CAP_HEIGHT,
                    App.Vector(-CAP_SIDE/2, -CAP_SIDE/2, 0.0))
bottom_edges = [e for e in cap.Edges
                if abs(e.Vertexes[0].Point.z) < 1e-6
                and abs(e.Vertexes[1].Point.z) < 1e-6]
cap_rounded = cap.makeFillet(ROUND_RADIUS, bottom_edges)

# 2. Ножка сверху
stem = Part.makeBox(STEM_SIDE, STEM_SIDE, STEM_HEIGHT,
                     App.Vector(-STEM_SIDE/2, -STEM_SIDE/2, CAP_HEIGHT))

# 3. Объединение
body = cap_rounded.fuse(stem).removeSplitter()

# 4. Цилиндрическая полость
start_z = CAP_HEIGHT + STEM_HEIGHT - CAVITY_DEPTH
cavity = Part.makeCylinder(CAVITY_RADIUS, CAVITY_DEPTH,
                            App.Vector(0, 0, start_z), App.Vector(0, 0, 1))
body = body.cut(cavity)

# 5. Паз-канавка вокруг ножки, вырезанная в шляпке
inner_size = STEM_SIDE - 2 * SLOT_DEPTH         # внутренняя граница = поверхность ножки
outer_size = STEM_SIDE + 2 * SLOT_WIDTH         # внешняя граница = +0.4 мм наружу

outer_box = Part.makeBox(outer_size, outer_size, SLOT_DEPTH,
                          App.Vector(-outer_size/2, -outer_size/2,
                                     CAP_HEIGHT))
inner_box = Part.makeBox(inner_size, inner_size, SLOT_DEPTH,
                          App.Vector(-inner_size/2, -inner_size/2,
                                     CAP_HEIGHT))
slot = outer_box.cut(inner_box)                 # кольцевая рамка
body = body.cut(slot)

foot = body.removeSplitter()

# ─── Объект в документе ────────────────────────────────────────────
obj = doc.addObject("Part::Feature", "Foot")
obj.Shape = foot
doc.recompute()

# ─── Проверки ──────────────────────────────────────────────────────
if CAP_HEIGHT - SLOT_DEPTH < ROUND_RADIUS:
    App.Console.PrintWarning("⚠ Паз может задеть зону скругления.\n")
if outer_size / 2 >= CAP_SIDE / 2 - ROUND_RADIUS:
    App.Console.PrintWarning("⚠ Паз выходит на скруглённый край шляпки.\n")

print(f"Валидна: {foot.isValid()}, объём: {foot.Volume:.2f} мм³")

# ─── Экспорт в STL (по желанию) ────────────────────────────────────
# import Mesh
# Mesh.export([obj], "/tmp/LenovoU410_foot.stl")
