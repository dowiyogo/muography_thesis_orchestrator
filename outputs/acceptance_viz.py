import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# ============================================================
# Parámetros geométricos
# ============================================================

active_hod = 33.0       # mm, lado activo aproximado de cada hodoscopio
trigger_size = 150.0    # mm
overlap_size = 65.0     # mm
hod_sep = 98.4          # mm, separación entre planos equivalentes

hod_thickness = 12.0    # mm
trigger_thickness = 10.0
gap_top_hod2019_to_trigger = 14.7

# Sistema de coordenadas
z_hod2018 = 0.0
z_hod2019 = hod_sep

z_top_hod2019 = z_hod2019 + hod_thickness / 2.0

z_T1_bottom = z_top_hod2019 + gap_top_hod2019_to_trigger
z_T1_top = z_T1_bottom + trigger_thickness
z_T1_center = 0.5 * (z_T1_bottom + z_T1_top)

z_T2_bottom = z_T1_top
z_T2_top = z_T2_bottom + trigger_thickness
z_T2_center = 0.5 * (z_T2_bottom + z_T2_top)

# Desplazamiento diagonal de triggers
delta = trigger_size - overlap_size
c_T1 = np.array([-delta/2, -delta/2])  # trigger inferior
c_T2 = np.array([+delta/2, +delta/2])  # trigger superior

# ============================================================
# Funciones
# ============================================================

def square_bounds(center, size):
    x0 = center[0] - size/2
    y0 = center[1] - size/2
    return x0, y0, size, size

def hod_acceptance_width_at_z(z):
    """
    Proyección del cono/pirámide de aceptancia definido por hod2018-hod2019.
    Válida para z >= z_hod2019.
    """
    return active_hod + 2.0 * (z - z_hod2019) * active_hod / hod_sep

# ============================================================
# Valores impresos
# ============================================================

print("=== GEOMETRÍA ===")
print(f"Hod2018 reference plane z = {z_hod2018:.1f} mm")
print(f"Hod2019 reference plane z = {z_hod2019:.1f} mm")
print(f"Hod2019 top surface z     = {z_top_hod2019:.1f} mm")
print()
print(f"T1 bottom/top/center = {z_T1_bottom:.1f}, {z_T1_top:.1f}, {z_T1_center:.1f} mm")
print(f"T2 bottom/top/center = {z_T2_bottom:.1f}, {z_T2_top:.1f}, {z_T2_center:.1f} mm")
print()
print(f"Trigger overlap side = {overlap_size:.1f} mm")
print(f"Trigger center offset = ±{delta/2:.1f} mm in X and Y")
print()
for z in [z_T1_bottom, z_T1_center, z_T2_center, z_T2_top]:
    W = hod_acceptance_width_at_z(z)
    margin_total = overlap_size - W
    print(f"z = {z:6.1f} mm: W_acceptance = {W:6.2f} mm, "
          f"margin total = {margin_total:6.2f} mm, "
          f"margin/side = {margin_total/2:6.2f} mm")

# ============================================================
# Diagrama vista superior
# ============================================================

fig, ax = plt.subplots(figsize=(8, 8))

# Trigger inferior
ax.add_patch(Rectangle(
    (c_T1[0] - trigger_size/2, c_T1[1] - trigger_size/2),
    trigger_size, trigger_size,
    fill=False, linewidth=2, linestyle="-",
    label="Trigger T1 150×150 mm"
))

# Trigger superior
ax.add_patch(Rectangle(
    (c_T2[0] - trigger_size/2, c_T2[1] - trigger_size/2),
    trigger_size, trigger_size,
    fill=False, linewidth=2, linestyle="--",
    label="Trigger T2 150×150 mm"
))

# Overlap
ax.add_patch(Rectangle(
    (-overlap_size/2, -overlap_size/2),
    overlap_size, overlap_size,
    alpha=0.25,
    label="Overlap trigger 65×65 mm"
))

