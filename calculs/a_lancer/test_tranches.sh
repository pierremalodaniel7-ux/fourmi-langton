# TRANCHES=2
# Test du parallélisme (30/11) : chaque tranche écrit son numéro ; la fusion compte les tranches.
if [ "$TRANCHE" = fusion ]; then
  n=$(cat $OUT/tranche_*/resume.txt | grep -c OK)
  echo "TEST TRANCHES : $n/$NTRANCHES tranches OK" > $OUT/resume.txt; exit 0
fi
./src/fourmi "RL|0,0,H|" -T 11000 2>&1 | tail -2
echo "OK tranche $TRANCHE/$NTRANCHES, $NPROC cœurs" > $OUT/resume.txt
