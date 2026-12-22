#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cavewire · 洞穴系留复合绳物理仿真（scouting 06）
================================================
G2 缺口：供电/质量/通信三约束在一根绳上的可行域。
全部教科书公式（标出处），零第三方依赖：

  1. 铜阻压降   V_drop = I·R,  R = ρ_Cu·L/A            （电阻定律）
  2. 质量线密度 m' = ρ_m·A + 绝缘层                    （几何）
  3. 抗拉       T_work = σ·A / SF                      （材料力学）
  4. 同轴衰减   A_coax(f,L) = α(f)·L/100               （厂商 dB/100m 公式）
  5. UHF 覆盖   RSSI = P_tx + G_t + G_r - PL0 - 10n·log10(d/d0) - A_coax
                 （对数距离路径损耗模型，Rappaport 教科书）

预注册判据（跑之前定死）：
  J1  L=50 m, P_load=5 W @24 V：压降比 ≤ 10%
  J2  L=50 m：RSSI ≥ −80 dBm（433 MHz，天线在机器人端）
  J3  L=50 m：绳总质量 ≤ 3.0 kg（小平台载荷）
  J4  L=50 m：破断力 ≥ 50 N（安全系数 5 对 10 N 工作拉力）

负对照：
  C1  射频走 50 m 同轴 @2.4 GHz → 必须 FAIL（衰减爆表，物理不可能）
  C2  单芯 0.05 mm² @50 m/5 W → 必须 FAIL（压降爆表）

