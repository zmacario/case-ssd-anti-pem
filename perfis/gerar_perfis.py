#!/usr/bin/env python3
"""Gera os presets de usuário do OrcaSlicer (e do Creality Print) para o case SSD anti-PEM.

Impressora: Creality K1, bico 0,4 mm. Mesmo formato dos presets da capa da antena T400
(OrcaSlicer 2.3.2): cada preset herda de um preset de sistema e só sobrescreve o que muda.

Uso:  python3 gerar_perfis.py      (grava em orcaslicer/ e creality_print/, ao lado deste script)
"""
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
VERSAO = "2.3.2.75"
VARIANTE = "Direct Drive Standard"

MAQ = "Creality K1 (0.4 nozzle) - Case SSD"

# Nomes dos presets de sistema em cada slicer.
SISTEMA = {
    "orcaslicer": {
        "maquina": "Creality K1 (0.4 nozzle)",
        "processo": "0.20mm Standard @Creality K1 (0.4 nozzle)",
        "PLA": "Generic PLA @Creality",
        "PETG": "Generic PETG @Creality",
        "ABS": "Generic ABS @Creality",
        "TPU": "Generic TPU @Creality",
    },
    "creality_print": {
        "maquina": "Creality K1 0.4 nozzle",
        "processo": "0.20mm Standard @Creality K1 0.4 nozzle",
        "PLA": "Generic PLA @Creality K1 0.4 nozzle",
        "PETG": "Generic PETG @Creality K1 0.4 nozzle",
        "ABS": "Generic ABS @Creality K1 0.4 nozzle",
        "TPU": "Generic TPU @Creality K1 0.4 nozzle",
    },
}

def mesas(t, t1=None):
    """Mesma temperatura em todos os tipos de placa (a K1 vem com PEI texturizado)."""
    t1 = t if t1 is None else t1
    d = {}
    for p in ("hot_plate", "textured_plate", "cool_plate", "eng_plate", "supertack_plate"):
        d[f"{p}_temp"] = [str(t)]
        d[f"{p}_temp_initial_layer"] = [str(t1)]
    return d

