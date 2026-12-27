# Git 协作记录

## 已实际完成的本地操作

1. 在 `main` 初始化项目，提交 README、依赖和模拟数据。
2. 创建 `feature/analysis` 分支，提交数据清洗、统计、SVG 图表和测试。
3. 两个分支分别修改 README 的同一段，合并时产生内容冲突。
4. 人工保留两侧有用内容，删除冲突标记，完成合并提交。
5. 运行 `python -m unittest discover -s tests -v`，两项测试通过。

本地提交身份为 **Codex (实验演示)**。这些记录只证明单机 Git 流程，不代表有其他同学参与。

## GitHub 状态

项目尚未推送到 GitHub，未创建 Pull Request，也没有来自其他成员的 Code Review。当前连接可读取 GitHub 账户，但网页创建仓库需要用户在浏览器登录。请勿把本地合并记录当作真实团队审核。

登录 GitHub 并创建私有仓库后，可在项目目录运行：

```text
git remote add origin <仓库 HTTPS 地址>
git push -u origin main
```

团队协作时，新任务应从 `main` 创建新分支，推送后通过 Pull Request 请求另一名成员审查，通过后再合并。
