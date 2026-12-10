# 私有使用经验（运行时数据目录）

本目录用于用户自己的 Logo 设计与动效经验。发布时没有任何个人经验记录。Agent 在项目过程中按 `references/experience-data.md` 写入 `records/`。如需迁移，由用户单独备份；不要提交到公开仓库。不同用户必须使用不同目录。

一条 JSON 草稿示例（仅说明格式，不是预置经验）：

```json
{
  "project": "example-logo",
  "style": "none",
  "kind": "critique",
  "scope": "project",
  "status": "hypothesis",
  "title": "检查某个动作衔接",
  "observation": "用户指出中间段不自然",
  "hypothesis": "可能存在速度突变，尚待验证",
  "action": "准备对比交接点前后的相邻帧",
  "result": "尚未完成验证",
  "evidence": ["preview-v1.mp4"],
  "tags": ["motion", "continuity"],
  "reuse_approved": false
}
```

`id` 与 `created_at` 由 CLI 生成。`supersedes` 可选，值为同项目的旧记录 ID。跨项目复用需要显式 `reuse_approved: true`，`status` 为 `tested` 或 `user-confirmed`，且 `scope` 为 `general` 或已挂载的 `style`；仍不自动覆盖当前项目规范。

本目录默认是当前 Skill 的 `data/`。若只读或会话文件不持久，配置独立可写的 `LOGO_MOTION_DATA_DIR` 或在命令前加 `--data-dir /user/authorized/path`。用户不想记录时不写入。
