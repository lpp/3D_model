import FreeCAD
import Part
import math

# Создаем новый документ
doc = FreeCAD.newDocument("Ventilation_Grille")
Base = FreeCAD.Base

# ==========================================
# 1. БАЗОВЫЕ ПАРАМЕТРЫ
# ==========================================
outer_radius = 61.5       # Наружный радиус (125 / 2)
rim_thickness = 1.6       # Толщина бортика
inner_radius = outer_radius - rim_thickness # 60.5 мм
base_height = 1.6         # Толщина диска
rim_height = 5.0          # Высота бортика

# Сплошное кольцо по периметру
solid_ring_width = 10.0   # Ширина сплошного кольца без сот

# НОВОЕ: радиус расположения центров магнитов = середина сплошного кольца
# Сплошное кольцо: от 52.5 до 62.5 мм → середина = 57.5 мм
magnet_pos_radius = 56.0  
magnet_angles = [0, 120, 240] # 3 штуки по периметру

# Параметры бобышек
boss_radius = 5.0         # Радиус бобышки (10 / 2)
boss_height = 1.6         # Высота бобышки (выступает на 1 мм над базой)
pocket_radius = 2.8       # Радиус углубления 
pocket_depth = 1.6        # Глубина углубления

# Параметры сот (Hexagonal honeycomb)
hex_side = 3.5            
hex_radius = hex_side     
hex_extrude_height = 2.0  

# Расчет шагов сетки для стенки 1.5 мм
hex_width = 2 * hex_side * math.cos(math.radians(30))
wall_thickness = 1.5
grid_dx = hex_width + wall_thickness           
grid_dy = grid_dx * math.sin(math.radians(60)) 

max_hex_radius = outer_radius - solid_ring_width  # 52.5 мм

# ==========================================
# 2. СОЗДАНИЕ ОСНОВЫ (ДИСК + БОРТИК)
# ==========================================
print("Создание основы...")
base_disc = Part.makeCylinder(inner_radius, base_height)

rim_outer = Part.makeCylinder(outer_radius, rim_height)
rim_inner = Part.makeCylinder(inner_radius, rim_height)
rim = rim_outer.cut(rim_inner)

body = base_disc.fuse(rim)

# ==========================================
# 3. БОБЫШКИ И УГЛУБЛЕНИЯ ПОД МАГНИТЫ
# ==========================================
print("Добавление бобышек под магниты...")
for ang in magnet_angles:
    rad = math.radians(ang)
    cx = magnet_pos_radius * math.cos(rad)
    cy = magnet_pos_radius * math.sin(rad)
    
    # 1. Бобышка: диаметр 10 мм (R=5), высота 1 мм, стоит на базе
    # Итоговая высота в этой точке = 1 мм (база) + 1 мм (бобышка) = 2 мм
    boss = Part.makeCylinder(boss_radius, base_height + boss_height, 
                             Base.Vector(cx, cy, 0))
    body = body.fuse(boss)
    
    # 2. Углубление: диаметр 5 мм (R=2.5), глубина 1 мм
    # Вырезается сверху бобышки, чтобы магнит сел заподлицо
    pocket = Part.makeCylinder(pocket_radius, pocket_depth, 
                               Base.Vector(cx, cy, base_height + boss_height - pocket_depth))
    body = body.cut(pocket)

# ==========================================
# 4. СОЗДАНИЕ СОТОВОЙ СТРУКТУРЫ
# ==========================================
print("Генерация сотовой решетки...")
print(f"  Сторона соты: {hex_side} мм")
print(f"  Стенка между сотами: {wall_thickness} мм")
print(f"  Сплошное кольцо: {solid_ring_width} мм")
print(f"  Бобышки: D={boss_radius*2} мм, H={boss_height} мм")
print(f"  Углубления: D={pocket_radius*2} мм, глубина {pocket_depth} мм")

def make_hexagon(cx, cy, r, h):
    """Создает твердотельный шестиугольник (pointy-top)"""
    pts = []
    for i in range(6):
        angle = math.radians(60 * i + 30)
        pts.append(Base.Vector(cx + r * math.cos(angle), cy + r * math.sin(angle), 0))
    pts.append(pts[0])
    
    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    return face.extrude(Base.Vector(0, 0, h))

hex_solids = []
row = 0
y = -max_hex_radius

while y <= max_hex_radius:
    x_start = -max_hex_radius
    if row % 2 != 0:
        x_start += grid_dx / 2.0
    
    x = x_start
    while x <= max_hex_radius:
        hex_solids.append(make_hexagon(x, y, hex_radius, hex_extrude_height))
        x += grid_dx
        
    y += grid_dy
    row += 1

print(f"Сгенерировано {len(hex_solids)} сот.")
print("Ограничение сот кругом и булево вычитание...")

if len(hex_solids) > 0:
    hex_compound = Part.makeCompound(hex_solids)
    hex_boundary = Part.makeCylinder(max_hex_radius, hex_extrude_height)
    hex_limited = hex_compound.common(hex_boundary)
    body = body.cut(hex_limited)

# ==========================================
# 5. ЭКСПОРТ В ДОКУМЕНТ
# ==========================================
Part.show(body, "Vent_Grille_125mm_v5")
doc.recompute()

Gui.ActiveDocument.ActiveView.viewAxometric
