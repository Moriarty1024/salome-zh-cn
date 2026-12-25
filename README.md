# SALOME 9.16.0 简体中文语言包（zh_CN）

完全复用 SALOME 原生资源机制，**未修改任何 `.so` 二进制文件**，所有改动均可一键还原：

1. `LightApp.xml` 的 `<parameter name="languages" value="en,fr,ja,zh_CN"/>` 注册语言
2. `QtxResourceMgr` 按模板 `%P_msg_%L.qm` 自动加载各模块的 `*_msg_zh_CN.qm`
3. SHAPER 模块使用独立的 Qt `.ts` 翻译机制，按 `<Base>_msg_<语言>.ts` 加载 XML 特征提示与标签
4. `action_assets.json` 的 `langDependentAssets` 新增 `zh_CN` 分支，覆盖菜单名称与悬浮提示
5. 少量在 C++ 中硬编码、完全绕过 Qt 翻译系统的弹窗/菜单（如 `Fatal error`、`User's Guide`），由 `runtime_shim.py` 作为 `sitecustomize.py` 注入 SALOME 的 Python 启动路径，在运行时翻译 `QMessageBox`、`QAction`、`QDialog` 文本
6. **SALOME 模块名称保留原始英文**：`Shaper`、`Geometry`、`Mesh`、`ParaViS`、`YACS`、`JobManager`、`Eficas`、`ADAO`、`HexaBlock`、`Homard`、`Fields`、`Hello`、`PyHello`、`PERSALYS` 等在整个程序中（模块工具栏、模块菜单、首选项、弹窗、提示）一律保持英文，由 `dict_modules.py` 统一保护

与官方 `en` / `fr` / `ja` 走同一条代码路径，可在「首选项 → 语言」中自由切换。

## 特性

- 覆盖菜单、对话框、工具栏按钮、**鼠标悬浮提示（tooltip）**、SHAPER 特征参数提示、帮助菜单与错误弹窗
- 合并官方 `en` / `fr` / `ja` 三套 `.qm` 的消息键：官方英文 `.qm` 并不完整，许多悬浮提示（如 HexaBlock 的 `Make symmetry`）仅存在于法文/日文 `.qm` 的英文 `<source>` 中，合并后全部恢复并汉化
- 无英文 `.qm` 的模块以 `<source>` 英文原文为基准，杜绝 `Appliquer`、`Importer`、`Fermer` 等法文残留
- 同时生成 SHAPER 13 个插件的 `*_msg_zh_CN.ts`，覆盖 `plugin-*.xml` / `*_widget.xml` 中的 tooltip、label、title、placeholder 与诊断消息
- 为 3 个 `action_assets.json` 生成 `zh_CN` 分支（411 个菜单/提示节点）
- 运行时翻译层处理 C++ 硬编码字符串与动态拼接的异常消息（`Salome Exception : Error: Cannot resolve ... in Naming Service` 等）
- 不出现裸 key，`%1` 等 Qt 占位符与 `&` 加速键完整保留
- **默认只读构建**：不改动系统或 SALOME 安装目录，全部产物输出到 `dist/`

## 构建（只读参考，不修改 SALOME）

```bash
python3 build_zh_cn.py path/to/Salome
# 例如 python3 build_zh_cn.py /opt/salome
```

也可用 `SALOME_ROOT` 环境变量指定安装目录（省略参数时自动探测 `/opt/salome`、`/opt/SALOME-9.16.0`、`~/Applications/SALOME-9.16.0` 等常见路径）：

```bash
SALOME_ROOT=/opt/salome python3 build_zh_cn.py
```

脚本**只读取** SALOME 的官方 `en/fr/ja` 资源与 `lconvert`/`lrelease` 工具，并在项目 `dist/` 下生成：

| 产物 | 说明 |
| --- | --- |
| `dist/qm/**/*_msg_zh_CN.qm` | 64 个模块的 Qt 中文语言包 |
| `dist/shaper/*_msg_zh_CN.ts` | 13 个 SHAPER 插件的中文翻译源 |
| `dist/BINARIES-CO8/**/action_assets.json` | 带 `zh_CN` 分支的 3 个菜单资源 |
| `dist/BINARIES-CO8/GUI/.../LightApp.xml` | 注册 `zh_CN` 并汉化帮助菜单参数名 |
| `dist/sitecustomize.py` | 运行时翻译层 |
| `dist/manifest.json` | 上述产物与 SALOME 安装路径的映射清单 |

同时会在项目 `ts/` 与 `ts/shaper/` 输出可编辑的 `.ts` 翻译源（同名模块按父目录区分，避免覆盖），方便导入 Qt Linguist 校对。

