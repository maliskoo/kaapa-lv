# lane.sh x|y|z|fix : sends the waiting line farm/line-NAME.json to GitHub's machines (workflow "kaapa film", branch texts).
# One run works and one waits in every lane; a newer waiting run replaces the older one, so send the whole line again after every change.
# A repair of some seconds: put ["stripe@0-2.76,9.68-13.4"] into line-fix.json.
cd "$(dirname "$0")"; n=$1; case $n in x) p=14; m=5;; y) p=14; m=4;; z) p=14; m=3;; fix) p=10; m=4;; *) echo "x, y, z or fix"; exit 1;; esac
gh api -X POST repos/maliskoo/kaapa-lv/actions/workflows/films.yml/dispatches -f ref=texts -f "inputs[scenes]=$(cat line-$n.json)" -f "inputs[parts]=$(python3 -c "print(list(range($p)))")" -f "inputs[of]=$p" -f "inputs[at_once]=$m" -f "inputs[lane]=-$n" && echo "sent $n"
