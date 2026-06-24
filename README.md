# Polycrystalline Spinel Grain Simulation

本仓库建立可复现的 Abaqus 微观模型，用于逐级研究 MgAl2O4 多晶尖晶石的晶粒尺度响应。Milestone 2 已完成第一个最小连续弹性压入案例；当前结果只验证脚本、几何、接触、网格、输出与 Explicit 求解链，不代表材料去除或已标定的真实尖晶石响应。

## 当前基准

`configs/baseline_elastic_continuous_2d.json` 定义二维平面应变工件：单一 Part 分区为 Grain A/B，两区共享节点并使用同一个各向同性线弹性 Material/Section。解析刚体圆形磨粒从正间隙开始，只执行一个竖直 Explicit 压入 Step；无水平划擦、取向、cohesive、损伤或删除。

禁用模板：

- `configs/bicrystal_anisotropic_2d.json`：Milestone 4；
- `configs/bicrystal_cohesive_2d.json`：Milestone 5。

两者均为 `enabled: false`，本次没有运行。

## 单位制

| 量 | 单位 |
| --- | --- |
| 长度 | μm (`um`) |
| 力 | μN (`uN`) |
| 应力 | MPa |
| 时间 | μs (`us`) |
| 质量 | μN·μs²/μm |
| 密度 | μN·μs²/μm⁴ |
| 能量 | μN·μm |
| 表面能 | μN/μm |
| 速度 | μm/μs |
| cohesive 刚度（未来） | MPa/μm |

`1 MPa = 1 μN/μm²`；密度 `0.00358` 在本单位制中对应 3580 kg/m³。所有物理参数仍为 `provisional`。

## 运行与验证

```powershell
python -m unittest discover -s tests/unit -v
abaqus python -m unittest discover -s tests/unit -v
python -m compileall -q src scripts tests
abaqus cae noGUI=scripts/build_model.py
abaqus cae noGUI=scripts/validate_case.py
```

构建命令保存 CAE/INP 但不提交 Job。验证命令先运行 data check，成功后才提交最小 Explicit Job，再打开 ODB 检查历史和能量。

每个案例唯一写入：

```text
outputs/<case-name>/
├─ manifest.json
├─ config_resolved.json
├─ cae/
├─ input/
├─ logs/
├─ odb/
├─ figures/
├─ tables/
└─ reports/
```

当前成功案例为 `baseline-elastic-continuous-2d-6e3a429cb6`。data check 与 Explicit Job 均为 `COMPLETED`；ODB 中 RF2/U2、ALLIE/ALLKE/ALLAE/ALLFD/ALLDMD/ETOTAL 均存在，峰值动能/内能比为 `1.23075e-4`，峰值人工能/内能比为 `6.44929e-3`；无摩擦和损伤时 ALLFD/ALLDMD 均为零。

当前会话无 Abaqus MCP，实际使用本机 Abaqus 2025 CLI（内置 Python 3.10.5）。继续工作前依次阅读 `AGENTS.md`、`ARCHITECTURE.md`、`PROJECT_STATE.md` 和 `PLANS.md`。
