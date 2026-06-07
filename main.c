#include <stdio.h>
#include <stdlib.h>
#include "common.h"
#include "task.h"
#include "storage.h"
#include "quadrant.h"
#include "ui.h"

#ifdef _WIN32
#include <windows.h>
#endif

#define DATA_FILE "tasks.csv"

int main(void)
{
#ifdef _WIN32
    /* 设置控制台为 UTF-8，解决中文乱码 */
    SetConsoleOutputCP(65001);
    SetConsoleCP(65001);
#endif

    TaskNode *head = NULL;

    /* 加载已有数据 */
    head = storage_load(DATA_FILE);
    if (head) {
        printf("  已加载 %d 个任务。\n", task_count(head));
    } else {
        printf("  未找到数据文件，将创建新文件。\n");
    }

    int running = 1;
    while (running) {
        int choice = ui_show_menu();

        switch (choice) {
            case 1: {
                /* 添加新任务 */
                int next_id = task_next_id(head);
                TaskNode *node = ui_add_task(next_id);
                if (node) {
                    task_append(&head, node);
                    printf("  任务已添加！(ID: %d)\n", node->task.id);
                }
                break;
            }
            case 2:
                /* 查看今日四象限 */
                quadrant_display(head);
                break;
            case 3:
                /* 查看全部任务 */
                ui_show_all_tasks(head);
                break;
            case 4:
                /* 更新进度 */
                ui_update_progress(head);
                break;
            case 5:
                /* 编辑任务 */
                ui_edit_task(head);
                break;
            case 6:
                /* 删除任务 */
                ui_delete_task(&head);
                break;
            case 7:
                /* 清屏 */
                ui_clear();
                break;
            case 8:
                /* 保存并退出 */
                if (storage_save(DATA_FILE, head)) {
                    printf("\n  数据已保存到 %s\n", DATA_FILE);
                } else {
                    printf("\n  保存失败！\n");
                }
                running = 0;
                break;
            default:
                printf("\n  无效选择，请输入 1-8。\n");
                break;
        }
    }

    task_free_all(head);
    printf("  再见！\n");
    return 0;
}
