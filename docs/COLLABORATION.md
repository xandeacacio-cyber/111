# Git 协作记录

## 本地 Git 操作

1. 在 `main` 初始化项目，提交 README、依赖和模拟数据。
2. 创建 `feature/analysis` 分支，提交数据清洗、统计、SVG 图表和测试。
3. 两个分支分别修改 README 的同一段，合并时产生内容冲突。
4. 人工保留两侧有用内容，删除冲突标记，完成合并提交。
5. 运行 `python -m unittest discover -s tests -v`，两项测试通过。

本地提交身份为 **Codex (实验演示)**。这些记录只证明单机 Git 流程，不代表有其他同学参与。

## GitHub 操作

- 仓库：[xandeacacio-cyber/111](https://github.com/xandeacacio-cyber/111)，由用户在 Chrome 中创建，公开可见。
- 已上传项目文件至 `feature/analysis`，并创建 [Pull Request #1](https://github.com/xandeacacio-cyber/111/pull/1) 指向 `main`。
- 本地 `git push` 因连接中断未成功；远端文件通过已连接的 GitHub 接口上传。因此远端提交 SHA 与本地 Git 历史不同。本地完整历史保存在项目 `.git` 目录及交付压缩包中。
- PR 当前尚未合并，也没有来自其他成员的 Code Review。不得将本地冲突解决或自建 PR 说成真实多人审核。

如需完成团队协作环节，应邀请另一名成员审查 PR，按审查意见修改并合并。
