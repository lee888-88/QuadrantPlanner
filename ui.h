#ifndef UI_H
#define UI_H

#include "common.h"

/* 清屏 */
void ui_clear(void);

/* 显示主菜单，返回用户选择 (1-7) */
int ui_show_menu(void);

/* 添加任务交互，返回新任务节点 */
TaskNode *ui_add_task(int next_id);

/* 显示全部任务 */
void ui_show_all_tasks(TaskNode *head);

/* 更新进度交互 */
void ui_update_progress(TaskNode *head);

/* 编辑任务交互 */
void ui_edit_task(TaskNode *head);

/* 删除任务交互 */
void ui_delete_task(TaskNode **head);

/* 获取整数输入 */
int ui_get_int(const char *prompt);

/* 获取字符串输入 */
void ui_get_string(const char *prompt, char *buf, int size);

/* 获取时间输入 (YYYY-MM-DD HH:MM) */
time_t ui_get_time(const char *prompt);

#endif /* UI_H */
