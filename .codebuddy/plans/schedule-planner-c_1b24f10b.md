---
name: schedule-planner-c
overview: 用C语言开发四象限日程规划器，支持任务增删改查、CSV持久化，按艾森豪威尔矩阵自动分类展示每日任务。
todos:
  - id: create-common-h
    content: 创建 common.h，定义 Task 结构体、Quadrant 枚举、MAX_NAME_LEN 等公共宏
    status: completed
  - id: create-task-module
    content: 编写 task.h/task.c，实现任务链表的创建、查找、标记完成、删除、释放操作
    status: completed
    dependencies:
      - create-common-h
  - id: create-storage-module
    content: 编写 storage.h/storage.c，实现 CSV 文件的加载（解析）和保存（写入）功能
    status: completed
    dependencies:
      - create-common-h
  - id: create-quadrant-module
    content: 编写 quadrant.h/quadrant.c，实现四象限分类逻辑与格式化展示
    status: completed
    dependencies:
      - create-task-module
  - id: create-ui-module
    content: 编写 ui.h/ui.c，实现控制台菜单、任务录入交互、表格输出
    status: completed
  - id: create-main
    content: 编写 main.c，串联所有模块，实现程序入口与菜单循环
    status: completed
    dependencies:
      - create-task-module
      - create-storage-module
      - create-quadrant-module
      - create-ui-module
  - id: create-makefile
    content: 编写 Makefile，配置编译规则与 clean 目标
    status: completed
    dependencies:
      - create-main
---

## 产品概述

一个基于 C 语言的命令行日程规划器，帮助用户录入待办事件并按艾森豪威尔四象限矩阵自动分类展示每日任务。程序通过 CSV 文件持久化存储数据，每次启动时自动加载，关闭时自动保存。

## 核心功能

- **任务录入**：输入事件名称、开始时间（格式 `YYYY-MM-DD HH:MM`，必须精确输入）、截止时间、重要程度（1-5 分）、任务类型（短期/长期）
- **两种任务类型**：短期任务（一会就能做完，直接切换完成状态）和长期任务（需要持续进行，通过 前期→中期→后期 阶段追踪进度，最终手动标记完成）
- **长期任务进度追踪**：前期→中期→后期→完成（手动递进），只有标记完成后才从象限消失
- **开始时间门控**：未到开始时间的任务不进入四象限展示，仅可在"全部任务"中查看，避免过早干扰
- **超时任务提醒**：超过截止时间的未完成任务自动归入 Q1，并标注 `[已超时]`，持续提醒
- **自动四象限分类**：程序自动计算紧急度（截止时间距当前≤3天/72h 为"紧急"），结合用户打分（≥3 为"重要"），将任务分为四类：Q1 重要且紧急→立即去做、Q2 重要不紧急→计划安排、Q3 不重要紧急→快速处理、Q4 不重要不紧急→减少去做
- **每日看板展示**：按四象限区域清晰列出当天需关注的任务，每个区域有明确的行动建议
- **任务管理**：支持查看全部任务、标记任务完成（短期直接完成，长期递进阶段）、删除任务
- **CSV 持久化**：任务数据以 CSV 格式保存到程序同目录 `tasks.csv`，方便用 Excel 打开查看或手动编辑

## 技术栈

- 语言：C（C99 标准）
- 编译器：MinGW-w64（推荐）或 MSVC
- 构建：单个 Makefile（GNU Make）或直接 gcc 命令行编译
- 依赖：仅标准库（stdio.h / stdlib.h / string.h / time.h / ctype.h）

## 实现方案

### 四象限分类算法

**前置过滤规则**：以下任务不参与象限分类，不在每日看板中出现：

- `done == 1` 的已完成任务
- 开始时间尚未到达的任务（`start_time > now`）

**维度一：紧急度（自动计算）**

- 计算 `剩余时间 = 截止时间 - 当前时间`
- 若 `剩余时间 < 0`（已超时）→ 强制归入 Q1 并标注 `[已超时]`
- 若 `0 ≤ 剩余时间 ≤ 3天`（259200秒）→ **紧急**
- 否则 → **不紧急**

**维度二：重要度（用户输入）**

- 用户打分 1-5 分
- 若 `重要度 ≥ 3` → **重要**
- 否则 → **不重要**

分类矩阵：