结构（教科书/工程常规）：铜芯导电 + 凯夫拉加强芯承力 + 护套。
射频经同轴馈电到机器人端天线在 50 m 就亏 ~15 dB（433 MHz）/65 dB（2.4 GHz），
**天线必须放机器人端**——本仓的 J2 就按此口径；馈电模式列为 C1 负对照。
"""
import argparse
import json
import math
import sys

# ---- 预注册阈值（不许事后挪）----
J1_DROP_RATIO = 0.10
J2_RSSI_DBM = -80.0
J3_MASS_KG = 3.0
J4_BREAK_N = 50.0
NEG_L_M = 50.0

# ---- 物理常数（教科书）----
RHO_CU = 1.68e-8          # Ω·m  铜电阻率 20°C
RHO_CU_MASS = 8960.0      # kg/m³
SIGMA_CU = 70e6           # Pa   铜抗拉（软态，保守）
SIGMA_KEVLAR = 3.0e9      # Pa   凯夫拉 29 级【假设】待打样复核
RHO_KEVLAR = 1440.0       # kg/m³
SAFETY_FACTOR = 5.0
V_BUS = 24.0              # V
P_LOAD = 5.0              # W
INSUL_KG_PER_M = 0.012    # kg/m  护套+绝缘【假设】待打样
KEVLAR_AREA_MM2 = 0.5     # 加强芯标称截面
AWG_AREA = {              # mm²  标称截面（IEC/AWG 换算）
    24: 0.205, 22: 0.326, 20: 0.518, 18: 0.823,
    16: 1.31, 14: 2.08, 12: 3.31,
}

# 同轴衰减 dB/100m（RG-316 量级，标【假设】以实测为准）
COAX_DB_PER_100M = {
    433e6: 30.0,
    915e6: 55.0,
    2.4e9: 130.0,
}

# 对数距离模型（洞穴环境 Rappaport；【假设】n 待实测）
PL0_DB = 40.0             # d0=1 m, 433 MHz 自由空间近似
N_PATH = 3.0              # 洞穴多径指数 2.5–3.5
D0 = 1.0
P_TX_DBM = 20.0           # 33 dBm = 2 W EIRP 量级，取 20 dBm 保守
G_ANT_DBI = 0.0


def copper_resistance(length_m, area_mm2):
    a = area_mm2 * 1e-6
    return RHO_CU * length_m / a


def voltage_drop_ratio(length_m, area_mm2, p_load=P_LOAD, v_bus=V_BUS):
    i = p_load / v_bus
    return i * copper_resistance(length_m, area_mm2) / v_bus


def tether_mass_kg(length_m, area_mm2, kevlar_mm2=KEVLAR_AREA_MM2):
    a = area_mm2 * 1e-6
    k = kevlar_mm2 * 1e-6
    return (RHO_CU_MASS * a + RHO_KEVLAR * k + INSUL_KG_PER_M) * length_m


def break_force_n(area_mm2, kevlar_mm2=KEVLAR_AREA_MM2):
    """承力以凯夫拉芯为主（铜芯软态抗拉忽略——工程常规）。"""
    k = kevlar_mm2 * 1e-6
    return SIGMA_KEVLAR * k / SAFETY_FACTOR


def coax_loss_db(length_m, freq_hz):
    alpha = COAX_DB_PER_100M.get(freq_hz)
    if alpha is None:
        keys = sorted(COAX_DB_PER_100M)
        # 最近邻插值
        f = min(keys, key=lambda k: abs(k - freq_hz))
        alpha = COAX_DB_PER_100M[f]
    return alpha * length_m / 100.0


def rssi_dbm(length_m, freq_hz, d_m=50.0, coax=True):
    """绳末端设备到锚点的 RSSI。
    coax=True（馈电模式）：射频经同轴到机器人端天线，吃同轴损耗；
    coax=False（机器人端天线）：射频不经绳，只吃空间路径损耗——J2 口径。"""
    pl = PL0_DB + 10 * N_PATH * math.log10(max(d_m, D0) / D0)
    loss = coax_loss_db(length_m, freq_hz) if coax else 0.0
    return P_TX_DBM + G_ANT_DBI + G_ANT_DBI - pl - loss


def check_judges(length_m=NEG_L_M, area_mm2=1.31, freq_hz=433e6, coax=False):
    drop = voltage_drop_ratio(length_m, area_mm2)
    mass = tether_mass_kg(length_m, area_mm2)
    brk = break_force_n(area_mm2)
    rssi = rssi_dbm(length_m, freq_hz, d_m=length_m, coax=coax)
    j1 = drop <= J1_DROP_RATIO
    j2 = rssi >= J2_RSSI_DBM
    j3 = mass <= J3_MASS_KG
    j4 = brk >= J4_BREAK_N
    return {
        "length_m": length_m,
        "area_mm2": area_mm2,
        "freq_hz": freq_hz,
        "coax_fed": coax,
        "drop_ratio": round(drop, 4),
        "mass_kg": round(mass, 3),
        "break_force_n": round(brk, 1),
        "rssi_dbm": round(rssi, 1),
        "checks": {"J1": j1, "J2": j2, "J3": j3, "J4": j4},
        "verdict": "PASS" if all((j1, j2, j3, j4)) else "FAIL",
    }


def sweep():
    """长度 × 线规 → 可行表。"""
    rows = []
    for awg, area in sorted(AWG_AREA.items()):
        for L in (10, 25, 50, 100, 200):
            r = check_judges(L, area)
            r["awg"] = awg
            rows.append(r)
    n_pass = sum(1 for r in rows if r["verdict"] == "PASS")
    return {
        "preregistered": {
            "J1_drop_ratio": J1_DROP_RATIO,
            "J2_rssi_dbm": J2_RSSI_DBM,
            "J3_mass_kg": J3_MASS_KG,
            "J4_break_n": J4_BREAK_N,
        },
        "rows": rows,
        "pass_count": n_pass,
        "negative_control_C1_2G4_coax_must_fail": (
            check_judges(NEG_L_M, 1.31, 2.4e9, coax=True)["verdict"] == "FAIL"),
        "negative_control_C2_thin_wire_must_fail": (
            check_judges(NEG_L_M, 0.05, 433e6)["verdict"] == "FAIL"),
    }


def selftest():
    ok = check_judges(NEG_L_M, 1.31, 433e6, coax=False)
    assert ok["checks"]["J1"], ok
    assert ok["checks"]["J2"], ok
    assert ok["checks"]["J3"], ok
    assert ok["checks"]["J4"], ok
    bad24 = check_judges(NEG_L_M, 1.31, 2.4e9, coax=True)
    assert not bad24["checks"]["J2"], bad24
    thin = check_judges(NEG_L_M, 0.05, 433e6)
    assert not thin["checks"]["J1"], thin
    print("selftest PASS")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="系留复合绳物理仿真")
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--length", type=float, default=NEG_L_M)
    p.add_argument("--awg", type=int, default=16)
    p.add_argument("--freq-mhz", type=float, default=433.0)
    p.add_argument("--sweep", action="store_true")
    args = p.parse_args(argv)

    if args.selftest:
        return selftest()
    if args.sweep:
        json.dump(sweep(), sys.stdout, ensure_ascii=False, indent=2)
        print()
        return 0
    area = AWG_AREA.get(args.awg, 1.31)
    r = check_judges(args.length, area, args.freq_mhz * 1e6)
    json.dump(r, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0 if r["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
