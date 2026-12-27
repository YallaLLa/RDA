# RDA · Research & Discovery Advisor 3.0.0-alpha.6

数学研究、科研计算与学术写作插件。沿用 alpha.5 的八个入口。新版将独立判断写入每个入口，单独调用写作技能时也会检查结论是否超出材料。未引入额度模式。

本仓库由 Software Development Advisor（SDA）更名而来。旧版单技能用户可访问 [SDA v2.2.0](https://github.com/YallaLLa/RDA/releases/tag/v2.2.0)。RDA 使用独立的插件入口，不会自动替换已安装的 SDA。

**[下载 RDA v3.0.0-alpha.6 安装包](https://github.com/YallaLLa/RDA/releases/download/v3.0.0-alpha.6/RDA-3.0.0-alpha.6.zip)** · [对照评测](evals/report.md) · [原始方案](evals/plan.md)

## 使用

把 RDA-3.0.0-alpha.6.zip 解压至固定位置，保留 .agents 与 rda 两个同级目录。首次安装时在该目录运行下列命令，然后新开会话。

```powershell
codex plugin marketplace add .
codex plugin add rda@rda-local
```

已经安装旧版时，先核对 rda-local 的来源与版本，保留旧包。避免把两版注册到同一个市场。`codex plugin remove rda@rda-local` 移除插件，市场仍保留。显式调用请写完整前缀，短名称在测试环境中没有注入技能正文。

|入口|可以直接尝试的任务|
|---|---|
|`$rda:rda`|先判断研究设计能否回答问题，再把推导、检验和结论串起来。|
|`$rda:research-literature`|对照原文核实引用范围和优先权。|
|`$rda:explore-conjecture`|寻找能区分两种猜想的边界例。|
|`$rda:math-proof`|检查证明漏洞，单独判断命题真假。|
|`$rda:verify-mathematics`|从定义重算关键量，标注未检验范围。|
|`$rda:scientific-computing`|复现实验，检查失败样本是否改变排序。|
|`$rda:write-paper`|根据实际证据改写结果，保留适用条件。|
|`$rda:review-paper`|区分致命缺陷、可修补问题和表述偏好。|

## 判断原则

- 先按不带立场的题面核实。结论正确就直接支持，等价偏好照办。
- 有实质错误时指出受影响的结论、依据与最小修正，并交付能成立的部分。信息不足时给出缺失条件。
- 用户质疑时复查。新条件可以改变答案，旧答案有错应明确更正。不能用导师意见或此前答复充当证明。
- 新增组件前先定位现有方案的具体故障。一次性复算尽量复用脚本，确有共因错误时保留独立实现。

同一会话加载多个技能仍是自审。重要定理可另开会话只提供定义和待证命题，先独立求解再比较。插件不会自行建立隔离环境。未发表数据按研究保密要求处理。

## 复验

在源码包的 RDA 目录运行。构建及重算已保存答卷分数只依赖 Python 3.10+ 标准库。完整回归另需 SymPy 1.14.0 与 mpmath 1.3.0。

```powershell
python -B tools/build.py
python -B evals/score.py
python -B -m unittest discover -s evals -p "test_*.py"
python -B tools/smoke.py
python -B tools/package.py ../outputs
```

smoke.py 需要 Codex CLI，在临时目录安装并用本机回环服务核对技能注入，不评估模型回答。评测材料见 evals/plan.md 和 evals/report.md。score.py 重算存档结果，不发起新的模型调用。旧版引擎样稿保留用于回归，与本轮对照分开。
