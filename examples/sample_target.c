/*
 * 示例目标程序：一个简单的文件解析器
 * 用于演示 MetaFuzz-LM 系统
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAGIC_BYTE_1 0x89
#define MAGIC_BYTE_2 0x50
#define MAGIC_BYTE_3 0x4E
#define MAGIC_BYTE_4 0x47

// PNG文件头结构
typedef struct {
    unsigned char magic[4];
    unsigned int width;
    unsigned int height;
} png_header_t;

// 简单的PNG文件解析函数
int parse_png_header(FILE *file, png_header_t *header) {
    if (!file || !header) {
        return -1;
    }
    
    // 读取Magic bytes
    if (fread(header->magic, 1, 4, file) != 4) {
        return -1;
    }
    
    // 检查Magic bytes
    if (header->magic[0] != MAGIC_BYTE_1 ||
        header->magic[1] != MAGIC_BYTE_2 ||
        header->magic[2] != MAGIC_BYTE_3 ||
        header->magic[3] != MAGIC_BYTE_4) {
        return -1;  // 不是有效的PNG文件
    }
    
    // 读取宽度和高度（简化版，实际PNG格式更复杂）
    if (fread(&header->width, sizeof(unsigned int), 1, file) != 1) {
        return -1;
    }
    if (fread(&header->height, sizeof(unsigned int), 1, file) != 1) {
        return -1;
    }
    
    return 0;
}

// 主函数
int main(int argc, char *argv[]) {
    if (argc < 2) {
        printf("Usage: %s <input_file>\n", argv[0]);
        return 1;
    }
    
    FILE *file = fopen(argv[1], "rb");
    if (!file) {
        printf("Error: Cannot open file %s\n", argv[1]);
        return 1;
    }
    
    png_header_t header;
    if (parse_png_header(file, &header) == 0) {
        printf("Valid PNG file detected!\n");
        printf("Width: %u, Height: %u\n", header.width, header.height);
    } else {
        printf("Invalid PNG file or parse error\n");
    }
    
    fclose(file);
    return 0;
}