# ---------------------------------------------------------------- filamentos
FILAMENTOS = {
    "PLA - Case SSD @K1": ("PLA", "Testes de medida (casca inferior v2). Tampa da K1 aberta, para o bico não entupir por calor.", {
        "nozzle_temperature": ["215"], "nozzle_temperature_initial_layer": ["220"],
        "nozzle_temperature_range_low": ["195"], "nozzle_temperature_range_high": ["230"],
        **mesas(55),
        "filament_flow_ratio": ["0.98"],
        "filament_max_volumetric_speed": ["15"],
        "enable_pressure_advance": ["1"], "pressure_advance": ["0.04"],
        "filament_retraction_length": ["0.8"], "filament_retraction_speed": ["40"],
        "fan_min_speed": ["100"], "fan_max_speed": ["100"],
        "close_fan_the_first_x_layers": ["1"],
    }),
    "PETG - Case SSD @K1": ("PETG", "Cascas definitivas v3. Tampa da K1 fechada. Seque 65 C por 4 h.", {
        "nozzle_temperature": ["240"], "nozzle_temperature_initial_layer": ["245"],
        "nozzle_temperature_range_low": ["230"], "nozzle_temperature_range_high": ["260"],
        **mesas(75, 80),
        "filament_flow_ratio": ["0.95"],
        "filament_max_volumetric_speed": ["10"],
        "enable_pressure_advance": ["1"], "pressure_advance": ["0.06"],
        "filament_retraction_length": ["0.8"], "filament_retraction_speed": ["30"],
        "filament_deretraction_speed": ["30"],
        "filament_z_hop": ["0.2"], "filament_z_hop_types": ["Slope Lift"],
        "filament_wipe": ["1"],
        "fan_min_speed": ["30"], "fan_max_speed": ["50"],
        "overhang_fan_speed": ["100"], "overhang_fan_threshold": ["25%"],
        "enable_overhang_bridge_fan": ["1"],
        "close_fan_the_first_x_layers": ["3"],
        "slow_down_layer_time": ["10"],
    }),
    "ABS - Case SSD @K1": ("ABS", "Alternativa ao PETG. Tampa fechada, mesa aquecida 10 min antes, sem ventoinha lateral.", {
        "nozzle_temperature": ["255"], "nozzle_temperature_initial_layer": ["260"],
        "nozzle_temperature_range_low": ["240"], "nozzle_temperature_range_high": ["270"],
        **mesas(100, 105),
        "filament_flow_ratio": ["0.95"],
        "filament_max_volumetric_speed": ["14"],
        "enable_pressure_advance": ["1"], "pressure_advance": ["0.05"],
        "filament_retraction_length": ["0.8"], "filament_retraction_speed": ["35"],
        "fan_min_speed": ["0"], "fan_max_speed": ["20"],
        "overhang_fan_speed": ["60"],
        "additional_cooling_fan_speed": ["0"],
        "close_fan_the_first_x_layers": ["3"],
        "slow_down_layer_time": ["8"],
    }),
    # Mesmo TPU 95A da capa T400 (preset "TPU 95A - Capa T400 @K1", que deu certo lá).
    # Mudanças para o bumper, que é grande e passa 2-3 h extrudando sem parar:
    #   vazão 3,5 -> 2,5 mm3/s (a extrusora da K1 dobra/empurra mal o 95A acima disso),
    #   retração 0,8 -> 0,5 mm (menos retrações = menos esmagamento do filamento),
    #   ventoinha 50 % com 100 % nas pontes da porta USB.
    "TPU 95A - Case SSD @K1": ("TPU", "Mesmo TPU 95A da capa T400. Seque 50 C por 6 h. Carretel girando solto e o mínimo de atrito no caminho até a extrusora.", {
        "nozzle_temperature": ["225"], "nozzle_temperature_initial_layer": ["230"],
        "nozzle_temperature_range_low": ["210"], "nozzle_temperature_range_high": ["235"],
        **mesas(45),
        "filament_flow_ratio": ["1"],
        "filament_max_volumetric_speed": ["2.5"],
        "enable_pressure_advance": ["1"], "pressure_advance": ["0.04"],
        "filament_retraction_length": ["0.5"],
        "filament_retraction_speed": ["20"], "filament_deretraction_speed": ["20"],
        "filament_retraction_minimum_travel": ["3"],
        "filament_retract_when_changing_layer": ["0"],
        "filament_wipe": ["1"],
        "filament_z_hop": ["0"],
        "fan_min_speed": ["50"], "fan_max_speed": ["60"],
        "overhang_fan_speed": ["100"], "overhang_fan_threshold": ["25%"],
        "enable_overhang_bridge_fan": ["1"],
        "close_fan_the_first_x_layers": ["1"],
        "slow_down_layer_time": ["8"], "slow_down_min_speed": ["10"],
    }),
}

# ---------------------------------------------------------------- processos
ACEL_TPU = {k: "1000" for k in (
    "default_acceleration", "outer_wall_acceleration", "inner_wall_acceleration",
    "sparse_infill_acceleration", "internal_solid_infill_acceleration",
    "top_surface_acceleration", "bridge_acceleration", "initial_layer_acceleration",
    "travel_acceleration")}

VEL_TPU = {
    "outer_wall_speed": "20", "inner_wall_speed": "25", "small_perimeter_speed": "50%",
    "sparse_infill_speed": "25", "internal_solid_infill_speed": "25",
    "top_surface_speed": "20", "gap_infill_speed": "20", "bridge_speed": "15",
    "initial_layer_speed": "12", "initial_layer_infill_speed": "12",
    "travel_speed": "150",
}

