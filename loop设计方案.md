# Loop 设计方案：逐形态流水线的自驱循环

> 把 [`prd.md`](./prd.md) §6 的「单形态七步闭环」+ §7 的「形态地图队列」做成一个可自驱、可中断、可续跑的 loop。
> 一次迭代 = 一个形态。跑完一个再下一个，直到队列见底。

---

## 1. 设计目标与一句话哲学

**目标**：把 ~25 个形态的双层验证，从"人盯着一个个做"变成"loop 自驱一个个做，人只在闸门处介入"。

**一句话哲学**：

> **Loop 无状态，状态全在 `patterns.index.json`。每次迭代只做一件事：读状态 → 取下一个未完成形态 → 跑七步 → 写状态。**

这条哲学消灭了所有特殊分支——"第一次跑"、"中断后续跑"、"只剩几个没做"，对 loop 而言**完全相同**：都是"读状态，做下一个"。没有 `if first_run`、没有 `if resume`。状态文件是哨兵，loop 是沿着它前进的指针。

## 2. 循环不变量（Loop Invariants）

每次迭代开始前与结束后，以下恒成立——它们是 loop 正确性的地基：

- **INV-1 幂等取数**：下一个待办形态 = `index` 中第一个非终态形态。重复读不产生副作用。
- **INV-2 单步推进**：一次迭代只推进**一个**形态的状态，绝不批量。失败也只影响这一个。
- **INV-3 写后即真**：形态状态只在其产物（`construction.md`/`rule.py`/`verify-report.md`）落盘后才更新，不存在"标了 verified 但产物缺失"。
- **INV-4 终态吸收**：`verified` 与 `failed` 是 loop 的终态，不再被取出（除非人工显式重置）。
- **INV-5 进度单调**：`verified` 计数只增不减，全局进度 = `verified / N` 恒可信。

## 3. 状态机与队列：唯一真相源

`patterns.index.json` 既是**队列**又是**进度表**，对齐 `实现方案.md` §6 的状态机。每个形态一条记录：

```json
{
  "hammer": {
    "chunk": "chunk-00009", "chapter": "第四章 反转形态",
    "status": "pending",
    "blocked_at": null,
    "metrics": { "pos_hit": null, "neg_fpr": null },
    "updated": "20260616"
  }
}
```

**状态流转**（`blocked_at` 记录卡在第几步，供续跑与人审定位）：

```
pending ──[步骤 1-4 过]──> l1-passed ──[步骤 5-6 达标]──> verified   (终态·入库)
   │                          │
   └──[1-4 不过]──┐           └──[5-6 不达标]──┐
                  ▼                            ▼
              failed (终态·待人工)  ←──────────┘
                  │
                  └──[人工修正后]──> 重置回 pending / l1-passed 重新入队
```

| status | 含义 | 是否被 loop 取出 |
|--------|------|-----------------|
| `pending` | 未开始 | ✅ |
| `l1-passed` | 第一层验证过，待形式化+二验 | ✅（从步骤 5 续跑） |
| `verified` | 双绿灯，已入库 | ❌ 终态 |
| `failed` | 某步不达标，待人工 | ❌ 终态（需显式重置） |

> 状态机粒度刻意只设两个中间态（`pending`/`l1-passed`），不为七步各设一态——三个以上分支即过度设计。`blocked_at` 这一字段足够定位续跑点，无需把状态机撑成七态。

## 4. 单次迭代 = 一个形态（迭代体）

一次迭代严格对应 PRD §6 的七步。伪代码（loop 每次 wake 执行一遍）：

