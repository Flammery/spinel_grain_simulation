# Architecture

## 目标

系统必须从版本化 JSON 配置重新生成 Abaqus 模型、Job 与后处理报告，不依赖手工 CAE 操作。每种功能只有一个权威实现位置。

## 模块职责

| 路径 | 唯一职责 | 当前状态 |
| --- | --- | --- |
| `configs/` | 用户可编辑 JSON 参数 | Milestone 1 已建立 |
| `src/common/` | 无 Abaqus 依赖的加载、校验、命名、路径 | Milestone 1 已实现 |
| `src/microstructure/` | 双晶/Voronoi/取向/EBSD 领域数据 | 仅骨架 |
| `src/materials/` | 材料、损伤、cohesive 定义 | 仅骨架 |
| `src/abaqus_model/` | Abaqus 几何、装配、接触、网格、Step、BC、输出 | 仅骨架 |
| `src/jobs/` | Job 创建、提交与状态 | 仅骨架 |
| `src/postprocess/` | ODB 读取、指标和报告 | 仅骨架 |
| `scripts/` | 参数解析和调用，不承载业务逻辑 | 审计入口可用，其余仅骨架 |
| `abaqus_plugins/` | UMAT/VUMAT 等编译子程序 | 预留且编译器未验证 |
| `outputs/` | 生成文件 | 仅目录，不提交结果 |
| `tmp/` | 可删除临时文件 | 仅目录 |

## 配置与运行数据流

```mermaid
flowchart LR
    J["JSON configs"] --> L["common.config_loader"]
    L --> V["common.validation"]
    V --> N["common.naming"]
    N --> B["abaqus_model.model_builder"]
    B --> I["CAE / INP"]
    I --> M["jobs.job_manager"]
    M --> O["ODB and solver logs"]
    O --> P["postprocess.odb_reader"]
    P --> R["CSV / figures / report"]
```

Milestone 1 的流在 `common.naming` 结束；右侧 Abaqus 流尚未实现。

## Abaqus 模型构建流程（Milestone 2 目标）

1. 入口脚本解析一个基准配置路径。
2. `config_loader` 加载并验证完整 bundle。
3. `naming` 生成案例、模型和 Job 名；`paths` 生成隔离输出目录。
4. `model_builder` 按固定顺序调用几何、材料、装配、Step、BC、接触、网格与输出模块。
5. 在保存或写 INP 前检查必需集合、Surface、Section、Interaction 和 Output。
6. 保存完整配置 manifest、CAE 与 INP；不在 INP 中维护第二份建模逻辑。
7. data check 成功后才允许进入真实求解。

## ODB 后处理流程（Milestone 3 目标）

`odb_reader` 是唯一 ODB 访问边界。它向力历史、损伤、表面轮廓和报告模块提供普通 Python 数据。任何指标必须记录来源 Step、Region、变量名与单位。报告同时保存完整配置、Abaqus 版本、Job 状态和能量检查。

## 允许的依赖方向

- 所有包可依赖 `src/common`；`src/common` 不依赖其他项目包。
- `src/abaqus_model` 可依赖 `microstructure` 和 `materials`。
- `src/jobs` 可接收构建结果，但模型构建代码不得反向依赖 Job 提交。
- `src/postprocess` 不依赖模型构建细节，只依赖普通数据契约与 ODB API。
- `scripts` 可组合模块，但模块不得依赖 `scripts`。

## 禁止的依赖与行为

- `src/common` 中出现 `abaqus`、`odbAccess` 等导入；
- 从配置或源码解析本机绝对路径；
- 在 Job、后处理或脚本入口复制建模逻辑；
- 为修复运行而直接编辑生成 INP，却不同步权威构建模块；
- 将 ODB 对象跨模块长期传递或让报告层直接操作 ODB；
- 默认覆盖已有案例目录；
- 把应力集中、元素损伤或 Job 完成等同于真实材料去除。