PROCESSOS = {
    # Cascas inferior e superior (PLA de teste, PETG definitivo ou ABS).
    "0.20mm Case SSD Cascas @K1": {
        "layer_height": "0.2", "initial_layer_print_height": "0.2",
        "wall_loops": "4",               # paredes cheias em volta de insertos e rebaixos (>= 1,2 mm)
        "top_shell_layers": "5", "bottom_shell_layers": "4",
        "sparse_infill_density": "30%", "sparse_infill_pattern": "gyroid",
        "outer_wall_speed": "100", "inner_wall_speed": "150",
        "sparse_infill_speed": "200", "internal_solid_infill_speed": "150",
        "top_surface_speed": "100", "gap_infill_speed": "100",
        "bridge_speed": "30",            # sulcos de 5 mm saem em ponte
        "initial_layer_speed": "40", "initial_layer_infill_speed": "60",
        "outer_wall_acceleration": "3000", "inner_wall_acceleration": "5000",
        "top_surface_acceleration": "2000",
        "elefant_foot_compensation": "0.15",
        "enable_support": "0",
        "brim_type": "auto_brim", "brim_width": "5", "brim_object_gap": "0.1",
        "seam_position": "back",
        "enable_prime_tower": "0",
    },
    # Bumper com junta (03): anel grande de TPU, aba de 0,8 mm e cordão de 0,6 mm na base.
    "0.20mm Case SSD Bumper TPU @K1": {
        "layer_height": "0.2", "initial_layer_print_height": "0.2",
        "wall_loops": "4", "wall_generator": "arachne",
        "detect_thin_wall": "1",          # cordão de vedação de 0,6 mm
        "top_shell_layers": "4", "bottom_shell_layers": "4",
        "sparse_infill_density": "100%", "sparse_infill_pattern": "rectilinear",
        "infill_wall_overlap": "25%",
        **VEL_TPU, **ACEL_TPU,
        "reduce_crossing_wall": "1",      # viagens por dentro do anel, sem fio cruzando o vão
        "max_travel_detour_distance": "0",
        "reduce_infill_retraction": "1",
        "enable_support": "0",
        "brim_type": "outer_and_inner", "brim_width": "4", "brim_object_gap": "0.1",
        "seam_position": "back",
        "elefant_foot_compensation": "0.1",
        "enable_prime_tower": "0",
    },
    # Tampão (04), almofadas (05), pés (06) e arruelas (07): peças pequenas e maciças.
    "0.20mm Case SSD Pecas TPU @K1": {
        "layer_height": "0.2", "initial_layer_print_height": "0.2",
        "wall_loops": "2", "wall_generator": "arachne",
        "detect_thin_wall": "1",
        "top_shell_layers": "4", "bottom_shell_layers": "3",
        "sparse_infill_density": "100%", "sparse_infill_pattern": "rectilinear",
        **VEL_TPU, **ACEL_TPU,
        "reduce_crossing_wall": "1",
        "enable_support": "0",
        "brim_type": "outer_only", "brim_width": "3", "brim_object_gap": "0.1",
        "seam_position": "back",
        "enable_prime_tower": "0",
    },
}

NOTAS_MAQ = ("Creality K1 do projeto Case SSD anti-PEM. Igual ao sistema; "
             "use com os presets 'Case SSD'. Para TPU, carretel girando solto e o mínimo de atrito até a extrusora.")


def gerar(slicer):
    s = SISTEMA[slicer]
    orca = slicer == "orcaslicer"
    maqs = [s["maquina"], MAQ]
    saida = AQUI / slicer
    for sub in ("machine", "filament", "process"):
        (saida / sub).mkdir(parents=True, exist_ok=True)

    def grava(sub, nome, d):
        if orca:
            d["version"] = VERSAO
        (saida / sub / f"{nome}.json").write_text(
            json.dumps(d, indent="\t", ensure_ascii=False) + "\n", encoding="utf-8")

    m = {"from": "User", "inherits": s["maquina"], "name": MAQ,
         "printer_settings_id": MAQ, "printer_notes": NOTAS_MAQ}
    if orca:
        m["printer_extruder_id"] = ["1"]
        m["printer_extruder_variant"] = [VARIANTE]
    grava("machine", MAQ, m)

    for nome, (tipo, nota, val) in FILAMENTOS.items():
        f = {"name": nome, "inherits": s[tipo], "from": "User",
             "filament_settings_id": [nome], "filament_notes": [nota],
             "compatible_printers": maqs}
        if orca:
            f["filament_extruder_variant"] = [VARIANTE]
        f.update(val)
        grava("filament", nome, f)

    for nome, val in PROCESSOS.items():
        p = {"name": nome, "inherits": s["processo"], "from": "User",
             "print_settings_id": nome, "compatible_printers": maqs}
        if orca:
            p["print_extruder_id"] = ["1"]
            p["print_extruder_variant"] = [VARIANTE]
        p.update(val)
        grava("process", nome, p)


if __name__ == "__main__":
    for sl in SISTEMA:
        gerar(sl)
    print("ok")
