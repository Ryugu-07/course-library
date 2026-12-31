# 现代 Agent 系统工程

适用 Python 3.11 以上。解压到自己的练习目录，从该目录运行。无需 pip、账号、模型或 GPU。Windows 可用 py 替换 python3。

- 运行 `python3 bridge101.py` 重放 101 原版循环和 201 判定器。脚本只在临时文件中打补丁，替换了原版的模型和命令执行入口。包中 mini_codex.py 是供它导入的原始版本，单独运行原版的联网模式需要额外的依赖与授权。
- 第 20 章可用 `python3 policy_lab.py --steps 300` 对照四种条件下三个策略权重怎样变化。只训练单步策略，不下载大模型。
- 执行 `python3 -m unittest -v test_mini201`，这里检查参考实现，预期 23 项通过。
- 运行 `python3 mini201.py 7` 和 `python3 mini201.py 7 --change`，观察一次接管前后。
- 打开 student201.py 的 LAB 07，自己补齐 commit。在 `python3 practice.py 7` 中通过测试。未填写时会看到 NotImplementedError。每章可以独立练习。第 18 章单测自动借用第 5 章的参考投递函数。
- 对照 mini201.py，试着再写一个边界用例，检查原来测试没有覆盖的假设。
- `python3 workshop.py --pause` 在临时目录创建一个独立练习文件和一个 SQLite 数据库，保留目录以便下次继续。按它输出的命令恢复。只指向你刚创建的练习目录。练习结束后可移除该目录。
- `python3 mini201.py resume --db trial.db --drop-ack` 使用全新的专用数据库，模拟接收端已记账、发送端丢失回执。第二次用同一命令去掉 --drop-ack。已有同名实验库会接着原有进度运行。
- mini、studio、dance、tutor、bot 各可作为 mini201.py 的参数。除手动指定的恢复实验外，使用临时数据或内存，不会连接外部服务。没有真实 GPU 任务、消息推送或设备输入。

补完 01、02、03、05 后用 `python3 workshop.py --student --pause` 将自己的实现接入 Mini Codex。运行其他项目时也能用 student201.py 替换 mini201.py。