## 安装到 SALOME（可选）

确认 `dist/` 中的产物无误后，显式执行安装：

```bash
python3 build_zh_cn.py --install path/to/Salome
```

脚本会：
1. 按 `dist/manifest.json` 将 64 个 `*_msg_zh_CN.qm` 和 13 个 SHAPER `*_msg_zh_CN.ts` 复制到对应模块资源目录
2. 覆盖 `LightApp.xml` 与 3 个 `action_assets.json`（原文件备份为 `.orig`）
3. 将 `runtime_shim.py` 安装为 `SALOME/bin/salome/appliskel/sitecustomize.py`（备份为 `sitecustomize.py.orig`）

若需将中文设为默认语言，可在 SALOME 的「编辑 → 首选项 → 语言」中选择 `zh_CN`，或启动时指定：

```bash
cd /path/to/Salome && ./run_salome.sh --language=zh_CN
```

## 翻译覆盖

- 词典合计 **6772 条**唯一精确译文（6 个词典文件）+ 9 条动态异常正则规则 + 18 个受保护英文模块名
- Qt `.qm` 语言包：全部 64 个模块 **8908/8947（99.6%）**，其中 39 处为模块名称按设计保留英文；其余剩余均为坐标轴、单位与算法/格式/单元类型缩写
- SHAPER `.ts` 语言包：**3837/3868（99.2%）**，剩余为 `DX`/`STEP`/`XAO`/`OX` 等符号与格式名
- `action_assets.json`：`zh_CN` 分支 774 条中仅 `BREP`/`IGES`/`STEP`/`STL`/`VTK`/`XAO` 6 个格式名保留原文
- 法文残留 **0**、裸 key **0**、占位符不一致 **0**、原始消息键缺失 **0**

## 补全翻译 / 重新生成

编辑任一词典（`key` 为英文原文，`value` 为简体中文），然后重新运行 `build_zh_cn.py`：

| 文件 | 用途 |
| --- | --- |
| `dict_entries.py` | 基础词典（`EXACT` / `PREFIX` / `FR_EXACT` / `KEY_OVERRIDES`） |
| `dict_extra.py` | 补充词典（菜单、对话框、长提示句） |
| `dict_tooltips.py` | 由多语言 `.qm` 合并恢复的悬浮提示与消息译文 |
| `dict_shaper.py` | SHAPER 插件 XML 提示/标签及诊断消息（`SHAPER` / `SHAPER_PATTERNS`） |
| `dict_hardcoded.py` | C++ 硬编码弹窗/菜单/异常、`action_assets.json` 与帮助菜单（`HARDCODED` / `REGEX_RULES` / `XML_HELP_KEYS` / `KEY_OVERRIDES`） |
| `dict_modules.py` | 保留原始英文的模块名白名单（`PROTECTED_MODULES` / `MODULE_KEYS`） |
| `runtime_shim.py` | 运行时翻译层模板，安装为 `sitecustomize.py` |
| `build_zh_cn.py` | 生成脚本（合并 en/fr/ja、SHAPER、JSON → 套用词典 → `lrelease` 编译 + 资源补丁） |
| `ts/`、`ts/shaper/` | 各模块生成的可编辑翻译源文件，可导入 Qt Linguist 继续校对 |
| `dist/`、`untranslated_report.txt` | 构建产物与未译词条报告，可按需要决定是否纳入版本库 |

加载优先级：`dict_entries.py` < `dict_extra.py` < `dict_tooltips.py` < `dict_shaper.py` < `dict_hardcoded.py`；`dict_modules.PROTECTED_MODULES` 优先级最高，始终保留英文。

## 卸载 / 回退

```bash
python3 build_zh_cn.py --restore path/to/Salome
ROOT=/path/to/Salome
find "$ROOT/BINARIES-CO8" \( -name '*_msg_zh_CN.qm' -o -name '*_msg_zh_CN.ts' \) -delete
```

再把 SALOME 配置中的 `language` 改回 `en` 即可。`--restore` 会依据 `.orig` 备份还原所有被修改的 XML/JSON 并移除 `sitecustomize.py`，不触碰任何原始英文/法文/日文语言包。

## 开源说明

项目仅包含 Python 脚本与词典，无任何第三方依赖（仅需 SALOME 自带的 `lconvert` / `lrelease`）；可在任意 SALOME 9.16.0 安装上以只读方式重新生成语言包。`dist/` 与 `untranslated_report.txt` 是本机构建产物（含本机绝对路径），已由 `.gitignore` 排除，不纳入版本库。欢迎补充或修正词条后提交 PR。