# Hodoscopios
ax.add_patch(Rectangle(
    (-active_hod/2, -active_hod/2),
    active_hod, active_hod,
    fill=False, linewidth=3,
    label="Área activa hodoscopios 33×33 mm"
))

# Caja 100x100 de referencia
box_size = 100.0
ax.add_patch(Rectangle(
    (-box_size/2, -box_size/2),
    box_size, box_size,
    fill=False, linewidth=1.5, linestyle=":",
    label="Caja/envolvente 100×100 mm"
))

ax.axhline(0, color="gray", linewidth=0.8)
ax.axvline(0, color="gray", linewidth=0.8)

ax.set_aspect("equal", adjustable="box")
ax.set_xlim(-130, 130)
ax.set_ylim(-130, 130)
ax.set_xlabel("X [mm]")
ax.set_ylabel("Y [mm]")
ax.set_title("Vista superior: triggers, overlap y hodoscopios")
ax.grid(True, alpha=0.3)
ax.legend(loc="upper right", fontsize=8)

plt.tight_layout()
plt.savefig("top_view_trigger_hodoscopes.png", dpi=200)

# ============================================================
# Diagrama lateral X-Z
# ============================================================

fig, ax = plt.subplots(figsize=(8, 8))

# Hodoscopios como rectángulos delgados centrados
ax.add_patch(Rectangle(
    (-active_hod/2, z_hod2018 - hod_thickness/2),
    active_hod, hod_thickness,
    alpha=0.35,
    label="hod2018"
))

ax.add_patch(Rectangle(
    (-active_hod/2, z_hod2019 - hod_thickness/2),
    active_hod, hod_thickness,
    alpha=0.35,
    label="hod2019"
))

# Triggers, vista XZ
ax.add_patch(Rectangle(
    (c_T1[0] - trigger_size/2, z_T1_bottom),
    trigger_size, trigger_thickness,
    alpha=0.20,
    label="Trigger T1"
))

ax.add_patch(Rectangle(
    (c_T2[0] - trigger_size/2, z_T2_bottom),
    trigger_size, trigger_thickness,
    alpha=0.20,
    label="Trigger T2"
))

# Overlap efectivo, dibujado como región centrada
ax.add_patch(Rectangle(
    (-overlap_size/2, z_T1_bottom),
    overlap_size, z_T2_top - z_T1_bottom,
    fill=False,
    linewidth=2,
    linestyle="--",
    label="Overlap efectivo 65 mm"
))

# Envolvente de aceptación hod2018-hod2019 proyectada hacia arriba
z_vals = np.linspace(z_hod2019, z_T2_top, 200)
W_vals = hod_acceptance_width_at_z(z_vals)

ax.fill_betweenx(
    z_vals,
    -W_vals/2,
    +W_vals/2,
    alpha=0.20,
    label="Proyección aceptación hod2018-hod2019"
)

# Líneas extremas borde-a-borde
ax.plot(
    [-active_hod/2, +active_hod/2, +hod_acceptance_width_at_z(z_T2_top)/2],
    [z_hod2018, z_hod2019, z_T2_top],
    "--",
    linewidth=1.5
)
ax.plot(
    [+active_hod/2, -active_hod/2, -hod_acceptance_width_at_z(z_T2_top)/2],
    [z_hod2018, z_hod2019, z_T2_top],
    "--",
    linewidth=1.5
)

ax.axvline(0, color="gray", linewidth=0.8)

ax.set_xlim(-130, 130)
ax.set_ylim(-10, z_T2_top + 15)
ax.set_xlabel("X [mm]")
ax.set_ylabel("Z [mm]")
ax.set_title("Vista lateral X-Z: hodoscopios, triggers y aceptación")
ax.grid(True, alpha=0.3)
ax.legend(loc="upper right", fontsize=8)

plt.tight_layout()
plt.savefig("side_view_acceptance_xz.png", dpi=200)

plt.show()