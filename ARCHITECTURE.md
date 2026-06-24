# Architecture

## 目标

系统从版本化 JSON 配置重建 Abaqus 模型、Job 与验证报告，不依赖手工 CAE 编辑。每类操作只有一个权威实现位置。

## 模块职责与状态

| 路径 | 唯一职责 | 当前状态 |
| --- | --- | --- |
| `configs/` | 用户可编辑 JSON | 连续基准 + 两个禁用模板 |
| `src/common/` | 无 Abaqus 依赖的加载、校验、命名、路径 | 已实现 |
| `src/microstructure/` | 双晶几何数据、未来取向/EBSD/Voronoi | 双晶端点/区域已实现 |
| `src/materials/` | Material/Section、未来 damage/cohesive | 各向同性弹性已实现 |
| `src/abaqus_model/` | 几何、装配、Step、BC、接触、网格、输出 | Milestone 2 已实现 |
| `src/jobs/` | data check、提交、状态证据 | 最小单 Job 已实现 |
| `src/postprocess/` | ODB 访问与指标 | 必需历史/能量检查已实现 |
| `scripts/` | 薄命令入口 | build/validate 可用 |
| `abaqus_plugins/` | 编译子程序 | 预留，未启用 |
| `outputs/` | `outputs/<case-name>/` 生成物 | 不提交大文件 |
| `tmp/` | 可删除探针/临时文件 | 非权威 |

## 权威数据流

```mermaid
flowchart LR
    J["JSON configs"] --> L["common.config_loader + validation"]
    L --> N["common.naming + paths"]
    N --> B["abaqus_model.model_builder"]
    B --> I["CAE + INP + manifest"]
    I --> D["jobs.job_manager: data check"]
    D --> S["Explicit solve"]
    S --> O["postprocess.odb_reader"]
    O --> R["validation.json + manifest"]
```

`model_builder` 是唯一构建编排器。`job_manager` 不复制建模逻辑；`odb_reader` 是唯一 ODB 访问边界。失败/成功状态优先读取 Abaqus API；本安装的 `JobFromInputFile.status` 返回 `None` 时，使用 `.log` 的 Job `COMPLETED` 和 `.sta` 的分析成功标记作为双证据，并在 manifest 记录来源。

## Milestone 2 拓扑

工件是一个二维可变形 Part，Partition 形成两个 face；两侧共享晶界节点。一个 Material、一个 HomogeneousSolidSection、两个 SectionAssignment。解析刚体由两段 90°圆弧构成同半径下半圆，Part 参考点由 Abaqus 自动写出 `*Rigid Body` 耦合。只有一个 Explicit `Indentation` Step。

cohesive 拓扑边界见 `docs/decisions/0004-grain-boundary-topology.md`。

## 允许依赖

- 所有包可依赖 `src/common`；`src/common` 不导入 Abaqus。
- `src/abaqus_model` 可依赖 `microstructure` 和 `materials`。
- `src/jobs` 只接收已写出的构建产物。
- `src/postprocess` 不依赖建模细节。
- `scripts` 组合模块，模块不得反向依赖 `scripts`。

禁止绝对路径、手改 INP 作为永久方案、默认覆盖案例目录、以及把 Job 完成或应力集中解释为材料去除。
