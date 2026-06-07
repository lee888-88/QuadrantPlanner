#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "task.h"

TaskNode *task_create(int id, const char *name, time_t start, time_t deadline,
                      int importance, int task_type)
{
    TaskNode *node = (TaskNode *)malloc(sizeof(TaskNode));
    if (!node) return NULL;

    node->task.id = id;
    strncpy(node->task.name, name, MAX_NAME_LEN - 1);
    node->task.name[MAX_NAME_LEN - 1] = '\0';
    node->task.start_time = start;
    node->task.deadline = deadline;
    node->task.importance = importance;
    node->task.task_type = task_type;
    node->task.progress = 0;  /* 默认前期/无阶段 */
    node->task.done = 0;      /* 默认未完成 */
    node->next = NULL;

    return node;
}

TaskNode *task_append(TaskNode **head, TaskNode *node)
{
    if (!head || !node) return NULL;

    if (*head == NULL) {
        *head = node;
        return node;
    }

    TaskNode *cur = *head;
    while (cur->next) {
        cur = cur->next;
    }
    cur->next = node;
    return node;
}

TaskNode *task_find_by_id(TaskNode *head, int id)
{
    TaskNode *cur = head;
    while (cur) {
        if (cur->task.id == id) return cur;
        cur = cur->next;
    }
    return NULL;
}

int task_update_progress(TaskNode *node)
{
    if (!node) return 0;

    if (node->task.task_type == TASK_SHORT) {
        /* 短期任务：直接完成 */
        node->task.done = 1;
        return 1;
    }

    /* 长期任务：阶段递进 */
    if (node->task.progress == STAGE_EARLY) {
        node->task.progress = STAGE_MIDDLE;
        return 1;
    } else if (node->task.progress == STAGE_MIDDLE) {
        node->task.progress = STAGE_LATE;
        return 1;
    } else if (node->task.progress == STAGE_LATE) {
        /* 后期 -> 完成 */
        node->task.done = 1;
        return 1;
    }
    /* 已经完成 */
    return 0;
}

void task_toggle_done(TaskNode *node)
{
    if (!node) return;
    node->task.done = !node->task.done;
}

int task_delete(TaskNode **head, int id)
{
    if (!head || !*head) return 0;

    TaskNode *cur = *head;
    TaskNode *prev = NULL;

    while (cur) {
        if (cur->task.id == id) {
            if (prev) {
                prev->next = cur->next;
            } else {
                *head = cur->next;
            }
            free(cur);
            return 1;
        }
        prev = cur;
        cur = cur->next;
    }
    return 0;
}

void task_free_all(TaskNode *head)
{
    TaskNode *cur = head;
    while (cur) {
        TaskNode *next = cur->next;
        free(cur);
        cur = next;
    }
}

int task_count(TaskNode *head)
{
    int count = 0;
    TaskNode *cur = head;
    while (cur) {
        count++;
        cur = cur->next;
    }
    return count;
}

int task_next_id(TaskNode *head)
{
    int max_id = 0;
    TaskNode *cur = head;
    while (cur) {
        if (cur->task.id > max_id) max_id = cur->task.id;
        cur = cur->next;
    }
    return max_id + 1;
}
