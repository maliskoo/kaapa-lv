# get.sh SCENE RUN PART... : frames of finished parts into /tmp/fr/SCENE
n=$1; r=$2; shift 2; mkdir -p /tmp/fr/$n; for p in "$@"; do d=/tmp/dl/$n-$p-$r; rm -rf $d; gh run download $r -R maliskoo/kaapa-lv -n $n-$p -D $d || echo "missing $p"; find $d -name '*.jpg' -exec cp {} /tmp/fr/$n/ \; ; rm -rf $d; done; ls /tmp/fr/$n | wc -l
