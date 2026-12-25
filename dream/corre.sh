#!/bin/bash
# produção completa, retomável: 4 processos
export BASE=${BASE:?} TH=1; cd "$(dirname "$0")"; F=$BASE; W=540;H=960
sc(){ case $1 in A|B|C|D|K) echo sala;; E|H) echo tarde;; F|G) echo wc;; *) echo por;; esac; }
{ for s in E H A C D G B J K F I; do n=2; [ $s = E -o $s = H -o $s = A ] && n=3; for p in $(seq 0 $((n-1))); do echo "key $s $p $n 18"; done; done
for s in B C D A E F G H I J K; do echo "kpos $s 0 1 1"; done
for s in C B H K G E F I; do for p in 0 1 2 3; do echo "dyn $s $p 4 13"; done; done
for s in A B C D E F G H I J K; do for p in 0 1; do echo "pos $s $p 2 1"; done; done; } > $F/fila.txt
run(){ set -- $1; d=$1; [ $1 = kpos ] && d=key; python3 filme.py $F/bd/$(sc $2).blend $1 $F/$d $3 $4 $2 $W $H $5 2>&1 | grep 'feito\|Error\|error' ; }
export -f run sc; export F W H
xargs -a $F/fila.txt -d '\n' -P 4 -I{} bash -c 'run "{}"' >> $F/prod.log 2>&1
echo FIM >> $F/prod.log
