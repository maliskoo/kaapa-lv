# lane.sh w|x|y|z|fix : sends the waiting line farm/line-NAME.json to GitHub's machines (workflow "kaapa film", branch texts).
# One run works and one waits in every lane; a newer waiting run replaces the older one, so send the whole line again after every change.
# GitHub takes at most 256 parts in one run: only the first 18 films of a line are sent, the rest go with the next run.
# At most ten machines in all lanes together: the daily price run needs nine and the site needs one or two to be published (20 in all).
# A repair of some seconds: put ["stripe@0-2.76,9.68-13.4"] into line-fix.json.
cd "$(dirname "$0")"; n=$1; case $n in w) p=14; m=1;; x) p=14; m=2;; y) p=14; m=2;; z) p=14; m=2;; fix) p=14; m=2;; *) echo "w, x, y, z or fix"; exit 1;; esac
gh api -X POST repos/maliskoo/kaapa-lv/actions/workflows/films.yml/dispatches -f ref=texts -f "inputs[scenes]=$(python3 -c "import json;print(json.dumps(json.load(open('line-$n.json'))[:18]))")" -f "inputs[parts]=$(python3 -c "print(list(range($p)))")" -f "inputs[of]=$p" -f "inputs[at_once]=$m" -f "inputs[lane]=-$n" && echo "sent $n"