|  | 紧急（≤3天 或 已超时） | 不紧急（>3天） |
| --- | --- | --- |
| **重要（≥3）** | Q1 🔴 立即去做 | Q2 🟡 计划安排 |
| **不重要（<3）** | Q3 🔵 快速处理 | Q4 ⚪ 减少去做 |


### 程序架构

```
e:\日程规划\
├── main.c           # 入口 + 主菜单循环
├── common.h         # 公共宏、Task结构体、枚举定义
├── task.h / task.c  # 任务增删改查、链表管理
├── storage.h / storage.c  # CSV 文件读写
├── quadrant.h / quadrant.c  # 四象限计算与展示
├── ui.h / ui.c      # 控制台界面（菜单、格式化输出）
├── Makefile         # 构建脚本
└── tasks.csv        # 运行时数据文件
```

### 数据结构设计

```c
typedef enum { TASK_SHORT = 0, TASK_LONG = 1 } TaskType;
typedef enum { STAGE_EARLY = 0, STAGE_MIDDLE = 1, STAGE_LATE = 2 } ProgressStage;

typedef struct {
    int id;
    char name[128];
    time_t start_time;
    time_t deadline;
    int importance;        // 1~5
    int task_type;         // 0=短期, 1=长期
    int progress;          // 仅长期任务使用: 0=前期, 1=中期, 2=后期
    int done;              // 所有任务: 0=未完成, 1=已完成(完成后从象限消失)
} Task;

typedef struct TaskNode {
    Task task;
    struct TaskNode *next;
} TaskNode;

typedef enum { Q1_URGENT_IMPORTANT, Q2_NOTURGENT_IMPORTANT, 
               Q3_URGENT_NOTIMPORTANT, Q4_NOTURGENT_NOTIMPORTANT } Quadrant;
```

### CSV 存储格式

```
id,name,start_time,deadline,importance,task_type,progress,done
1,完成周报,2026-06-07 14:00,2026-06-07 18:00,4,short,0,1
2,学习C语言,2026-06-08 09:00,2026-06-15 18:00,5,long,0,0
3,复习数学,2026-06-10 08:00,2026-06-20 18:00,3,long,1,0
4,拿快递,2026-06-07 15:00,2026-06-07 16:00,2,short,0,0
```

- 首行为表头，便于 Excel 直接打开
- 时间统一使用 `YYYY-MM-DD HH:MM` 格式
- `id` 为自增整数
- `task_type`：`short`=短期任务，`long`=长期任务
- `progress`：长期任务 `0`=前期/`1`=中期/`2`=后期；短期任务始终为 `0`
- `done`：`0`=未完成, `1`=已完成（所有任务通用，完成后从象限消失）

### 模块职责

| 模块 | 职责 |
| --- | --- |
| `common.h` | Task 结构体、TaskType/ProgressStage 枚举、done 字段、MAX_NAME_LEN 等宏 |
| `task.c` | 链表操作：创建、按ID查找、更新进度（短期直接 done=1、长期递进前期→中期→后期→完成）、删除、释放 |
| `storage.c` | CSV 加载/保存（含 task_type、progress、done 字段） |
| `quadrant.c` | 过滤（跳过 done=1、跳过未到开始时间）→ 计算象限（超时强归 Q1+标注）→ 按 Q1-Q4 分组输出 |
| `ui.c` | 控制台菜单、格式化表格输出、输入验证（严格 YYYY-MM-DD HH:MM） |
| `main.c` | 程序入口，菜单循环，串联各模块 |


### 交互流程

```
启动 → 加载 tasks.csv → 主菜单
  ├── [1] 添加任务 → 选类型(短期/长期) → 输入名称/开始/截止/重要度 → done=0, progress=0 → 追加
  ├── [2] 今日四象限 → 过滤(跳过done=1和未到开始时间的) → 超时强制Q1+[已超时] → 四区表格展示
  ├── [3] 全部任务 → 遍历链表 → 完整列表(含未开始/已完成/各阶段)
  ├── [4] 更新进度 → 输入ID → 短期: 切换 done; 长期: 前期→中期→后期→完成(done=1)
  ├── [5] 删除任务 → 输入ID → 从链表移除
  └── [6] 退出 → 保存到 tasks.csv → 释放内存
```

### 性能考量

- 任务数量预计在数百条级别，单链表 O(n) 遍历完全足够
- 每次保存时全量覆盖写 CSV，避免增量追加导致的 ID 冲突
- 时间比较均使用 `time_t`（整数），无浮点开销