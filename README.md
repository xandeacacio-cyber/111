# 环境监测数据分析系统

这是《Python 编程基础》实验四的小型数据分析项目，包含数据清洗、统计图表、自动化测试、项目报告和协作说明。输入为**教学模拟数据**，不代表真实环境监测结果，也不使用官方空气质量分级标准。

## 功能

- 读取 CSV，并检查日期、站点、PM2.5、温度和湿度字段。
- 对同一站点同一天的重复记录去重；处理缺失值、负值和超出 0～100% 的湿度。
- 输出逐日统计、站点统计、关注记录、清洗后的数据、摘要 JSON 和 SVG 趋势图。
- `--alert-threshold` 是实验演示阈值，默认 35 µg/m³，可自行调整；它**不是**官方空气质量标准。

## 运行

本机用 Python 3.14.5、Pandas 3.1.1、NumPy 2.5.4 验证。

```powershell
python -m pip install -r requirements.txt
python src/environment_monitor.py --input data/simulated_environment.csv --output results
python -m unittest discover -s tests -v
```

可在 VS Code 或 PyCharm 中打开本目录运行。结果写入 `results/`。在本机，`python` 指向已安装 Pandas 和 NumPy 的 Python 3.14。

## 数据与清洗约定

输入字段：`date,station,pm25,temperature_c,humidity_pct`。PM2.5 单位为 µg/m³，温度单位为 °C，湿度单位为 %。

1. 删除无效日期、空站点和同一站点同一天的重复记录，重复时保留第一条。
2. 负的 PM2.5、0～100 范围之外的湿度设为缺失；文本数值转换失败也设为缺失。
3. PM2.5 只在同站点的内部缺口做线性插值；边界缺失行删除。温度和湿度用同站点中位数填补；若整站均缺失则删除。
4. 超过演示阈值的 PM2.5 记录列入关注列表。

## 协作流程

建议使用 `main` 作为稳定分支，功能开发使用 `feature/analysis` 等分支。提交前运行测试；通过 Pull Request 合并，并由另一名成员进行 Code Review。当前已在 GitHub 创建 [Pull Request #1](https://github.com/xandeacacio-cyber/111/pull/1)，尚未合并，也没有其他成员的 Code Review。本地 Git 记录仅用于演示分支、提交和冲突解决，未冒充多人协作。远端历史与本地历史的区别见 `docs/COLLABORATION.md`。

配套报告见 `docs/项目报告.pdf`。
