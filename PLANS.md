# Implementation plans

## Milestone 0 — Environment audit

Status: complete.

- 枚举当前 MCP / plugin / resource 能力；
- 检查本机 Abaqus、普通 Python、Abaqus Python、系统和编译器；
- 检查 FlexNet 与 DSLS 返回；
- 用 noGUI 脚本真实创建内存 CAE 模型；
- 把失败尝试、兼容性修正与最终结果写入环境审计。

验收证据位于 `docs/model_definition/environment_audit.md`。没有运行 solver Job。

## Milestone 1 — Project skeleton

Status: complete.

- 建立约定目录和 Git 仓库；
- 建立根文档、决策、参数来源与验证文档；
- 建立四份 JSON 配置；
- 实现纯 Python 配置加载、校验、路径和案例命名；
- 建立普通 Python 单元测试；
- 为后续功能建立空壳权威模块，不实现物理模型。

验收结果：普通 Python 3.12.7 与 Abaqus Python 3.10.5 均通过 12 项单元测试；CAE noGUI 冒烟测试再次通过。未生成 CAE/INP，未提交 solver Job。

## Milestone 2 — Minimal continuous elastic indentation model

Status: complete (engineering/numerical baseline; physical calibration not claimed).

目标：从 `configs/baseline_elastic_continuous_2d.json` 无手工操作地生成二维平面应变 CAE、INP 与最小 Explicit 压入结果。工件由单一 Part 分区为 Grain A/B；两区使用完全相同的各向同性线弹性材料，晶界共享节点且完全连续。本里程碑不运行水平划擦，不启用晶体取向、cohesive、损伤、元素删除、Voronoi 或参数扫描。

### 2.0 前置门槛

1. 重跑纯 Python 与 Abaqus Python 单元测试。
2. 重跑 noGUI 环境冒烟测试。
3. 确认 FlexNet 的 `cae_nogui`、`explicit`、`cpus` 特征仍可见。
4. 以决策记录明确 Milestone 2 连续晶界以及 Milestone 5 cohesive 拓扑边界。

通过标准：上述测试全部有真实日志；任何失败先更新环境审计，不绕过。

### 2.1 纯数据契约

1. 在 `microstructure/bicrystal.py` 定义两个晶粒区域、晶界位置/角度和命名契约。
2. 扩展通用校验；倾斜晶界完整穿过工件和划擦路径跨越晶界规则仅约束相应的禁用模板。
3. 在 `naming.py` 增加模型名、Job 名长度限制与 Abaqus 合法字符规则。
4. 保存每次运行的完整 resolved bundle 和摘要 manifest。

测试：普通 Python 单元测试覆盖垂直/倾斜边界、非法路径与命名碰撞。

### 2.2 几何与装配

1. `geometry.py` 创建二维平面可变形工件，并按晶界切分 Grain A/B。
2. 创建具有正初始间隙的解析刚体圆形磨粒及参考点。
3. 创建明确的边、面、晶界和参考点集合/Surface。
4. `assembly.py` 实例化、定位并执行结构检查。

通过标准：noGUI 从空 Mdb 生成几何；集合和 Surface 数量与命名断言通过。

### 2.3 材料与 Section

1. `spinel_elastic.py` 实现配置驱动的各向同性线弹性材料。
2. Grain A/B 都引用同一个 Material 和同一个 Section；不创建取向。
3. 不调用 `cohesive_interface.py`，晶界保持共享节点连续。
4. `material_factory.py` 统一创建材料与 Section，拒绝缺少状态/来源的参数。

通过标准：两个实体区域均有 Section 赋值，模型中只存在一个实体 Section、零个晶界 Interaction；所有使用数值来自 resolved 配置。

### 2.4 Step、边界条件与接触

1. `steps.py` 只创建一个 Explicit 压入 Step，并使用配置的 smooth-step amplitude。
2. `boundary_conditions.py` 对底边施加 U2=0，只在一个底部基准节点施加 U1=0；左右侧自由；磨粒参考点 U1=0 并只做竖直压入。
3. `contact.py` 创建硬接触和配置摩擦，避免磨粒初始穿透。

通过标准：圆心初始/最终位置和位移历程终点等于配置公式；约束清单通过自动检查。

### 2.5 网格与输出

1. `mesh.py` 使用 CPE4R，接触区和晶界附近按配置局部加密。
2. 检查最小单元尺寸、晶界两侧兼容性和零/负面积单元。
3. `outputs.py` 创建场变量、磨粒参考点力历史与 Explicit 全局能量历史。
4. 对当前模型不支持的变量显式报错或记录降级，禁止静默丢弃。

通过标准：网格统计进入 manifest；所请求变量在 INP 中可定位。

### 2.6 构建入口与产物隔离

1. `model_builder.py` 是唯一构建编排器；`scripts/build_model.py` 只解析参数。
2. 在 `outputs/<case-name>/` 下建立 `cae/`、`input/`、`logs/`、`odb/`、`figures/`、`tables/`、`reports/`、`manifest.json` 与 `config_resolved.json`。
3. 目录已存在时默认失败；只有显式、受控的重建选项可覆盖非求解产物。
4. 保存 CAE 和写出 INP，不提交求解。

通过标准：删除输出后可重复生成字节等价 manifest 与语义等价 INP。

### 2.7 Data check 与最小 solver 验证

1. 先提交 data check，保存 `.dat/.msg/.sta/.log`。
2. 自动确认无缺失集合、Surface、材料、Section 或 Interaction 引用。
3. data check 通过后，运行极小 Explicit 弹性接触案例以验证求解许可、状态查询和 ODB 生成。
4. 用 `odbAccess` 打开 ODB，仅验证 Step、Frame、场/历史变量存在性；不声称物理正确。

通过标准：真实 Job 状态为 COMPLETED；若失败，保留日志并在 `PROJECT_STATE.md` 记录阻塞，不降低模型要求。

### 2.8 验证与文档

1. 检查两个分区使用同一个各向同性材料和连续共享节点。
2. 对几何尺寸、位移、网格、接触初始间隙和量纲做自动检查。
3. 更新模型定义、参数来源、环境审计、变更日志和项目状态。
4. 形成独立 Milestone 2 Git 提交。

Milestone 2 不包含：水平划擦、晶体取向差异、cohesive、晶界/晶内损伤、元素删除、VUMAT/UMAT、Voronoi、多案例扫描或正式材料去除结论。各向异性双晶模板只为 Milestone 4 留档；cohesive 双晶模板只为 Milestone 5 留档，二者均保持禁用且不得在本次验证中运行。

### Milestone 2 验收结果

- 普通 Python 与 Abaqus Python 均通过 31/31 单元测试；compileall 通过。
- noGUI 生成 CAE/INP；data check 和最小 Explicit Job 均完成；ODB 可打开。
- 案例：`baseline-elastic-continuous-2d-6e3a429cb6`。
- RF2/U2 与 ALLIE/ALLKE/ALLAE/ETOTAL 均存在；最终位移与圆心位置检查通过。
- 峰值动能/内能比 `1.23075056e-4`，峰值人工能/内能比 `6.44929452e-3`。
- 无未解决初始过闭合；模型数量审计通过。

下一唯一优先项：在不增加物理复杂度的前提下，为该连续弹性压入案例建立网格收敛和载荷–位移/接触压力参考回归。
