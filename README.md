# Polycrystalline Spinel Grain Simulation

本仓库用于建立可复现的 Abaqus 微观仿真，研究 MgAl2O4 多晶尖晶石抛光中晶粒取向、晶界响应、晶粒尺度与磨粒载荷共同导致的选择性响应及后续材料去除。

当前完成 Milestone 0（环境审计）与 Milestone 1（工程骨架）。尚未生成物理模型、INP、CAE 或 ODB，尚未提交 Standard/Explicit Job，也没有材料去除结果。

## 当前可用内容

- 经过真实命令验证的 Abaqus 2025 / Python 3.10.5 环境记录；
- 二维双晶基准 JSON 及材料、取向、扫描模板；
- 不依赖 Abaqus 的配置加载、校验、路径和确定性命名模块；
- Milestone 2 的逐项实施与验收计划；
- 为后续 Abaqus 建模、Job 与 ODB 后处理预留的单一权威模块。

## 单位制

基准模型统一使用自洽的微尺度单位制：

| 量 | 单位 |
| --- | --- |
| 长度 | μm (`um`) |
| 力 | μN (`uN`) |
| 应力 | MPa |
| 时间 | μs (`us`) |
| 质量 | μN·μs²/μm |
| 能量 | μN·μm |
| 表面/断裂能 | μN/μm |

在该体系中 `1 MPa = 1 μN/μm²`。密度数值必须换算到质量单位/μm³；例如配置中的 `0.00358` 对应 3580 kg/m³，但它和其余材料值当前均为 `provisional`，不是项目认可的实验参数。详细推导见 `docs/theory/unit_system.md`。

## 快速验证

普通 Python 环境：

```powershell
python -m unittest discover -s tests/unit -v
```

Abaqus 内置 Python（只测试纯 Python 模块）：

```powershell
abaqus python -m unittest discover -s tests/unit -v
```

Abaqus/CAE noGUI 环境冒烟测试：

```powershell
abaqus cae noGUI=scripts/audit_abaqus_environment.py
```

冒烟测试仅在内存中创建并删除空模型，把标记写入 `tmp/`；不会生成 CAE/INP 或提交 Job。

## 配置入口

`configs/baseline_2d.json` 是当前案例入口。它引用：

- `configs/materials.json`：材料与晶界参数及状态；
- `configs/orientations.json`：Bunge ZXZ 欧拉角集合；
- `configs/parameter_sweep.json`：禁用状态的后续参数扫描模板。

所有相对路径从项目根目录解析。完整配置 bundle 的规范 JSON 会参与 SHA-256 摘要，从而生成稳定且不易碰撞的案例名。

## 重要限制

- 当前会话没有 Abaqus MCP，实际替代路径是本机 Abaqus CLI；
- Standard/Explicit 许可特征可见，但真实求解尚未验证；
- 本机未检测到 C++/Fortran 编译器，UMAT/VUMAT 暂不可用；
- 所有物理数值均需文献或实验来源复核；
- 空壳模块只声明未来权威位置，不表示对应功能已经实现。

继续开发前请依次阅读 `AGENTS.md`、`ARCHITECTURE.md`、`PROJECT_STATE.md` 和 `PLANS.md`。

