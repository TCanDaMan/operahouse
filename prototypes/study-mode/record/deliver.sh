n=$1; d=/mnt/project-files/study-mode/scenes/$n; mkdir -p $d; cp /tmp/a/rec/$n/stems/* /tmp/a/rec/$n/mix.flac /tmp/a/rec/$n/mix.mp3 $d/; sleep 12
m(){ ffmpeg -v error -i "$1" -map 0:a -f md5 - ; }
for f in $(ls $d); do a=/tmp/a/rec/$n/stems/$f; [ -e $a ] || a=/tmp/a/rec/$n/$f; case $f in *.json) cmp $a $d/$f;; *) [ "$(m $a)" = "$(m $d/$f)" ] || echo DIFF $f;; esac; done; ls $d | wc -l; du -sh $d; rm -rf /tmp/a/rec/$n/strings
rm -f "/mnt/user-data/uploads/Logic/Parsifal Prelude/Shaped playing/$n"-*.tar 2>/dev/null; df -h /tmp | tail -1
