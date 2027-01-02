n=$1; exec 9>/tmp/a/rec/mix.lock; flock 9
S=$(bash /tmp/a/rec/study.sh $n); cd /home/claude/operahouse/prototypes/study-mode; d=/tmp/a/rec/$n
python3 -W ignore scenemix.py $n $S $d/lines $d/strings $d/mix.mp3 $d/stems > $d/mix.log 2>&1; echo done $? >> $d/mix.log
tail -3 $d/mix.log
python3 -W ignore /tmp/a/rec/bal.py $n $S; python3 /tmp/a/chk8.py $d
