#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "storage.h"
#include "task.h"

/* 解析 "YYYY-MM-DD HH:MM" 为 time_t */
static time_t parse_time(const char *str)
{
    struct tm tm_info = {0};
    int year, month, day, hour, minute;
    if (sscanf(str, "%d-%d-%d %d:%d", &year, &month, &day, &hour, &minute) != 5) {
        return 0;
    }
    tm_info.tm_year = year - 1900;
    tm_info.tm_mon  = month - 1;
    tm_info.tm_mday = day;
    tm_info.tm_hour = hour;
    tm_info.tm_min  = minute;
    tm_info.tm_sec  = 0;
    tm_info.tm_isdst = -1;
    return mktime(&tm_info);
}

/* 格式化 time_t 为 "YYYY-MM-DD HH:MM" */
static void format_time(time_t t, char *buf, size_t size)
{
    struct tm *tm_info = localtime(&t);
    strftime(buf, size, "%Y-%m-%d %H:%M", tm_info);
}

TaskNode *storage_load(const char *filename)
{
    FILE *fp = fopen(filename, "r");
    if (!fp) return NULL;

    TaskNode *head = NULL;
    char line[MAX_LINE_LEN];
    int is_first = 1;

    while (fgets(line, sizeof(line), fp)) {
        /* 跳过表头 */
        if (is_first) {
            is_first = 0;
            /* 检查是否是表头行 */
            if (strstr(line, "id,name,start_time")) continue;
        }

        /* 去除换行 */
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') line[len - 1] = '\0';

        int id, importance, task_type, progress, done;
        char name[MAX_NAME_LEN];
        char start_str[32], deadline_str[32];

        int parsed = sscanf(line, "%d,%127[^,],%31[^,],%31[^,],%d,%d,%d,%d",
                           &id, name, start_str, deadline_str,
                           &importance, &task_type, &progress, &done);

        if (parsed < 8) continue;

        time_t start_time = parse_time(start_str);
        time_t deadline_time = parse_time(deadline_str);

        TaskNode *node = task_create(id, name, start_time, deadline_time,
                                     importance, task_type);
        if (!node) continue;

        node->task.progress = progress;
        node->task.done = done;
        task_append(&head, node);
    }

    fclose(fp);
    return head;
}

int storage_save(const char *filename, TaskNode *head)
{
    FILE *fp = fopen(filename, "w");
    if (!fp) return 0;

    /* 写入表头 */
    fprintf(fp, "id,name,start_time,deadline,importance,task_type,progress,done\n");

    char start_buf[32], deadline_buf[32];
    TaskNode *cur = head;
    while (cur) {
        format_time(cur->task.start_time, start_buf, sizeof(start_buf));
        format_time(cur->task.deadline, deadline_buf, sizeof(deadline_buf));

        fprintf(fp, "%d,%s,%s,%s,%d,%d,%d,%d\n",
                cur->task.id,
                cur->task.name,
                start_buf,
                deadline_buf,
                cur->task.importance,
                cur->task.task_type,
                cur->task.progress,
                cur->task.done);
        cur = cur->next;
    }

    fclose(fp);
    return 1;
}
