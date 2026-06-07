#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "ui.h"
#include "task.h"
#include "quadrant.h"

void ui_clear(void)
{
    system("cls");
}

int ui_show_menu(void)
{
    printf("\n");
    printf("  ==================================================\n");
    printf("  |          四象限日程规划器 v1.0                  |\n");
    printf("  ==================================================\n");
    printf("  |  [1] 添加新任务                                 |\n");
    printf("  |  [2] 查看今日四象限                             |\n");
    printf("  |  [3] 查看全部任务                               |\n");
    printf("  |  [4] 更新任务进度                               |\n");
    printf("  |  [5] 编辑任务                                   |\n");
    printf("  |  [6] 删除任务                                   |\n");
    printf("  |  [7] 清屏                                       |\n");
    printf("  |  [8] 保存并退出                                 |\n");
    printf("  ==================================================\n");

    return ui_get_int("  请选择 (1-8): ");
}

int ui_get_int(const char *prompt)
{
    int val;
    char buf[32];
    while (1) {
        printf("%s", prompt);
        if (fgets(buf, sizeof(buf), stdin) && sscanf(buf, "%d", &val) == 1) {
            return val;
        }
        printf("  输入无效，请输入数字。\n");
    }
}

void ui_get_string(const char *prompt, char *buf, int size)
{
    printf("%s", prompt);
    fflush(stdout);
    if (fgets(buf, size, stdin)) {
        size_t len = strlen(buf);
        if (len > 0 && buf[len - 1] == '\n') buf[len - 1] = '\0';
    }
}

time_t ui_get_time(const char *prompt)
{
    char buf[32];
    struct tm tm_info = {0};
    while (1) {
        printf("%s (格式: YYYY-MM-DD HH:MM): ", prompt);
        fflush(stdout);
        if (!fgets(buf, sizeof(buf), stdin)) continue;

        size_t len = strlen(buf);
        if (len > 0 && buf[len - 1] == '\n') buf[len - 1] = '\0';

        int year, month, day, hour, minute;
        if (sscanf(buf, "%d-%d-%d %d:%d", &year, &month, &day, &hour, &minute) == 5) {
            tm_info.tm_year = year - 1900;
            tm_info.tm_mon  = month - 1;
            tm_info.tm_mday = day;
            tm_info.tm_hour = hour;
            tm_info.tm_min  = minute;
            tm_info.tm_sec  = 0;
            tm_info.tm_isdst = -1;

            time_t result = mktime(&tm_info);
            if (result != (time_t)-1) {
                return result;
            }
        }
        printf("  格式错误，请重新输入。\n");
    }
}

TaskNode *ui_add_task(int next_id)
{
    char name[MAX_NAME_LEN];
    int task_type, importance;

    printf("\n  -------- 添加新任务 --------\n");

    ui_get_string("  任务名称: ", name, sizeof(name));
    if (name[0] == '\0') {
        printf("  任务名称不能为空，已取消。\n");
        return NULL;
    }

    printf("  任务类型: [0] 短期任务(一会做完)  [1] 长期任务(需要持续)\n");
    task_type = ui_get_int("  请选择 (0/1): ");
    if (task_type != 0 && task_type != 1) {
        task_type = 0;
        printf("  无效选择，默认设为短期任务。\n");
    }

    time_t start_time = ui_get_time("  开始时间");
    time_t deadline   = ui_get_time("  截止时间");

    printf("  重要程度 (1-不重要的琐事 ~ 5-非常重要的事):\n");
    importance = ui_get_int("  请打分 (1-5): ");
    if (importance < 1) importance = 1;
    if (importance > 5) importance = 5;

    return task_create(next_id, name, start_time, deadline, importance, task_type);
}

