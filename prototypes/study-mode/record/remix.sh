#!/bin/bash
# waits for any mix still running, then mixes the named scenes again one by one (mix.sh takes the lock)
for n in "$@"; do
 while pgrep -f "scenemix.py act2-p117" >/dev/null; do sleep 5; done
 bash /tmp/a/rec/mix.sh $n > /tmp/a/rec/$n/mixrun.log 2>&1; echo "$n remixed $(date -u +%H:%M)" >> /tmp/a/rec/mixed.txt
done
