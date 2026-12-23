<!-- mcp-name: io.github.vmware-skills/vmware-nsx -->

MCP 接入：[定位、连接方式、安全与审计指南](https://github.com/vmware-skills/marketplace/blob/main/docs/mcp-guide-CN.md)。

# VMware-NSX

<!-- weekly-highlights:2026-12-07:start -->
## 本周更新 — 2026 年 12 月 7–13 日

以下区分截至本次更新时的主线改动与已发布内容。

- 发布 1.15.5：静态路由创建、删除与列表 CLI 可显式选择 Tier-0 或 Tier-1，并生成正确的 dry-run 路径。
- 默认仍为 Tier-1，保留已有 --tier1 网关 ID 参数。MCP 与 ops 原已支持该能力，本次补齐 CLI。
- 契约与模拟检查通过，不宣称新增真实 NSX API 验收。

详见[发布说明](RELEASE_NOTES.md)。
<!-- weekly-highlights:2026-12-07:end -->

<a id="readme-overview"></a>

通过专业工具调查和管理 VMware NSX 网络。

[English](https://github.com/vmware-skills/VMware-NSX/blob/main/README.md) · 简体中文

社区维护 · MIT 开源 · 非 VMware/Broadcom 官方产品。

[![24 秒调查示意演示](https://raw.githubusercontent.com/vmware-skills/marketplace/main/assets/demos/vmware-skills-zh.gif)](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-zh.mp4)

GIF 使用合成数据；视频包含脱敏的历史截图。[下载家族 AI 配音介绍（约 3 分钟）](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-zh.mp4)

<a id="readme-capabilities-and-workflows"></a>

## 能解决什么问题？

- 处理网段、网关、NAT 与 IP 地址池。
- 检查 BGP、路由与 Fabric 健康。
- 让配置操作明确且可审计。

<a id="readme-quick-start"></a>

## 快速开始

安装已发布 CLI，并查看可用命令：

```sh
uv tool install vmware-nsx-mgmt==1.15.6
vmware-nsx --help
```

需要 uv 与 Python >=3.10。远程查询前，在本地配置目标与凭据。[配置指南](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/references/setup-guide.md)。

完成本地配置后可一键安装：[Claude Desktop 扩展（.mcpb）](https://github.com/vmware-skills/VMware-NSX/releases/download/v1.15.6/vmware-nsx-1.15.6.mcpb) · [在 VS Code 中安装](https://insiders.vscode.dev/redirect/mcp/install?name=vmware-nsx&config=%7B%22type%22%3A%22stdio%22%2C%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22--from%22%2C%22vmware-nsx-mgmt%3D%3D1.15.6%22%2C%22vmware-nsx-mcp%22%5D%7D)。两者运行同一个固定的 1.15.6 版本。桌面扩展默认只提供只读工具，需要写操作时把“Tools to offer”改为 `all`。

Agent 宿主安装见本模块的[配置指南](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/references/setup-guide.md)，以及 [Cursor、Codex、Gemini CLI、Cline 与本地模型示例](https://github.com/vmware-skills/marketplace/blob/main/docs/agent-hosts-CN.md)。WorkBuddy 用户可在 [SkillHub](https://skillhub.cn) 搜索 `vmware-nsx` 安装技能，并按 [WorkBuddy 说明](https://github.com/vmware-skills/marketplace/blob/main/docs/agent-hosts-CN.md#workbuddy) 注册 MCP。

选模型可用[共享模型自测流程](https://github.com/vmware-skills/marketplace/blob/main/model-fit/RUNNER-CN.md)：统一任务、复核质量与安全，再按任务组选择最小已测通过配置；不代表生产质量保证。

<a id="readme-safety-and-audit"></a>

## 使用边界

包含网络配置写操作。NSX 权限与本地 Policy 继续生效；破坏性操作确认门不替代独立授权。

<a id="readme-mcp-configuration"></a> <a id="readme-troubleshooting"></a> <a id="readme-reference"></a>

## 详细文档

- [能力范围](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/references/capabilities.md)
- [CLI 用法](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/references/cli-reference.md)
- [Agent 使用约束](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/references/agent-guardrails.md)
- [详细用法与架构](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/references/detailed-guide-CN.md)
- [MCP 启动配置](https://github.com/vmware-skills/VMware-NSX/blob/main/.mcp.json)
- [唯一技能指令正本](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/SKILL.md)

<a id="readme-companion-skills"></a>

属于 [VMware Skills 家族](https://github.com/vmware-skills/marketplace/blob/main/README-CN.md)：15 个 skill、14 个 MCP server 与一个共享 Policy 库。如果对你有用，欢迎 Star 家族门户。

<a id="readme-license"></a>

[问题与反馈](https://github.com/vmware-skills/VMware-NSX/issues) · [MIT](https://opensource.org/license/mit/)

## MCP 结果契约

支持 offset 的列表提供 `next_offset`，值为 null 时停止翻页，不要用 `truncated` 循环。失败调用由 Policy 1.26.0 提供 `structuredContent.vmware_error`。保留原有文本、旧标记、成功值与确认机制。详见[契约说明](https://github.com/vmware-skills/VMware-NSX/blob/main/skills/vmware-nsx/references/mcp-result-contract-CN.md)。

测试：[本地测试与验收边界](TESTING-CN.md)。