/* 格式化任务显示 */
static void print_task_line(Task *t)
{
    char start_buf[32], deadline_buf[32];
    /* 必须拷贝 struct tm，因为 localtime() 返回静态缓冲区 */
    struct tm tm_s = *localtime(&t->start_time);
    struct tm tm_d = *localtime(&t->deadline);
    strftime(start_buf, sizeof(start_buf), "%Y-%m-%d %H:%M", &tm_s);
    strftime(deadline_buf, sizeof(deadline_buf), "%Y-%m-%d %H:%M", &tm_d);

    const char *type_str = (t->task_type == TASK_LONG) ? "长期" : "短期";
    const char *progress_str_val;
    if (t->done) {
        progress_str_val = "已完成";
    } else if (t->task_type == TASK_LONG) {
        switch (t->progress) {
            case STAGE_EARLY:  progress_str_val = "前期"; break;
            case STAGE_MIDDLE: progress_str_val = "中期"; break;
            case STAGE_LATE:   progress_str_val = "后期"; break;
            default: progress_str_val = "未知";
        }
    } else {
        progress_str_val = "未完成";
    }

    /* 检查是否已到开始时间 */
    time_t now = time(NULL);
    const char *start_mark = (t->start_time > now) ? " [待开始]" : "";

    printf("  [%d] %-30s 重要度:%d  %s | %s  %s~%s%s\n",
           t->id, t->name, t->importance, type_str, progress_str_val,
           start_buf, deadline_buf, start_mark);
}

void ui_show_all_tasks(TaskNode *head)
{
    printf("\n  ======================== 全部任务 ========================\n");
    if (!head) {
        printf("  (暂无任务)\n");
        return;
    }

    int count = 0, done_count = 0, pending_count = 0, long_count = 0;
    TaskNode *cur = head;
    while (cur) {
        print_task_line(&cur->task);
        count++;
        if (cur->task.done) done_count++;
        else pending_count++;
        if (cur->task.task_type == TASK_LONG) long_count++;
        cur = cur->next;
    }
    printf("  --------------------------------------------------------\n");
    printf("  共 %d 个任务 | 未完成: %d | 已完成: %d | 长期任务: %d\n\n",
           count, pending_count, done_count, long_count);
}

void ui_update_progress(TaskNode *head)
{
    if (!head) {
        printf("\n  暂无任务可更新。\n");
        return;
    }

    printf("\n  -------- 更新任务进度 --------\n");
    ui_show_all_tasks(head);

    int id = ui_get_int("  输入要更新的任务ID (0=取消): ");
    if (id == 0) return;

    TaskNode *node = task_find_by_id(head, id);
    if (!node) {
        printf("  未找到ID为 %d 的任务。\n", id);
        return;
    }

    printf("  当前任务: %s\n", node->task.name);

    if (node->task.done) {
        printf("  该任务已完成，无需更新。\n");
        return;
    }

    if (node->task.task_type == TASK_SHORT) {
        printf("  将该短期任务标记为完成？(1=是, 0=取消): ");
        int confirm = ui_get_int("");
        if (confirm == 1) {
            task_update_progress(node);
            printf("  已标记为完成！\n");
        }
    } else {
        /* 长期任务 */
        const char *stages[] = {"前期", "中期", "后期"};
        const char *cur_stage = stages[node->task.progress];
        const char *next_stage;
        if (node->task.progress < STAGE_LATE) {
            next_stage = stages[node->task.progress + 1];
        } else {
            next_stage = "完成";
        }

        printf("  当前阶段: %s\n", cur_stage);
        printf("  推进到下一阶段: %s？(1=是, 0=取消): ", next_stage);
        int confirm = ui_get_int("");
        if (confirm == 1) {
            task_update_progress(node);
            printf("  已推进到 %s！\n", next_stage);
        }
    }
}

