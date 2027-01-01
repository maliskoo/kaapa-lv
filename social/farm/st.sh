# st.sh RUN... : which parts are done, running, waiting (run numbers: gh run list -R maliskoo/kaapa-lv -w films.yml)
for r in "$@"; do echo "== $r"; gh run view $r -R maliskoo/kaapa-lv --json jobs -q '.jobs[]|[.name,.status,.conclusion]|@tsv' | sed 's/render (//;s/)//;s/, /-/' | awk -F'\t' '{k=($2=="completed")?$3:$2; a[k]=a[k]" "$1} END{for(i in a) print "  " i ":" a[i]}' | cut -c1-400; done
