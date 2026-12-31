#!/system/bin/sh

while [ "$(getprop sys.boot_completed)" != "1" ]; do
    sleep 2
done

sleep 15

for q in /sys/block/sd*/queue/scheduler /sys/block/mmcblk*/queue/scheduler; do
    [ -w "$q" ] && echo "adios" > "$q"
done
