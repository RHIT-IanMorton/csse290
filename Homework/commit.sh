ROOT=$(git rev-parse --show-toplevel)
mv $ROOT/Homework/ex_repo/.git/ $ROOT/Homework/ex_repo/dot-git/

git commit "$@"
EXIT_CODE=$?

# Only run post-commit tasks if the commit actually succeeded
if [ $EXIT_CODE -eq 0 ]; then
  mv $ROOT/Homework/ex_repo/dot-git/ $ROOT/Homework/ex_repo/.git/
fi

