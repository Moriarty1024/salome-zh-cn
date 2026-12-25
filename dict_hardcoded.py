"""Translations for SALOME strings that bypass Qt .qm/.ts catalogs.

Covers:
* action_assets.json names/tooltips (SALOME's own action asset system)
* Hardcoded C++ menu labels, dialog titles and exception messages
* XML help menu parameter names (LightApp.xml)
* Shortcut manager dialog strings (libsuit.so)

Also used by runtime_shim.py to translate Qt widgets/dialogs created from
hardcoded English literals at runtime.
"""

# Exact English -> Chinese for hardcoded UI strings
HARDCODED = {
    # --- Help menu & XML resource names ---
    "User's Guide": "用户指南",
    "Developer's Guide": "开发者指南",
    "Developer resources": "开发者资源",
    "User's Guide/GUI module": "用户指南/GUI 模块",
    "Developer's Guide/GUI module": "开发者指南/GUI 模块",
    "Developer's Guide/KERNEL module": "开发者指南/KERNEL 模块",

    # --- Error dialogs / exceptions ---
    "Fatal error": "致命错误",
    "Engine Error": "引擎错误",
    "Engine Warning": "引擎警告",
    "Internal SALOME Error": "SALOME 内部错误",
    "Salome Exception": "SALOME 异常",
    "Unknown Exception": "未知异常",
    "Unknown Exception caught": "捕获到未知异常",
    "Caught unknown exception.": "捕获到未知异常。",
    "Unknown exception was caught !!!": "捕获到未知异常！",
    "Unexpected exception": "意外异常",
    "Unknown Exception: unable to contact the naming service": "未知异常：无法连接命名服务",
    "Caught exception: Naming Service Unreachable": "捕获异常：命名服务不可达",
    "SALOME CORBA Exception Type invalid": "SALOME CORBA 异常类型无效",
    "Error: Cannot resolve ContainerManager in Naming Service": "错误：无法在命名服务中解析 ContainerManager",
    "Error: Cannot resolve ResourceManager in Naming Service": "错误：无法在命名服务中解析 ResourceManager",
    "Message text unavailable": "消息文本不可用",
    "Not implemented": "未实现",
    "Not enough space on disk, or you haven't permissions to write this directory":
        "磁盘空间不足，或没有写入此目录的权限",
    "Import driver failed": "导入驱动失败",
    "Can not open file": "无法打开文件",
    "Can not set content from file": "无法从文件设置内容",
    "Warning: library": "警告：库",
    "All files": "所有文件",
    "Salome extension files": "SALOME 扩展文件",
    "Interface Applicative": "应用界面",
    "Adding an extension was cancelled.": "已取消添加扩展。",
    "Removing of an extension was cancelled": "已取消移除扩展",
    "Module was removed": "模块已移除",
    "An extension's action was inserted": "已插入扩展动作",
    "Extension's action was removed": "已移除扩展动作",
    "Check dependencies to update extensions actions...": "正在检查依赖关系以更新扩展动作……",
    "Restore visual state: Unknow error, Can't create a view!": "恢复视图状态：未知错误，无法创建视图！",
    "it seems Save() was called from outside GUI": "似乎 Save() 是在图形界面之外调用的",
    "Father SObject is not found. Problem ??": "未找到父 SObject，存在问题？",
    "Father data object is not found. Problem ??": "未找到父数据对象，存在问题？",
    "Object Browser not found. Problem ??": "未找到对象浏览器，存在问题？",
    "has not father component. Problem ??": "没有父组件，存在问题？",
    "is already added. Problem ??": "已添加，存在问题？",
    "Want to modify an unknown object": "试图修改未知对象",
    "Want to remove an unknown object": "试图移除未知对象",
    "Unknown event:": "未知事件：",
    "Trace -": "跟踪 -",
    "Infos -": "信息 -",

    # --- Shortcut manager / preferences (libsuit.so) ---
    "Action ID:": "动作 ID：",
    "Module ID:": "模块 ID：",
    "Key sequence": "快捷键序列",
    "Change key sequence": "更改快捷键序列",
    "Find action": "查找动作",
    "Find shortcut": "查找快捷键",
    "Bound      key sequence:": "已绑定快捷键序列：",
    "Registered key sequence:": "已注册快捷键序列：",
    "Shortcuts inversed:": "快捷键冲突：",
    "Inactive modules": "未启用模块",
    "Unavailable actions": "不可用动作",
    "Invalid shortcuts": "无效快捷键",
    "Invalid shortcuts in preferences": "首选项中的快捷键无效",
    "Invalid module IDs": "无效的模块 ID",
    "No conflicts.": "无冲突。",
    "Disable shortcut.": "禁用快捷键。",
    "Double click to edit key sequence.": "双击以编辑快捷键序列。",
    "Double click to start.": "双击以启动。",
    "Restore the currently applied key sequence.": "恢复当前应用的快捷键序列。",
    "These shortcuts will be disabled on confirm:": "确认后将禁用以下快捷键：",
    "Fix the following entries in the preference files manually": "请手动修正首选项文件中的以下条目",
    "Action registration id is already in use: %d": "动作注册 ID 已被占用：%d",
    "Default: %M - viewer %V": "默认：%M - 视图 %V",

    # --- action_assets.json (GUI / GEOM / SHAPER) ---
    "Save As...": "另存为...",
    "Dump Study...": "导出研究脚本...",
    "Load Script...": "加载脚本...",
    "Preferences...": "首选项...",
    "Catalog Generator": "目录生成器",
    "Status Bar": "状态栏",
    "View Point": "视点",
    "Split Horizontally": "水平拆分",
    "Split Vertically": "垂直拆分",
    "GL 2D view": "GL 2D 视图",
    "Create new GL 2D view": "新建 GL 2D 视图",
    "Graphics view": "图形视图",
    "Create new Graphics view": "新建图形视图",
    "Plot 2D view": "2D 绘图视图",
    "Create new Plot 2D view": "新建 2D 绘图视图",
    "OCC 3D view": "OCC 3D 视图",
    "Create new OCC 3D view": "新建 OCC 3D 视图",
    "VTK 3D view": "VTK 3D 视图",
    "Create new VTK 3D view": "新建 VTK 3D 视图",
    "QxScene 2D view": "QxScene 2D 视图",
    "Create new QxScene 2D view": "新建 QxScene 2D 视图",
    "Python view": "Python 视图",
    "Create new Python view": "新建 Python 视图",
    "ParaView3D view": "ParaView 3D 视图",
    "Create new ParaView3D view": "新建 ParaView 3D 视图",
    "Create new ParaView view": "新建 ParaView 视图",
    "QtView view": "QtView 视图",
    "Create new QtView view": "新建 QtView 视图",
    "Increase number of isolines": "增加等参线数量",
    "Decrease number of isolines": "减少等参线数量",
    "Increase transparency": "提高透明度",
    "Decrease transparency": "降低透明度",
    "Create midsurfaces": "创建中面",
    "Offset (3D)": "偏置（3D）",
    "Offset face or shell": "偏置面或壳",
    "Thickness (3D)": "厚度（3D）",
    "Thicken faces": "加厚面",
    "Import a picture from an image file": "从图像文件导入图片",
    "Import points": "导入点",
    "Import parameters": "导入参数",
    "Pipe network": "管网",
    "Create a network of pipes": "创建管网",
    "Add Parameter": "添加参数",
    "Add a new parameter": "添加一个新参数",
    "Allows to remove extra edges and merge edges and faces that lie on a common geometry":
        "可移除多余边，并合并位于同一几何上的边与面",

    # --- Runtime dialog / message fragments ---
    "Error:": "错误：",
    "Warning:": "警告：",
    "Error in command or input data": "命令或输入数据有误",
    "Execution was run, but has failed": "已执行，但失败",
    "Execution has been stopped. Quite possible, an exception was raised":
        "执行已停止，很可能引发了异常",
    "Wrong format of the imported file. Can't import file.": "导入文件格式错误，无法导入。",
    "No geometrical data in the imported file.": "导入文件中没有几何数据。",
    "Bad value for EdgeLineWidth": "EdgeLineWidth 参数值无效",
    "Bad value for MarkerScale": "MarkerScale 参数值无效",
    "Geometry already set.": "几何已设置。",
    "Geometry is read only.": "几何为只读。",
    "Geometry is null": "几何为空",
    "Field not found.": "未找到字段。",
    "Invalid shape type": "形状类型无效",
    "Cannot build triangulation on the shape": "无法为该形状构建三角剖分",
    "Contour to close": "待闭合轮廓",
    "Close by common vertex": "通过公共顶点闭合",
    "Reference not found:": "未找到引用：",
    "Invalid arguments": "参数无效",
    "Unexpected error": "意外错误",
    "Normal end of:": "正常结束：",
    "Abort coupling": "中止耦合",
}

