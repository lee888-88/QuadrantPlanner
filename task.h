#ifndef TASK_H
#define TASK_H

#include "common.h"

/* 创建新任务节点 */
TaskNode *task_create(int id, const char *name, time_t start, time_t deadline,
                      int importance, int task_type);

/* 添加到链表尾部，返回新的尾节点（或头节点若链表为空） */
TaskNode *task_append(TaskNode **head, TaskNode *node);

/* 按ID查找，返回节点指针，未找到返回NULL */
TaskNode *task_find_by_id(TaskNode *head, int id);

/* 更新进度：
   短期任务 -> 直接 done=1
   长期任务 -> 前期->中期->后期->done=1 */
int task_update_progress(TaskNode *node);

/* 切换完成状态（短期直接完成，长期按阶段递进） */
void task_toggle_done(TaskNode *node);

/* 删除指定节点（按ID），返回是否成功 */
int task_delete(TaskNode **head, int id);

/* 释放整个链表 */
void task_free_all(TaskNode *head);

/* 获取链表长度 */
int task_count(TaskNode *head);

/* 获取下一个可用ID */
int task_next_id(TaskNode *head);

#endif /* TASK_H */
