# cavewire

> [!NOTE]
> **📌 仓库状态** · 🟢 活跃 · `Python` · 最近推送 2026-12-24 · 提交历史见 [commits](https://github.com/YIMENGLAOSHI/cavewire/commits/main) · **research-os 方法与执行线**
> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

**洞穴系留复合绳物理仿真** · scouting 06 执行仓 · G2 集成缺口

供电（铜阻压降）/ 质量（线密度）/ 抗拉（凯夫拉加强芯）/ 通信（UHF 路径损耗）
四约束在一根绳上的可行域。全部教科书公式，零依赖。

## 结构（工程常规）

**铜芯导电 + 凯夫拉加强芯承力 + 护套**。射频馈电经同轴在 50 m 就亏
~15 dB（433 MHz）/ ~65 dB（2.4 GHz）——**天线必须放机器人端**，这是本仓 J2 口径。

## 预注册判据（L=50 m，不许事后挪）

| 编号 | 判据 | 阈值 |
|---|---|---|
| J1 | 压降比（5 W @24 V） | ≤ 10% |
| J2 | RSSI（433 MHz，机器人端天线） | ≥ −80 dBm |
| J3 | 绳总质量 | ≤ 3.0 kg |
| J4 | 破断力（SF=5） | ≥ 50 N |

## 可行域（`docs/sweep_results.json`）

| 长度 | 判定 | 卡点 |
|---|:--:|---|
| 50 m | 全线规 **PASS** | — |
| 100 m | 细线规 PASS | J2 擦边（−80 dBm）、粗线规撞 J3 质量 |
| 200 m | **全灭** | J2=−89 dBm（空间损耗），需中继/高增益天线 |

**工程含义**：5 W 级供电约束几乎从不绑定；真正约束是**质量与通信距离**。

## 负对照

| 对照 | 结果 |
|---|---|
| C1 2.4 GHz 射频走 50 m 同轴 | **FAIL**（衰减爆表） |
| C2 单芯 0.05 mm² / 50 m | **FAIL**（压降爆表） |

## 用法

```bash
python tools/tether_physics.py --selftest
python tools/tether_physics.py --length 50 --awg 16
python tools/tether_physics.py --sweep > docs/sweep_results.json
python -m unittest discover tests -v
```

## 目录

| 路径 | 内容 |
|---|---|
| `tools/tether_physics.py` | 五公式 + 判据 + 扫描 |
| `docs/RESULTS.md` | 可行域与绑定点 |
| `docs/sweep_results.json` | 35 格扫描原始数据 |
| `external/` | 实测五件套（精简） |
| `tests/test_physics.py` | 单元测试 |
