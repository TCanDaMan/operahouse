# mixes ready scenes one after another
while pgrep -f scenemix.py >/dev/null; do sleep 5; done
for n in act1-p040 act1-p068 grail-nehmet-hin act1-p089 act2-p094 act2-p117 act2-p133 act2-p147 act2-p163 act2-p175 act2-p189 act3-p202 act3-p213 act3-p229 act3-p240 act3-p251; do
while [ ! -e /tmp/a/rec/$n/ready ]; do sleep 5; done; bash /tmp/a/rec/mix.sh $n > /tmp/a/rec/$n/mixrun.log 2>&1; echo $n $(date +%T) >> /tmp/a/rec/mixed.txt; done
