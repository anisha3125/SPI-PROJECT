// build: gcc -O2 -o oled_demo oled_demo.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/ioctl.h>
#include <time.h>
#include <stdint.h>

#define OLED_IOC_MAGIC      'o'
#define OLED_IOC_CLEAR      _IO(OLED_IOC_MAGIC, 0x01)
struct oled_cursor { uint8_t page, col; };
#define OLED_IOC_SET_CURSOR _IOW(OLED_IOC_MAGIC, 0x02, struct oled_cursor)
#define OLED_IOC_SET_CONTR  _IOW(OLED_IOC_MAGIC, 0x03, uint8_t)

int main(void)
{
    int fd = open("/dev/oled", O_WRONLY);
    if (fd < 0) { perror("open"); return 1; }

    /* Clear screen */
    if (ioctl(fd, OLED_IOC_CLEAR) < 0) perror("ioctl CLEAR");

    /* Set cursor to top-left */
    struct oled_cursor cur = { .page = 0, .col = 0 };
    if (ioctl(fd, OLED_IOC_SET_CURSOR, &cur) < 0) perror("ioctl SET_CURSOR");
    /* Show system message */
    write(fd, "SSD1306 SPI OLED\n", 17);

    /* Contrast demo */
    uint8_t contrast = 0xFF;
    if (ioctl(fd, OLED_IOC_SET_CONTR, &contrast) < 0) perror("ioctl SET_CONTR");
    sleep(1);
    contrast = 0x40;
    ioctl(fd, OLED_IOC_SET_CONTR, &contrast);

    /* Time/sensor demo (placeholder) */
    for (int i = 0; i < 5; i++) {
        char line[64]
 time_t t = time(NULL);
        struct tm *tm = localtime(&t);
        snprintf(line, sizeof(line), "\nTime %02d:%02d:%02d  Temp 27.3C",
                 tm->tm_hour, tm->tm_min, tm->tm_sec);
        write(fd, line, strlen(line));
        usleep(500000);
    }

    /* Scrolling text demo: just write lines with newline */
    for (int i = 0; i < 8; i++) {
        char msg[64];
        snprintf(msg, sizeof(msg), "\nScroll line %d", i+1);
        write(fd, msg, strlen(msg));
        usleep(300000);
    }
    /* Clear via write command (form-feed) */
    write(fd, "\f", 1);

    close(fd);
    return 0;
}

