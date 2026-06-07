#ifndef COMMON_H
#define COMMON_H

#include <time.h>

#define MAX_NAME_LEN 128
#define MAX_LINE_LEN 512
#define URGENCY_THRESHOLD (3 * 86400)  /* 3天 = 259200秒 */

/* 任务类型 */
typedef enum { TASK_SHORT = 0, TASK_LONG = 1 } TaskType;

/* 长期任务进度阶段 */
typedef enum { STAGE_EARLY = 0, STAGE_MIDDLE = 1, STAGE_LATE = 2 } ProgressStage;

/* 四象限枚举 */
typedef enum {
    Q1_URGENT_IMPORTANT,       /* 重要且紧急 */
    Q2_NOTURGENT_IMPORTANT,    /* 重要不紧急 */
    Q3_URGENT_NOTIMPORTANT,    /* 不重要紧急 */
    Q4_NOTURGENT_NOTIMPORTANT  /* 不重要不紧急 */
} Quadrant;

/* 任务数据结构 */
typedef struct {
    int id;
    char name[MAX_NAME_LEN];
    time_t start_time;
    time_t deadline;
    int importance;     /* 1~5 */
    int task_type;      /* 0=短期, 1=长期 */
    int progress;       /* 仅长期任务: 0=前期,1=中期,2=后期 */
    int done;           /* 0=未完成, 1=已完成 */
} Task;

/* 链表节点 */
typedef struct TaskNode {
    Task task;
    struct TaskNode *next;
} TaskNode;

#endif /* COMMON_H */
