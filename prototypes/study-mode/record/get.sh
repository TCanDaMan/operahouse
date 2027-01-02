# get.sh NAME lines|strings : unpack the staged tars of one folder and check them
n=$1; k=$2; U="/mnt/user-data/uploads/Logic/Parsifal Prelude/Shaped playing"; S=$(bash /tmp/a/rec/study.sh $n); mkdir -p /tmp/a/rec/$n; cd /tmp/a/rec/$n; rm -rf "$n $k" $k
for f in "$U"/$n-$k-*.tar; do tar -xf "$f" --no-same-owner || { echo BAD $f; exit 1; }; done; mv "$n $k" $k; echo $k $(ls $k | wc -l)
cd /home/claude/operahouse/prototypes/study-mode
if [ $k = lines ]; then python3 -W ignore /tmp/a/rec/silent.py $n $S > /tmp/a/rec/$n/silent.txt 2>&1; grep -v 'quiet 0:' /tmp/a/rec/$n/silent.txt | grep quiet; grep -c 'quiet 0:' /tmp/a/rec/$n/silent.txt; tail -1 /tmp/a/rec/$n/silent.txt
else python3 /tmp/a/rec/drop.py /tmp/a/rec/$n; touch /tmp/a/rec/$n/ready; fi
