#!/bin/bash
# Verifier entry point. Grades /workspace/index.html and writes the reward; never fails the run itself.
mkdir -p /logs/verifier
cp /tests/grade.mjs /opt/grader/grade.mjs
cp /workspace/index.html /logs/verifier/page.html 2>/dev/null   # keep the page with the results, so it can be re-graded and looked at
cd /opt/grader && timeout 240 node grade.mjs /workspace /logs/verifier/reward.json /tests/needs.json 2>&1 | tee /logs/verifier/grade.out
if [ ! -s /logs/verifier/reward.json ]; then
  echo '{"reward": 0, "graded": 0, "built": 0, "error": 1}' > /logs/verifier/reward.json
fi
exit 0
