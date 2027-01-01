---
name: cinematic-previz
metadata:
  author: "星迹"
  version: "0.6.0"
  plugin_version: "0.6.0"
description: Use when creating or revising 小说或文本转分镜脚本、LibTV 脚本生成器同款 Script V2、漫剧、短剧、导演分镜、Excel分镜与补图、Blender 白模预演、首帧生图、AI 视频、镜头接力、漫剧项目目录整理与回收恢复，或在 Updream、即梦使用 MCP 浏览器插件操作节点、多聊天分工和初始化工作区，或通过 LibTV 官方 Remote MCP 复用素材与整理画布；不用于单独建模或普通视频转码。
---

# 星迹的AIGC

作者：星迹。调用名 `$cinematic-previz`；内容及配对声明0.6.0不等于完整插件已发布，见[维护指南](references/maintenance-release.md)。按本次任务读取下表，不默认启动整片制作。

## 每次调用前检查同步

运行 `python "<skill-dir>/scripts/sync_from_project.py"`。仅在current/updated后重新读返回的SKILL和本次参考；同步器自身更新则再运行一次。失败保留改动与活锁并报告，不能绕过。独立模式见[运行规则](references/workflow.md#每次调用前确认独立模式或项目同步模式)。

## 范围与关键边界

小说、章节或场次文本转分镜脚本，或指定 LibTV 同款，先读 `script-v2`（[写法与样例](references/script-v2.md)）。默认在本地交付14列文字表，按段叙事和朗读排5–15秒，采用该模块的静帧与运动词格式。下方15秒、Excel和制作词规则适用于制作交付。仅改文学剧本或明确指定其他格式时沿用用户要求。操作真实画布再读 `platform.libtv`。

每次读[core](references/core.md)，沿用已有原稿、版本、审核和授权。新项目进入制作按stages：文档剧本通过后做Excel/资产/首帧，含图Excel通过后生成视频，OpenCut剪辑；只写词或查询时完成当前交付。

资产按本次镜头的实际用途选择。人物、场景、表情、物品是分类，不是每镜必须凑齐的四套图；不因露脸、物件入画、旧台账有记录或参考栏为空就补图。已有整图足以表达的局部不重复裁出、上传或连接；历史辅助裁片保留档案，仅在明确需要独立控制且已核对有效时采用。

默认先核算朗读，再排每15秒一个multi_shot包；Excel主表一包一行，六项指导仅在“提示词指导”分表，不增“来源位置”列。完整词保留[分层格式与校验](references/prompts.md#提示词正文交付检查)。实际生成逐字取主表已审原词；缺素材直接告知用户，缺已审词或平台完整读回不一致时暂停该任务；continue原样用实际出点尾帧；未要求不制规划尾帧。未执行、缺素材与待审核如实标记。

Excel分镜默认交付含图版。每个15秒包生成并校准段首帧和每次包内切镜后的起幅，已核对合格的同镜起幅可复用。实图按时码嵌入主表D列并逐镜复查，详见[Excel实图补齐与摆放](references/director.md#excel实图补齐与摆放)。明确仅交文字或限改局部时按用户范围。

修订现有交付物时，默认在原路径和原文件名上更新，再打开原文件核对。用户明确要求另存或独立版本时才另交副本。详见[核心规则](references/core.md#共享范围与操作边界)。

## 按任务读取

用 `python "<skill-dir>/scripts/read_modules.py" read <模块ID>` 读取，同脚本tree命令查ID；[索引](module-index.json)自动带入core、父节点和必要依赖。仅追加当前任务触发的专项；完整分镜保留必需设计与交付。

| 触发条件 | 读取模块 |
| --- | --- |
| 新写、回填或改视频词（含局部） | prompts；必读「编号、引用与重复强化」与交付检查。平台支持时实绑 @，保存后重开验收 |
| 制作/修改/交付Excel分镜 | storyboard；按[实图补齐与摆放](references/director.md#excel实图补齐与摆放)完成复用、补图、按栏嵌入与导出复查 |
| 查或改风格/表演/打光/声音 | 对应style / performance / lighting / sound |
| 确定使用某种运镜/转场 | 对应camera.<方法> / transitions.<方法> |
| 制作人物/表情/物品资产 | 对应character-assets / expression-assets / prop-assets |
| 制作全景底板、俯视调度图或跨机位场景参考 | scene-assets；按镜头覆盖和空间精度选择场次总览、机位底图或三维底模 |
| 制作首帧/三维预演 | previs.start / previs.3d |
| 排时长或核算朗读 | timing |
| 实际生成或重生成视频 | generation；先用实际提交秒数核对发声窗口，任务间续接再加handoff |
| 实际操作某平台 | 只读相应platform模块；新增、迁入、合并或整理Updream节点都读platform.layout；跨项目每批先留空区、核对迁入，再自动排版和验收 |
| 整理记录/项目/交付 | 对应records / organization / delivery；完整制作读workflow |
| 采用课堂方法或查60项镜头 | camera.classroom；[课件适用条件](references/classroom-storyboard.md) |
| 修改skill或排查工具 | runtime及[维护指南](references/maintenance-release.md)；反馈按platform.feedback |

## 维护收尾

修改注册来源，验证后同步安装并读回。已有GitHub备份授权时，精确提交本轮范围、正常推送并验远端文件；失败记backup_pending。未授权不自行公开，不把skill_only说成完整Bridge插件。

## 可视化查看

需要查看状态或读取链时用[本机查看器](references/dashboard.md)。页面选择不代替正文条件、项目审核或执行授权。
