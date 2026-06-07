#include <stdio.h>
#include <time.h>
#include "quadrant.h"
#include "task.h"

int quadrant_should_show(Task *task)
{
    if (!task) return 0;
    /* 已完成的不显示 */
    if (task->done) return 0;
    /* 未到开始时间的不显示 */
    time_t now = time(NULL);
    if (task->start_time > now) return 0;
    return 1;
}

Quadrant quadrant_classify(Task *task)
{
    int is_important = (task->importance >= 3);
    int is_urgent;

    time_t now = time(NULL);
    double remaining = difftime(task->deadline, now);

    /* 已超时视为紧急 */
    if (remaining < 0) {
        is_urgent = 1;
    } else if (remaining <= URGENCY_THRESHOLD) {
        is_urgent = 1;
    } else {
        is_urgent = 0;
    }

    if (is_important && is_urgent)      return Q1_URGENT_IMPORTANT;
    if (is_important && !is_urgent)     return Q2_NOTURGENT_IMPORTANT;
    if (!is_important && is_urgent)     return Q3_URGENT_NOTIMPORTANT;
    return Q4_NOTURGENT_NOTIMPORTANT;
}

int quadrant_is_overdue(Task *task)
{
    if (!task) return 0;
    time_t now = time(NULL);
    return difftime(task->deadline, now) < 0;
}

const char *quadrant_name(Quadrant q)
{
    switch (q) {
        case Q1_URGENT_IMPORTANT:       return "Q1 - 重要且紧急";
        case Q2_NOTURGENT_IMPORTANT:    return "Q2 - 重要不紧急";
        case Q3_URGENT_NOTIMPORTANT:    return "Q3 - 不重要紧急";
        case Q4_NOTURGENT_NOTIMPORTANT: return "Q4 - 不重要不紧急";
        default: return "未知";
    }
}

const char *quadrant_advice(Quadrant q)
{
    switch (q) {
        case Q1_URGENT_IMPORTANT:       return "-> 立即去做";
        case Q2_NOTURGENT_IMPORTANT:    return "-> 计划安排";
        case Q3_URGENT_NOTIMPORTANT:    return "-> 快速处理";
        case Q4_NOTURGENT_NOTIMPORTANT: return "-> 减少/暂缓";
        default: return "";
    }
}

/* 获取进度阶段文字 */
static const char *progress_str(Task *task)
{
    if (task->task_type == TASK_SHORT) {
        return task->done ? "已完成" : "未完成";
    }
    /* 长期任务 */
    if (task->done) return "已完成";
    switch (task->progress) {
        case STAGE_EARLY:  return "前期";
        case STAGE_MIDDLE: return "中期";
        case STAGE_LATE:   return "后期";
        default: return "未知";
    }
}

/* 格式化时间 */
static void fmt_time(time_t t, char *buf, size_t size)
{
    struct tm *tm_info = localtime(&t);
    strftime(buf, size, "%m-%d %H:%M", tm_info);
}

/* 打印四象限的一个分区 */
static void print_quadrant_section(const char *title, const char *advice,
                                    TaskNode *head, Quadrant q)
{
    printf("\n");
    printf("  %s  %s\n", title, advice);
    printf("  --------------------------------------------------\n");

    int count = 0;
    TaskNode *cur = head;
    char start_buf[32], deadline_buf[32];

    while (cur) {
        Task *t = &cur->task;
        if (!quadrant_should_show(t)) { cur = cur->next; continue; }
        if (quadrant_classify(t) != q) { cur = cur->next; continue; }

        fmt_time(t->start_time, start_buf, sizeof(start_buf));
        fmt_time(t->deadline, deadline_buf, sizeof(deadline_buf));

        printf("  [%d] %s\n", t->id, t->name);
        printf("      重要度:%d | %s | %s ~ %s",
               t->importance,
               progress_str(t),
               start_buf, deadline_buf);

        if (quadrant_is_overdue(t)) {
            printf(" [已超时]");
        }
        printf("\n");
        count++;
        cur = cur->next;
    }

    if (count == 0) {
        printf("  (无任务)\n");
    }
}

void quadrant_display(TaskNode *head)
{
    time_t now = time(NULL);
    char today[32];
    struct tm *tm_info = localtime(&now);
    strftime(today, sizeof(today), "%Y-%m-%d", tm_info);

    printf("\n");
    printf("  ==================== 今日四象限 [%s] ====================\n", today);

    print_quadrant_section(quadrant_name(Q1_URGENT_IMPORTANT),
                           quadrant_advice(Q1_URGENT_IMPORTANT),
                           head, Q1_URGENT_IMPORTANT);

    print_quadrant_section(quadrant_name(Q2_NOTURGENT_IMPORTANT),
                           quadrant_advice(Q2_NOTURGENT_IMPORTANT),
                           head, Q2_NOTURGENT_IMPORTANT);

    print_quadrant_section(quadrant_name(Q3_URGENT_NOTIMPORTANT),
                           quadrant_advice(Q3_URGENT_NOTIMPORTANT),
                           head, Q3_URGENT_NOTIMPORTANT);

    print_quadrant_section(quadrant_name(Q4_NOTURGENT_NOTIMPORTANT),
                           quadrant_advice(Q4_NOTURGENT_NOTIMPORTANT),
                           head, Q4_NOTURGENT_NOTIMPORTANT);

    printf("\n  ============================================================\n\n");
}