```
ITERATION:
  idx = read("patterns.index.json")
  p   = first(idx, status ∈ {pending, l1-passed})      # INV-1 取下一个
  if p is None: STOP                                    # §6 终止
  log(f"▶ {p.slug}  ({verified_count}/{N})  resume@{p.blocked_at or 'start'}")

  try:
    if p.status == "pending":
      # 步骤 1 选形态(已由取数完成) / 2 定位原文 / 3 抽构造 / 4 第一层验证
      construction = extract_and_verify_L1(p)           # → construction.md, 对回原书页码
      assert_maps_to_source(construction)               # 不过 → 抛错落 failed@L1
      p.status = "l1-passed"; p.blocked_at = "formalize"; write(idx)   # INV-3

    # 步骤 5 形式化 / 6 第二层验证
    rule  = formalize(construction)                      # → rule.py + 显式阈值
    report = verify_L2(rule)                             # 合成正反例 + Tushare 真实抽样
    if not report.meets_threshold():                     # 漏报/误报未达标
      p.status = "failed"; p.blocked_at = "L2"; p.metrics = report.metrics; write(idx)
      continue_to_next()                                 # §7 失败隔离, 不阻塞

    # 步骤 7 入库
    commit_to_library(construction, rule, report)        # 写 patterns/<slug>/
    p.status = "verified"; p.metrics = report.metrics; write(idx)      # INV-5
  except L1Error as e:
    p.status = "failed"; p.blocked_at = "L1"; write(idx)               # §7 隔离

  SCHEDULE_NEXT()                                        # §10 自定速, 进入下一迭代
```

要点：每一步**先落盘产物，再更新状态**（INV-3）；任一步抛错只把当前形态打成 `failed`，loop 取下一个继续（§7）。

## 5. 选取下一个：队列排序与取数

取数 = `index` 中第一个非终态形态。排序键决定推进顺序，**章节序 → 章内序**（对齐 PRD §7 的 反转 → 星线 → 其他反转 → 持续 → 十字）：

```
排序: (chapter_ordinal, intra_chapter_ordinal)
取数: 跳过 verified/failed, 取第一个 pending 或 l1-passed
```

- **l1-passed 优先于 pending**？否——按章节序走，保证"一章扫完再下一章"的可读进度。`l1-passed` 在原位续跑即可（步骤 5 起跳）。
- **锤子线打头**：PRD M1 指定锤子线作模板首跑，它在第四章首位，天然排第一，无需特殊处理。

## 6. 终止条件

```
STOP  ⟺  index 中不存在 status ∈ {pending, l1-passed} 的形态
```

即所有形态都落入 `verified`（成功）或 `failed`（待人工）终态。终止时输出收尾报告：

```
✅ loop 终止
   verified: 21 / 25
   failed  : 4   (待人工: piercing@L2, three-crows@L2, tri-star@L1, ...)
   下一步  : 人工处理 failed → 重置入队 → 重启 loop
```

终止**不是失败**——`failed` 形态被有意留给人审闸门（§8），是设计的一部分。

## 7. 失败隔离：一个不达标不阻塞其余

PRD 核心收益之一。任何形态在任一步抛错 / 不达标：

- 立即打成 `failed`，记 `blocked_at`（`L1` 或 `L2`）与 `metrics`（漏报/误报数）。
- loop **不重试、不停摆**，直接取下一个形态。
- 失败样本与归因落 `verify-report.md`，供人审。

> 反例（坏设计）：失败就停整个 loop，或原地无限重试 → 一个边角形态卡死整条流水线。隔离让 loop 永远向前，失败汇总到终点统一处理。

## 8. 人审闸门：验证是第一公民

验证是本项目的命门（PRD），所以**不允许"机器自己说通过就入库"无人复核**。两种闸门模式，建议 **GATED 起步、AUTO 收尾**：

| 模式 | L2 达标后 | 适用阶段 |
|------|----------|---------|
| **GATED**（推荐起步） | → `review-pending`，loop 跳过该形态，**人工签字**才转 `verified` 入库 | M1~M2，规则模板未稳，需人盯阈值合理性 |
| **AUTO**（收尾提速） | L2 达标直接 `verified` 入库 | 模板稳定后，相信脚手架，只人审 `failed` |

GATED 下增加一个非终态 `review-pending`，loop 取数时跳过它（视同终态），人工 promote 后才真正完成。

> 闸门的本质：把"信任"显式化。AUTO 不是偷懒，是"我已经在 GATED 阶段验证过这套规则脚手架可信"之后的合理提速。第一刀（锤子线）必须 GATED。

## 9. 断点续跑：状态即记忆

loop 可被随时中断（关机、报错、手动停），续跑**零特殊逻辑**——因为状态全在 `index`：

