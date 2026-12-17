# Monty 示例：给 Agent 用的 Python 沙箱

这是视频《Monty：给 Agent 用的 Python 沙箱》的配套代码。视频里跑过的每个案例都在这里，可以自己再跑一遍，对照输出看 Monty 拦住了什么、放行了什么。

[Monty](https://github.com/pydantic/monty) 是 Pydantic 团队用 Rust 写的 Python 解释器，专门用来执行 Agent（也就是模型）写出来的代码。它只实现了 Python 的一个子集，默认不能读文件、不能联网、不能导入第三方库。代码要访问外部，只能调用宿主程序主动开放的函数。

所有数据和退款都是模拟的，不连接任何外部系统。

## 准备

- Python 3.11 及以上
- [uv](https://docs.astral.sh/uv/)
- 后面三组带模型的例子需要 `DEEPSEEK_API_KEY`；不想用 DeepSeek，可以把代码里的模型名换成自己在用的，写法见 [Pydantic AI 的模型文档](https://ai.pydantic.dev/models/)

```bash
git clone https://github.com/sugarforever/monty-example.git
cd monty-example
uv sync
uv run python check.py   # 把基础案例全部跑一遍，应当全是 PASS
```

## 目录

```
.
├── tools.py, data/          宿主这一侧：查询订单、模拟退款
├── agent_code.py            模拟 Agent 写的汇总代码，最后多了一步读本地文件
├── agent_refund.py          模拟 Agent 写的退款代码
├── run_*.py, refund_*.py    基础案例，不需要模型
├── minimal.py               不用模型，最短的接入写法
├── mini-agent/              20 行的极简 Agent，接入 Monty 前后对比
└── agent-app/               Pydantic AI 写的订单助手，用 CodeMode 接入 Monty
```

`agent_code.py` 和 `agent_refund.py` 不会被直接执行，它们是“模型写出来的代码”，由各个 `run_*.py` 读进来，交给 CPython 或 Monty 去跑。

## 基础案例：同一段代码，两种跑法

这一组不需要模型，也不需要 Key。

### 直接执行和放进 Monty 执行

```bash
uv run python run_cpython.py
uv run python run_monty.py
```

`agent_code.py` 先按城市汇总已付款订单，最后尝试读取本地的 `test-note.txt`。

- `run_cpython.py` 用 `exec` 直接执行。汇总结果正确，测试文件的内容也被打印出来：直接执行的代码，拥有你这个进程的全部权限。
- `run_monty.py` 把同一段代码交给 Monty。汇总结果一样，读文件时抛出 `PermissionError`。沙箱里唯一能用的外部函数，是通过 `external_lookup` 开放的 `get_orders`。

`test-note.txt` 里没有任何敏感内容，只是用来证明“能不能读到”。

### 资源限制和不支持的写法

```bash
uv run python run_limits.py
uv run python run_typecheck.py
```

`run_limits.py` 把内存限制设成 20 MB，执行时间限制设成 0.5 秒，然后依次执行四段代码：

| 代码 | 结果 |
| --- | --- |
| 死循环 | 半秒后 `TimeoutError` |
| 申请一万亿个字符 | 还没分配就 `MemoryError` |
| `import numpy` | `ModuleNotFoundError`，没有第三方库 |
| `del x` | `NotImplementedError`，这个语法还不支持 |

`run_typecheck.py` 演示 `type_check=True`：不打开时，第一行先打印出来，执行到 `import numpy` 才报错；打开后，代码一行都没运行就先报错。在 Agent 里，可以把这个报错交回给模型，让它换一种写法。

### 暂停、存档、换一个进程接着跑

```bash
uv run python refund_start.py
uv run python refund_decide.py approve   # 或者 reject
```

`agent_refund.py` 找出重复扣款的订单并调用 `refund`。退款需要人审批：

- `refund_start.py` 用 `feed_start` 逐步执行，碰到 `refund` 就停下，用 `dump()` 把执行现场存成 `pending.bin`，然后进程退出。
- `refund_decide.py` 在另一个进程里用 `load_snapshot` 读回现场。`approve` 时真正调用退款，把返回值交给代码；`reject` 时把一个 `PermissionError` 交给代码，代码会在原来停下的那一行收到这个异常。

审批可以等几分钟，也可以等几天，中间不需要一直开着进程。

### 它防不住什么

```bash
uv run python run_leaky.py
```

这是一个反例。`run_leaky.py` 开放了一个 `read_file` 函数，没有检查路径。沙箱里的代码只有一行，调用它去读 `test-note.txt`，文件照样被读出来。

开放给沙箱的函数在宿主里运行，用的是你自己的权限。Monty 只能保证代码碰不到你没开放的东西，开放出去的函数，安全要自己负责：

- 函数给得具体，比如 `get_orders(month)`，而不是 `read_file(path)`
- 参数在宿主这边检查，比如路径、金额、订单号
- 内存和执行时间自己设上限：`max_memory`、`max_feed_duration_secs`

[官方安全文档](https://pydantic.dev/docs/monty/concepts/security/)说明，Monty 是语言层面的沙箱，没有容器、虚拟机或 seccomp 这类系统级隔离。代码来自不可信的用户时，建议在 Monty 外面再加一层容器或独立的沙箱服务。

### 启动速度

```bash
uv run python bench.py
```

对比从进程池取一个新会话执行 `1 + 1`，和新开一个 CPython 进程。数字随机器变化，视频里的数字是在一台 Apple M3 上测的。

## 极简 Agent：mini-agent

视频从这里开始讲怎么把 Monty 接进 Agent。需要 `DEEPSEEK_API_KEY`，天气是模拟数据。这个目录没有单独的环境，借用 `agent-app` 的：

```bash
cd mini-agent
uv run --project ../agent-app python step1_agent.py
uv run --project ../agent-app python step2_monty.py
```

问题是“北京、上海、广州、哈尔滨，哪个最暖和？比最冷的高多少度？”

- `step1_agent.py`：接入前。模型一次次调用 `get_weather`，每个结果都回到模型，再由模型自己比较、计算。
- `step2_monty.py`：接入后。只给模型一个 `run_code` 工具，模型写一段代码，在代码里调用 `get_weather` 并完成计算，只把 `print` 的结果交回模型。

`show_loop.py` 把每一轮模型调用了什么打印出来，方便对比。模型每次写的代码不完全一样，轮数也可能不同。

`minimal.py`（在仓库根目录）是不用模型的最短写法，只有三步：宿主里的工具、开放给沙箱的出口、执行模型写的代码。

## 订单助手：agent-app

用 Pydantic AI 写的命令行对话程序，有两个工具：查询订单 `get_orders` 和需要审批的退款 `refund`。前三条命令需要 `DEEPSEEK_API_KEY`。

```bash
cd agent-app
uv sync
uv run python app_before.py    # 接入前
uv run python app_after.py     # 接入后
uv run python compare.py 10    # 几种写法各跑 10 次，统计 token
uv run python check_app.py     # 不需要 Key
```

`app_before.py` 和 `app_after.py` 只差一行：`capabilities` 里多了 `CodeMode()`。这是 `pydantic-ai-harness` 提供的能力，它把普通工具变成沙箱里可以调用的函数，让模型写一段代码交给 Monty 执行。命令行对话在 `console.py`，接入前后都不用改。

可以试着问：

- “6 月到 11 月，已付款订单总金额最高的是哪个城市？一共多少元？” 接入前，模型要逐月调用 `get_orders`，240 条订单全部进入上下文；接入后，汇总在沙箱里完成，模型只看到结果。
- “订单 B1003 重复扣款了，请给它退款。” 需要审批的 `refund` 不会放进沙箱，模型仍然直接调用它，命令行会停下来问你批不批准。`check_app.py` 不调用模型，专门核对这一点。

### token 对比

`compare-result.txt` 是我跑的一次结果（模型 `deepseek:deepseek-flash`，即 DeepSeek V4.1 Flash，每种写法 10 次，三种写法都 10 次全对）：

| 写法 | 输入 token 中位数 | 输出 token 中位数 |
| --- | --- | --- |
| 接入前，直接调用工具 | 7,300 | 3,386 |
| CodeMode，`get_orders` 返回 `list[dict]` | 4,704 | 387 |
| CodeMode，返回值写成 `TypedDict` | 2,752 | 270 |

两点值得注意：

- 节省来自“数据多、要汇总”。这个问题要处理 240 条订单，接入后大部分数据不再进入上下文。数据很少的时候，接入后多了一轮写代码，不一定更省。
- 返回值写清类型，模型第一次就能写对字段名，少走一轮。对比 `tools.py` 和 `tools_before.py`。

结果随模型和问题变化，建议用自己的问题跑一遍 `compare.py`。

`run_code_tool.py` 是不用 Pydantic AI 时，自己写一个 `run_code` 工具的做法，视频里没有用到。`make_data.py` 用固定的随机种子生成 `orders.json`。

## 版本

| 包 | 版本 |
| --- | --- |
| `pydantic-monty` | 1.7.0 |
| `pydantic-ai-slim` | 2.81.0 |
| `pydantic-ai-harness` | 0.81.0 |

Monty 更新很快，支持的语法和 API 都可能变化。版本锁在 `uv.lock` 里，`uv sync` 会装上这里用的版本。

## 许可

MIT
