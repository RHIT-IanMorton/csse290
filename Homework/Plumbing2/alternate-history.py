#! /usr/bin/env python3
"""
Author: Ian Morton

"""

import argparse
import subprocess


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="grep recursively through all files in a tree SHA for lines matching the given expression")


    parser.add_argument("-t", "--trees", nargs="+", required=True, help="SHA of trees to chain together as a commit history")

    parser.add_argument("-o", "--output", "--out", help="Name of branch (ref) given to the created commit chain")
    # parser.add_argument("-o", "--output", "--out", required=True, help="Name of branch (ref) given to the created commit chain")

    # parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output")

    return parser.parse_args()

  

def update_ref(sha:str, name:str):
    try:
        subprocess.run(
            ["git", "update-ref", f"refs/heads/{name}", sha],
            check=True
        )
    except subprocess.CalledProcessError as e:
        print("Command failed with error: ", e.stderr)

def commit_tree(sha:str, parent:str|None, message:str) -> str|None:
    if parent is None:
        try:
            result = subprocess.run(
                ["git", "commit-tree", sha, "-m", f'"{message}"'],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            print("Command failed with error: ", e.stderr)
    else:
        try:
            result = subprocess.run(
                ["git", "commit-tree", sha, "-p", parent, "-m", f'"{message}"'],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            print("Command failed with error: ", e.stderr)

def main() -> None:
    args = parse_args()
    trees = list(args.trees)
    commit_chain = []

    initial_tree = trees.pop(0)
    current = commit_tree(initial_tree, None, "alternative commit initial")
    if current is None:
            raise ValueError("commit_tree failed! No commit SHA!")
    
    # print("commit sha: ", current[:8], " for tree: ", initial_tree)
    commit_chain.append(current[:8])

    commit_count = 2
    while len(trees) != 0:
        parent = current
        next_tree = trees.pop(0)
        current = commit_tree(next_tree, parent, f"alternative commit #{commit_count}")
        if current is None:
                raise ValueError("commit_tree failed! No commit SHA!")
        
        # print("commit sha: ", current[:8], " for tree: ", next_tree)
        commit_chain.append(current[:8])

        commit_count += 1

    update_ref(current, args.output)
    print(f"Created branch: {args.output}")
    print(f"Commit chain: {" -> ".join(commit_chain)}")
    print(f"Tree chain: {" -> ".join(args.trees)}")

    # tree = trees.pop(0)
    # commit = commit_tree(tree, None, "test initial")
    # if commit is None:
    #     raise ValueError("commit_tree failed! No commit SHA!")
    # print("commit sha: ", commit[:8], " for tree: ", tree)

    # tree = trees.pop(0)
    # commit = commit_tree(tree, commit, "test next")
    # if commit is None:
    #     raise ValueError("commit_tree failed! No commit SHA!")
    # print("commit sha: ", commit[:8], " for tree: ", tree)

    
# ../alternate-history.py -t 4a218e805a4b cafd0d12 e6ab292b -o alternative-history-branch


if __name__ == "__main__":
    main()