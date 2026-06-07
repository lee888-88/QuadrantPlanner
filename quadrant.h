#ifndef QUADRANT_H
#define QUADRANT_H

#include "common.h"

/* 判断任务是否应出现在四象限中（未完成 且 已到开始时间） */
int quadrant_should_show(Task *task);

/* 计算任务所属象限 */
Quadrant quadrant_classify(Task *task);

/* 判断任务是否已超时 */
int quadrant_is_overdue(Task *task);

/* 获取象限名称 */
const char *quadrant_name(Quadrant q);

/* 获取象限建议 */
const char *quadrant_advice(Quadrant q);

/* 显示四象限视图 */
void quadrant_display(TaskNode *head);

#endif /* QUADRANT_H */
