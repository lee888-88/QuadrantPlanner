#ifndef STORAGE_H
#define STORAGE_H

#include "common.h"

/* 从CSV加载任务链表，返回头节点 */
TaskNode *storage_load(const char *filename);

/* 保存任务链表到CSV */
int storage_save(const char *filename, TaskNode *head);

#endif /* STORAGE_H */
