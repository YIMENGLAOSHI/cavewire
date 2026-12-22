# C-T4 外协实测五件套（精简）

## 1. 预注册

- **J1** 50 m 样绳 5 W@24 V 压降比 ≤ 10%
- **J2** 机器人端 433 MHz 天线，锚点 RSSI ≥ −80 dBm @50 m
- **J3** 样绳质量 ≤ 3.0 kg @50 m
- **J4** 拉力试验破断 ≥ 250 N（工作 10 N × SF 25，留裕量）

## 2. 数据模板 `data_template.csv`

```
sample_id,length_m,awg,drop_v,drop_ratio,mass_kg,break_force_n,rssi_dbm,operator,notes
```

## 3. 判定脚本

```bash
python tools/tether_physics.py --length 50 --awg 16
# 实测值直接与输出 JSON 的 checks 对照；任一 FAIL = FAIL
```

## 4. 预算【未询价】

| 项 | 数量 | 备注 |
|---|---|---|
| 样绳 50 m | 2 根 | 铜+凯夫拉+护套 |
| 拉力试验 | 1 次 | 第三方机时 |
| 433 MHz 模块+天线 | 1 套 | 可回收 |

## 5. 方法

1. 样绳先量质量、量直流电阻（四线法）
2. 5 W 电子负载记压降
3. 机器人端发信，锚点读 RSSI（开阔洞穴 50 m，3 次取均值）
4. 拉力试验到 250 N 或破坏
5. 全部入台账，FAIL 也入（append-only）