- 中断时若某形态已 `l1-passed`、`blocked_at=formalize`，续跑直接从步骤 5 起跳，不重做第一层。
- 中断时若某形态还在 `pending`，续跑从步骤 1 重来（步骤 1-4 幂等，重做无害）。
- INV-3 保证不会出现"状态超前于产物"的脏态：每个 status 都有对应落盘产物背书。

> 这正是 §1 哲学的回报：因为 loop 无状态，"续跑"根本不是一个需要写代码处理的场景，它和"首跑"是同一段代码。

## 10. 节奏：自定速 vs 定时

单形态七步含读原文、写规则、跑验证，耗时长且不确定 → **自定速（dynamic）**，不用固定间隔。

- 每完成一个形态，立即调度下一次迭代（无需等待外部状态）。
- 唯一需要"等"的外部依赖是 Tushare 抽样拉数——普通配额 500 次/分钟，一次拉全区间本地缓存，基本不触发限流；万一限流，退避重试该形态的 L2 抽样，不打成 failed。
- 不设短间隔轮询：没有要轮询的外部状态，做完即推进。

## 11. 可观测性：进度与日志

进度**派生自 `index`**，不另立账本（避免双源不一致）：

```
进度 = verified / N           # 随时 grep index 可得, INV-5 保证可信
每迭代一行 narrator:
  ▶ hammer        (1/25)  L1✓ L2✓ → verified
  ▶ piercing      (8/25)  L1✓ L2✗(误报 3) → failed@L2
  ▶ tri-star     (24/25)  L1✗(原文页码对不上) → failed@L1
```

每个形态的细节落各自 `verify-report.md`；loop 终止出 §6 收尾报告。**任何时刻看 `index` 就知道全局到哪了**——这是 INV-5 的实用回报。

## 12. 启动方式与两条实现路径

**路径 A：`/loop` 自驱（推荐，贴合"一张一张"）**

```
/loop 跑下一个未验证的蜡烛形态：读 patterns.index.json 取下一个非终态形态，
      执行 prd.md §6 七步，更新 index 与产物，GATED 模式遇 L2 达标转 review-pending
```

- 自定速迭代，每次一个形态，符合本方案全部不变量。
- 中断后重发同一 `/loop` 指令即续跑（§9）。
- 人审在 `review-pending`/`failed` 处介入。

**路径 B：Workflow 批处理（提速备选）**

模板稳定（GATED 验完几个）后，可用 Workflow `pipeline()` 把多个形态并行过流水线——每个形态独立 item，七步为 stages，失败 item 自动落 null 不阻塞（天然契合 §7 隔离）。

| 维度 | /loop（路径 A） | Workflow（路径 B） |
|------|----------------|-------------------|
| 推进方式 | 串行，一次一个 | 并行，多形态同时 |
| 适用 | 模板未稳、需人盯（M1） | 模板已稳、求吞吐（M3） |
| 人审 | 每形态可介入 | 批末统一审 |
| 契合度 | "一张一张地来"原意 | 批量收尾 |

> 建议：**M1 锤子线用 /loop GATED 打样**，把脚手架磨稳；M3 批量阶段切 Workflow 提速。两者共享同一 `index` 状态机，无缝切换。

## 13. 边界与风险

| # | 风险 | 对策 |
|---|------|------|
| R1 | `index` 并发写冲突（A、B 路径混用） | 同一时刻只跑一条路径；写 index 为整体覆盖写，非增量 |
| R2 | 状态超前产物（脏态） | INV-3：先落盘产物再改 status，违反即视为 bug |
| R3 | 第一层"对回页码"难自动判定，易误判 PASS | GATED 模式人审第一层结论；L1 存疑宁可 failed 不可假 PASS |
| R4 | 自定速失控（API 报错空转烧 token） | L2 抽样限流退避而非 failed；连续异常 N 次则停 loop 报警 |
| R5 | failed 堆积无人处理 | §6 终止报告显式列出 failed 清单 + blocked_at，强制人工收口 |
| R6 | 阈值在 AUTO 阶段悄悄漂移 | AUTO 前提是 GATED 已锁定 thresholds.py；阈值变更必须回退 GATED 重验 |

> 核心边界：**loop 自动化的是"流程推进"，不是"验证判断"。** 判断（第一层对不对、阈值合不合理）始终有人审闸门兜底——这是 PRD"验证第一公民"在循环层的落地。
