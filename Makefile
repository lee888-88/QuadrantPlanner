# Makefile for 四象限日程规划器
# 编译: make
# 清理: make clean

CC = gcc
CFLAGS = -Wall -Wextra -std=c99 -O2
TARGET = planner.exe
SRCS = main.c task.c storage.c quadrant.c ui.c
OBJS = $(SRCS:.c=.o)

.PHONY: all clean run

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^

%.o: %.c common.h
	$(CC) $(CFLAGS) -c $< -o $@

run: $(TARGET)
	./$(TARGET)

clean:
	del /f /q $(OBJS) $(TARGET) 2>nul || rm -f $(OBJS) $(TARGET)
