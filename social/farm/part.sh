# part.sh SCENE PART... : single parts of 14 again (a machine failed), in a lane of their own
n=$1; shift; gh api -X POST repos/maliskoo/kaapa-lv/actions/workflows/films.yml/dispatches -f ref=texts -f "inputs[scenes]=[\"$n\"]" -f "inputs[parts]=[$(echo $* | tr ' ' ',')]" -f "inputs[of]=14" -f "inputs[at_once]=2" -f "inputs[lane]=-part" && echo "sent $n $*"