# Regex rules applied by the runtime shim to dynamically assembled strings.
# Each entry is (pattern, replacement) for re.sub.
REGEX_RULES = [
    (r"Salome Exception\s*:\s*", "SALOME 异常："),
    (r"Salome Exception", "SALOME 异常"),
    (r"Error:\s*Cannot resolve\s+(\w+)\s+in Naming Service",
     r"错误：无法在命名服务中解析 \1"),
    (r"Caught exception:\s*Naming Service Unreachable",
     "捕获异常：命名服务不可达"),
    (r"Unknown Exception:\s*unable to contact the naming service",
     "未知异常：无法连接命名服务"),
    (r"OCCT Exception:\s*", "OCCT 异常："),
    (r"Error:\s*Can't Invoke method\s+(\S+)", r"错误：无法调用方法 \1"),
    (r"^Error:\s*", "错误："),
    (r"^Warning:\s*", "警告："),
]

# XML help section parameter names in LightApp.xml that SALOME displays as menu items.
XML_HELP_KEYS = {
    "User's Guide/GUI module": "用户指南/GUI 模块",
    "Developer's Guide/GUI module": "开发者指南/GUI 模块",
    "Developer's Guide/KERNEL module": "开发者指南/KERNEL 模块",
    "Developer resources": "开发者资源",
}

# Bare .ts source keys whose English text is absent from official catalogs.
# Applied by (src_key -> translation) before exact dictionary lookup.
KEY_OVERRIDES = {
    "HYBRID_NbOfBoundaryLayers": "边界层数",
    "HYBRID_HeightFirstLayer": "首层高度",
    "HYBRID_BoundaryLayersProgression": "边界层渐变率",
}
