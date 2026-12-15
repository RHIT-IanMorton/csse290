#! /usr/bin/env python3
"""
Author: Ian Morton

I thought this was kind of fun, and I wanted to practice a little
more with my scripting skills since i think they're a bit weak rn.

I made it look more like normal grep with the highlighting and telling what file the line is in.
"""

import argparse
import subprocess

RED = "\033[31m"
RESET = "\033[0m"

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="grep recursively through all files in a tree SHA for lines matching the given expression")


    parser.add_argument("-t", "--tree", help="SHA of a tree to search")

    parser.add_argument("-s", "--search", help="Search term, a regex pattern")

    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output")

    return parser.parse_args()

def cat(sha:str):
    result = ""
    try:
        result = subprocess.run(
            ["git", "cat-file", "-p", sha],
            capture_output=True,
            text=True,
            check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print("Command failed with error: ", e.stderr)
    return result


def grep(sha:str, search:str):
    result = subprocess.run(
        f"git cat-file -p {sha} | grep '{search}' --color=always",
        capture_output=True,
        text=True,
        shell=True)

    if result.returncode > 1:
        raise subprocess.CalledProcessError(result.returncode, result.args, result.stdout, result.stderr)
    return result.stdout
    

# recursively grep if SHA is another tree
def grep_tree(sha:str, search:str) -> str:
    result = cat(sha)
    
    shas = result.split()
    shas = [val for ind,val in enumerate(shas) if ind % 4 != 0] # throw out first thingy

    result_string = ""
    while len(shas) != 0:
        type = shas.pop(0)  # is 'blob' or 'tree'
        if type == 'blob':
            grep_result = grep(shas.pop(0), search) # grep that blob
            file_str = RED + shas.pop(0) + ":   " + RESET
            if grep_result:
                result_string += file_str + grep_result + "\n"
        elif type == 'tree':
            result_string += grep_tree(shas.pop(0), search)
            shas.pop(0)
        else:
            raise ValueError("SHA is not a blob or tree ??????")
    return result_string
    


def main() -> None:
    args = parse_args()

    if args.verbose:
        print(f"Searching from {args.tree} ...")

    output = grep_tree(args.tree, args.search)
    # output = grep("52080ffd6", "WARRANT")

    print(output)

    



if __name__ == "__main__":
    main()