void ui_edit_task(TaskNode *head)
{
    if (!head) {
        printf("\n  暂无任务可编辑。\n");
        return;
    }

    printf("\n  -------- 编辑任务 --------\n");
    ui_show_all_tasks(head);

    int id = ui_get_int("  输入要编辑的任务ID (0=取消): ");
    if (id == 0) return;

    TaskNode *node = task_find_by_id(head, id);
    if (!node) {
        printf("  未找到ID为 %d 的任务。\n", id);
        return;
    }

    Task *t = &node->task;
    char start_buf[32], deadline_buf[32];
    struct tm tm_s = *localtime(&t->start_time);
    struct tm tm_d = *localtime(&t->deadline);
    strftime(start_buf, sizeof(start_buf), "%Y-%m-%d %H:%M", &tm_s);
    strftime(deadline_buf, sizeof(deadline_buf), "%Y-%m-%d %H:%M", &tm_d);

    int editing = 1;
    while (editing) {
        printf("\n    当前任务: %s\n", t->name);
        printf("    1. 名称     : %s\n", t->name);
        printf("    2. 开始时间 : %s\n", start_buf);
        printf("    3. 截止时间 : %s\n", deadline_buf);
        printf("    4. 重要程度 : %d\n", t->importance);
        printf("    5. 任务类型 : %s\n", t->task_type == TASK_LONG ? "长期" : "短期");
        printf("    0. 返回\n");
        printf("  ------------------------------------\n");

        int field = ui_get_int("  选择要修改的字段 (0-5): ");

        switch (field) {
            case 1: {
                char new_name[MAX_NAME_LEN];
                ui_get_string("  新名称 (回车保持原值): ", new_name, sizeof(new_name));
                if (new_name[0] != '\0') {
                    strncpy(t->name, new_name, MAX_NAME_LEN - 1);
                    t->name[MAX_NAME_LEN - 1] = '\0';
                    printf("  名称已更新。\n");
                }
                break;
            }
            case 2:
                printf("  当前开始时间: %s\n", start_buf);
                t->start_time = ui_get_time("  新开始时间");
                tm_s = *localtime(&t->start_time);
                strftime(start_buf, sizeof(start_buf), "%Y-%m-%d %H:%M", &tm_s);
                printf("  开始时间已更新。\n");
                break;
            case 3:
                printf("  当前截止时间: %s\n", deadline_buf);
                t->deadline = ui_get_time("  新截止时间");
                tm_d = *localtime(&t->deadline);
                strftime(deadline_buf, sizeof(deadline_buf), "%Y-%m-%d %H:%M", &tm_d);
                printf("  截止时间已更新。\n");
                break;
            case 4: {
                int new_imp = ui_get_int("  新重要程度 (1-5): ");
                if (new_imp >= 1 && new_imp <= 5) {
                    t->importance = new_imp;
                    printf("  重要程度已更新。\n");
                } else {
                    printf("  无效值，保持原值。\n");
                }
                break;
            }
            case 5: {
                printf("  [0] 短期  [1] 长期\n");
                int new_type = ui_get_int("  新任务类型: ");
                if (new_type == 0 || new_type == 1) {
                    t->task_type = new_type;
                    t->progress = 0; /* 切换类型时重置阶段 */
                    printf("  任务类型已更新（阶段已重置）。\n");
                } else {
                    printf("  无效选择，保持原值。\n");
                }
                break;
            }
            case 0:
                editing = 0;
                break;
            default:
                printf("  无效选择。\n");
                break;
        }
    }
}

void ui_delete_task(TaskNode **head)
{
    if (!head || !*head) {
        printf("\n  暂无任务可删除。\n");
        return;
    }

    printf("\n  -------- 删除任务 --------\n");
    ui_show_all_tasks(*head);

    int id = ui_get_int("  输入要删除的任务ID (0=取消): ");
    if (id == 0) return;

    printf("  确认删除任务 #%d？(1=确认, 0=取消): ", id);
    int confirm = ui_get_int("");
    if (confirm != 1) return;

    if (task_delete(head, id)) {
        printf("  已删除。\n");
    } else {
        printf("  未找到该任务。\n");
    }
}
