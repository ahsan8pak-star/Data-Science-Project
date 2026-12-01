"""
Recreate what a fresh clone cannot carry, before the suite runs.

Git records no empty directory, and .gitignore withholds several coursework
fixtures, so every clone - and every CI runner starts from one - lacks layout
the structure guards expect to find. This script restores exactly that set:
the directory list below holds every path in the working copy with no tracked
file beneath it, plus the generated CSV the tests read but the skip registry
requires to stay untracked.

It is a no-op on a working copy that already has everything, so a local run
changes nothing. After the layout changes, refresh the list with:

    python scripts/restore_clone_content.py --regenerate
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Local-only subtrees that are never restored into a clone.
EXCLUDE = {
    ".git", ".venv-win", ".venv-wsl",
    "__pycache__", ".pytest_cache", ".ipynb_checkpoints",
}

# Every directory a clone would lack, one per line; see --regenerate.
DIRS = """
data
data/sandbox
htmlcov
postgresql
postgresql/sandbox
university_courseworks/year1/modules
university_courseworks/year1/semester1/cs1ip/coursework_induction
university_courseworks/year1/semester1/cs1ip/week1/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week1/lecture/solution
university_courseworks/year1/semester1/cs1ip/week1/practical/pdf
university_courseworks/year1/semester1/cs1ip/week1/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week1/practical/solution
university_courseworks/year1/semester1/cs1ip/week10/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week10/lecture/solution
university_courseworks/year1/semester1/cs1ip/week10/practical
university_courseworks/year1/semester1/cs1ip/week10/practical/java
university_courseworks/year1/semester1/cs1ip/week10/practical/pdf
university_courseworks/year1/semester1/cs1ip/week10/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week10/practical/python
university_courseworks/year1/semester1/cs1ip/week10/practical/solution
university_courseworks/year1/semester1/cs1ip/week11/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week11/lecture/solution
university_courseworks/year1/semester1/cs1ip/week11/practical
university_courseworks/year1/semester1/cs1ip/week11/practical/java
university_courseworks/year1/semester1/cs1ip/week11/practical/pdf
university_courseworks/year1/semester1/cs1ip/week11/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week11/practical/python
university_courseworks/year1/semester1/cs1ip/week11/practical/solution
university_courseworks/year1/semester1/cs1ip/week12/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week12/lecture/solution
university_courseworks/year1/semester1/cs1ip/week12/practical
university_courseworks/year1/semester1/cs1ip/week12/practical/java
university_courseworks/year1/semester1/cs1ip/week12/practical/pdf
university_courseworks/year1/semester1/cs1ip/week12/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week12/practical/python
university_courseworks/year1/semester1/cs1ip/week12/practical/solution
university_courseworks/year1/semester1/cs1ip/week2/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week2/lecture/solution
university_courseworks/year1/semester1/cs1ip/week2/practical
university_courseworks/year1/semester1/cs1ip/week2/practical/java
university_courseworks/year1/semester1/cs1ip/week2/practical/pdf
university_courseworks/year1/semester1/cs1ip/week2/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week2/practical/python
university_courseworks/year1/semester1/cs1ip/week2/practical/solution
university_courseworks/year1/semester1/cs1ip/week3/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week3/lecture/solution
university_courseworks/year1/semester1/cs1ip/week3/practical
university_courseworks/year1/semester1/cs1ip/week3/practical/java
university_courseworks/year1/semester1/cs1ip/week3/practical/pdf
university_courseworks/year1/semester1/cs1ip/week3/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week3/practical/python
university_courseworks/year1/semester1/cs1ip/week3/practical/solution
university_courseworks/year1/semester1/cs1ip/week4/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week4/lecture/solution
university_courseworks/year1/semester1/cs1ip/week4/practical
university_courseworks/year1/semester1/cs1ip/week4/practical/java
university_courseworks/year1/semester1/cs1ip/week4/practical/pdf
university_courseworks/year1/semester1/cs1ip/week4/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week4/practical/python
university_courseworks/year1/semester1/cs1ip/week4/practical/solution
university_courseworks/year1/semester1/cs1ip/week5/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week5/lecture/solution
university_courseworks/year1/semester1/cs1ip/week5/practical
university_courseworks/year1/semester1/cs1ip/week5/practical/java
university_courseworks/year1/semester1/cs1ip/week5/practical/pdf
university_courseworks/year1/semester1/cs1ip/week5/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week5/practical/python
university_courseworks/year1/semester1/cs1ip/week5/practical/solution
university_courseworks/year1/semester1/cs1ip/week7/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week7/lecture/solution
university_courseworks/year1/semester1/cs1ip/week7/lecture/txt
university_courseworks/year1/semester1/cs1ip/week7/practical/java
university_courseworks/year1/semester1/cs1ip/week7/practical/pdf
university_courseworks/year1/semester1/cs1ip/week7/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week7/practical/python
university_courseworks/year1/semester1/cs1ip/week7/practical/solution
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/sourceDirectory
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/sourceDirectory/a
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/sourceDirectory/b
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/sourceDirectory/b/bb
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/sourceDirectory/c
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/sourceDirectory/d
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/sourceDirectory/d/dd
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/targetDirectory
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/targetDirectory/a
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/targetDirectory/b
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/targetDirectory/c
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/targetDirectory/d
university_courseworks/year1/semester1/cs1ip/week7/practical/week_07_practical_files/targetDirectory/e
university_courseworks/year1/semester1/cs1ip/week8/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week8/lecture/solution
university_courseworks/year1/semester1/cs1ip/week8/practical/java
university_courseworks/year1/semester1/cs1ip/week8/practical/pdf
university_courseworks/year1/semester1/cs1ip/week8/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week8/practical/python
university_courseworks/year1/semester1/cs1ip/week8/practical/solution
university_courseworks/year1/semester1/cs1ip/week9
university_courseworks/year1/semester1/cs1ip/week9/lecture
university_courseworks/year1/semester1/cs1ip/week9/lecture/java
university_courseworks/year1/semester1/cs1ip/week9/lecture/pdf
university_courseworks/year1/semester1/cs1ip/week9/lecture/python
university_courseworks/year1/semester1/cs1ip/week9/lecture/solution
university_courseworks/year1/semester1/cs1ip/week9/practical
university_courseworks/year1/semester1/cs1ip/week9/practical/java
university_courseworks/year1/semester1/cs1ip/week9/practical/pdf
university_courseworks/year1/semester1/cs1ip/week9/practical/pdf/solution
university_courseworks/year1/semester1/cs1ip/week9/practical/python
university_courseworks/year1/semester1/cs1ip/week9/practical/solution
university_courseworks/year1/semester1/cs1ip/week9/practical/week_09_practical_files
university_courseworks/year1/semester2/cs1db
university_courseworks/year1/semester2/cs1db/week1
university_courseworks/year1/semester2/cs1db/week1/lecture
university_courseworks/year1/semester2/cs1db/week1/lecture/data
university_courseworks/year1/semester2/cs1db/week1/lecture/pdf
university_courseworks/year1/semester2/cs1db/week1/lecture/solution
university_courseworks/year1/semester2/cs1db/week1/lecture/sql
university_courseworks/year1/semester2/cs1db/week1/practical
university_courseworks/year1/semester2/cs1db/week1/practical/data
university_courseworks/year1/semester2/cs1db/week1/practical/pdf
university_courseworks/year1/semester2/cs1db/week1/practical/solution
university_courseworks/year1/semester2/cs1db/week1/practical/sql
university_courseworks/year1/semester2/cs1db/week10
university_courseworks/year1/semester2/cs1db/week10/lecture
university_courseworks/year1/semester2/cs1db/week10/lecture/data
university_courseworks/year1/semester2/cs1db/week10/lecture/pdf
university_courseworks/year1/semester2/cs1db/week10/lecture/solution
university_courseworks/year1/semester2/cs1db/week10/lecture/sql
university_courseworks/year1/semester2/cs1db/week10/practical
university_courseworks/year1/semester2/cs1db/week10/practical/data
university_courseworks/year1/semester2/cs1db/week10/practical/pdf
university_courseworks/year1/semester2/cs1db/week10/practical/solution
university_courseworks/year1/semester2/cs1db/week10/practical/sql
university_courseworks/year1/semester2/cs1db/week11
university_courseworks/year1/semester2/cs1db/week11/lecture
university_courseworks/year1/semester2/cs1db/week11/lecture/data
university_courseworks/year1/semester2/cs1db/week11/lecture/pdf
university_courseworks/year1/semester2/cs1db/week11/lecture/solution
university_courseworks/year1/semester2/cs1db/week11/lecture/sql
university_courseworks/year1/semester2/cs1db/week11/practical
university_courseworks/year1/semester2/cs1db/week11/practical/data
university_courseworks/year1/semester2/cs1db/week11/practical/pdf
university_courseworks/year1/semester2/cs1db/week11/practical/solution
university_courseworks/year1/semester2/cs1db/week11/practical/sql
university_courseworks/year1/semester2/cs1db/week2
university_courseworks/year1/semester2/cs1db/week2/lecture
university_courseworks/year1/semester2/cs1db/week2/lecture/data
university_courseworks/year1/semester2/cs1db/week2/lecture/pdf
university_courseworks/year1/semester2/cs1db/week2/lecture/solution
university_courseworks/year1/semester2/cs1db/week2/lecture/sql
university_courseworks/year1/semester2/cs1db/week2/practical
university_courseworks/year1/semester2/cs1db/week2/practical/data
university_courseworks/year1/semester2/cs1db/week2/practical/pdf
university_courseworks/year1/semester2/cs1db/week2/practical/solution
university_courseworks/year1/semester2/cs1db/week2/practical/sql
university_courseworks/year1/semester2/cs1db/week3
university_courseworks/year1/semester2/cs1db/week3/lecture
university_courseworks/year1/semester2/cs1db/week3/lecture/data
university_courseworks/year1/semester2/cs1db/week3/lecture/pdf
university_courseworks/year1/semester2/cs1db/week3/lecture/solution
university_courseworks/year1/semester2/cs1db/week3/lecture/sql
university_courseworks/year1/semester2/cs1db/week3/practical
university_courseworks/year1/semester2/cs1db/week3/practical/data
university_courseworks/year1/semester2/cs1db/week3/practical/pdf
university_courseworks/year1/semester2/cs1db/week3/practical/solution
university_courseworks/year1/semester2/cs1db/week3/practical/sql
university_courseworks/year1/semester2/cs1db/week5
university_courseworks/year1/semester2/cs1db/week5/lecture
university_courseworks/year1/semester2/cs1db/week5/lecture/data
university_courseworks/year1/semester2/cs1db/week5/lecture/pdf
university_courseworks/year1/semester2/cs1db/week5/lecture/solution
university_courseworks/year1/semester2/cs1db/week5/lecture/sql
university_courseworks/year1/semester2/cs1db/week5/practical
university_courseworks/year1/semester2/cs1db/week5/practical/data
university_courseworks/year1/semester2/cs1db/week5/practical/pdf
university_courseworks/year1/semester2/cs1db/week5/practical/solution
university_courseworks/year1/semester2/cs1db/week5/practical/sql
university_courseworks/year1/semester2/cs1db/week6
university_courseworks/year1/semester2/cs1db/week6/lecture
university_courseworks/year1/semester2/cs1db/week6/lecture/data
university_courseworks/year1/semester2/cs1db/week6/lecture/pdf
university_courseworks/year1/semester2/cs1db/week6/lecture/solution
university_courseworks/year1/semester2/cs1db/week6/lecture/sql
university_courseworks/year1/semester2/cs1db/week6/practical
university_courseworks/year1/semester2/cs1db/week6/practical/data
university_courseworks/year1/semester2/cs1db/week6/practical/pdf
university_courseworks/year1/semester2/cs1db/week6/practical/solution
university_courseworks/year1/semester2/cs1db/week6/practical/sql
university_courseworks/year1/semester2/cs1db/week7
university_courseworks/year1/semester2/cs1db/week7/lecture
university_courseworks/year1/semester2/cs1db/week7/lecture/data
university_courseworks/year1/semester2/cs1db/week7/lecture/pdf
university_courseworks/year1/semester2/cs1db/week7/lecture/solution
university_courseworks/year1/semester2/cs1db/week7/lecture/sql
university_courseworks/year1/semester2/cs1db/week7/practical
university_courseworks/year1/semester2/cs1db/week7/practical/data
university_courseworks/year1/semester2/cs1db/week7/practical/pdf
university_courseworks/year1/semester2/cs1db/week7/practical/solution
university_courseworks/year1/semester2/cs1db/week7/practical/sql
university_courseworks/year1/semester2/cs1db/week8
university_courseworks/year1/semester2/cs1db/week8/lecture
university_courseworks/year1/semester2/cs1db/week8/lecture/data
university_courseworks/year1/semester2/cs1db/week8/lecture/pdf
university_courseworks/year1/semester2/cs1db/week8/lecture/solution
university_courseworks/year1/semester2/cs1db/week8/lecture/sql
university_courseworks/year1/semester2/cs1db/week8/practical
university_courseworks/year1/semester2/cs1db/week8/practical/data
university_courseworks/year1/semester2/cs1db/week8/practical/pdf
university_courseworks/year1/semester2/cs1db/week8/practical/solution
university_courseworks/year1/semester2/cs1db/week8/practical/sql
university_courseworks/year1/semester2/cs1db/week9
university_courseworks/year1/semester2/cs1db/week9/lecture
university_courseworks/year1/semester2/cs1db/week9/lecture/data
university_courseworks/year1/semester2/cs1db/week9/lecture/pdf
university_courseworks/year1/semester2/cs1db/week9/lecture/solution
university_courseworks/year1/semester2/cs1db/week9/lecture/sql
university_courseworks/year1/semester2/cs1db/week9/practical
university_courseworks/year1/semester2/cs1db/week9/practical/data
university_courseworks/year1/semester2/cs1db/week9/practical/pdf
university_courseworks/year1/semester2/cs1db/week9/practical/solution
university_courseworks/year1/semester2/cs1db/week9/practical/sql
university_courseworks/year1/semester2/cs1op/coursework/pdf
university_courseworks/year1/semester2/cs1op/week1/lecture/java
university_courseworks/year1/semester2/cs1op/week1/lecture/pdf
university_courseworks/year1/semester2/cs1op/week1/lecture/python
university_courseworks/year1/semester2/cs1op/week1/lecture/solution
university_courseworks/year1/semester2/cs1op/week1/practical
university_courseworks/year1/semester2/cs1op/week1/practical/java
university_courseworks/year1/semester2/cs1op/week1/practical/pdf
university_courseworks/year1/semester2/cs1op/week1/practical/python
university_courseworks/year1/semester2/cs1op/week1/practical/solution
university_courseworks/year1/semester2/cs1op/week10/lecture/java
university_courseworks/year1/semester2/cs1op/week10/lecture/pdf
university_courseworks/year1/semester2/cs1op/week10/lecture/python
university_courseworks/year1/semester2/cs1op/week10/lecture/solution
university_courseworks/year1/semester2/cs1op/week10/practical
university_courseworks/year1/semester2/cs1op/week10/practical/java
university_courseworks/year1/semester2/cs1op/week10/practical/pdf
university_courseworks/year1/semester2/cs1op/week10/practical/python
university_courseworks/year1/semester2/cs1op/week10/practical/solution
university_courseworks/year1/semester2/cs1op/week11/lecture/java
university_courseworks/year1/semester2/cs1op/week11/lecture/pdf
university_courseworks/year1/semester2/cs1op/week11/lecture/python
university_courseworks/year1/semester2/cs1op/week11/lecture/solution
university_courseworks/year1/semester2/cs1op/week11/practical
university_courseworks/year1/semester2/cs1op/week11/practical/java
university_courseworks/year1/semester2/cs1op/week11/practical/pdf
university_courseworks/year1/semester2/cs1op/week11/practical/python
university_courseworks/year1/semester2/cs1op/week11/practical/solution
university_courseworks/year1/semester2/cs1op/week2/lecture/java
university_courseworks/year1/semester2/cs1op/week2/lecture/pdf
university_courseworks/year1/semester2/cs1op/week2/lecture/python
university_courseworks/year1/semester2/cs1op/week2/lecture/solution
university_courseworks/year1/semester2/cs1op/week2/practical
university_courseworks/year1/semester2/cs1op/week2/practical/java
university_courseworks/year1/semester2/cs1op/week2/practical/pdf
university_courseworks/year1/semester2/cs1op/week2/practical/python
university_courseworks/year1/semester2/cs1op/week2/practical/solution
university_courseworks/year1/semester2/cs1op/week3/lecture/java
university_courseworks/year1/semester2/cs1op/week3/lecture/pdf
university_courseworks/year1/semester2/cs1op/week3/lecture/python
university_courseworks/year1/semester2/cs1op/week3/lecture/solution
university_courseworks/year1/semester2/cs1op/week3/practical
university_courseworks/year1/semester2/cs1op/week3/practical/java
university_courseworks/year1/semester2/cs1op/week3/practical/pdf
university_courseworks/year1/semester2/cs1op/week3/practical/python
university_courseworks/year1/semester2/cs1op/week3/practical/solution
university_courseworks/year1/semester2/cs1op/week5/lecture/java
university_courseworks/year1/semester2/cs1op/week5/lecture/pdf
university_courseworks/year1/semester2/cs1op/week5/lecture/python
university_courseworks/year1/semester2/cs1op/week5/lecture/solution
university_courseworks/year1/semester2/cs1op/week5/practical
university_courseworks/year1/semester2/cs1op/week5/practical/java
university_courseworks/year1/semester2/cs1op/week5/practical/pdf
university_courseworks/year1/semester2/cs1op/week5/practical/python
university_courseworks/year1/semester2/cs1op/week5/practical/solution
university_courseworks/year1/semester2/cs1op/week6/lecture/java
university_courseworks/year1/semester2/cs1op/week6/lecture/pdf
university_courseworks/year1/semester2/cs1op/week6/lecture/python
university_courseworks/year1/semester2/cs1op/week6/lecture/solution
university_courseworks/year1/semester2/cs1op/week6/practical
university_courseworks/year1/semester2/cs1op/week6/practical/java
university_courseworks/year1/semester2/cs1op/week6/practical/pdf
university_courseworks/year1/semester2/cs1op/week6/practical/python
university_courseworks/year1/semester2/cs1op/week6/practical/solution
university_courseworks/year1/semester2/cs1op/week7/lecture/java
university_courseworks/year1/semester2/cs1op/week7/lecture/pdf
university_courseworks/year1/semester2/cs1op/week7/lecture/python
university_courseworks/year1/semester2/cs1op/week7/lecture/solution
university_courseworks/year1/semester2/cs1op/week7/practical
university_courseworks/year1/semester2/cs1op/week7/practical/java
university_courseworks/year1/semester2/cs1op/week7/practical/pdf
university_courseworks/year1/semester2/cs1op/week7/practical/python
university_courseworks/year1/semester2/cs1op/week7/practical/solution
university_courseworks/year1/semester2/cs1op/week8
university_courseworks/year1/semester2/cs1op/week8/lecture
university_courseworks/year1/semester2/cs1op/week8/lecture/java
university_courseworks/year1/semester2/cs1op/week8/lecture/pdf
university_courseworks/year1/semester2/cs1op/week8/lecture/pptx
university_courseworks/year1/semester2/cs1op/week8/lecture/python
university_courseworks/year1/semester2/cs1op/week8/lecture/solution
university_courseworks/year1/semester2/cs1op/week8/practical
university_courseworks/year1/semester2/cs1op/week8/practical/java
university_courseworks/year1/semester2/cs1op/week8/practical/pdf
university_courseworks/year1/semester2/cs1op/week8/practical/python
university_courseworks/year1/semester2/cs1op/week8/practical/solution
university_courseworks/year1/semester2/cs1op/week9/lecture/java
university_courseworks/year1/semester2/cs1op/week9/lecture/pdf
university_courseworks/year1/semester2/cs1op/week9/lecture/python
university_courseworks/year1/semester2/cs1op/week9/lecture/solution
university_courseworks/year1/semester2/cs1op/week9/practical
university_courseworks/year1/semester2/cs1op/week9/practical/java
university_courseworks/year1/semester2/cs1op/week9/practical/pdf
university_courseworks/year1/semester2/cs1op/week9/practical/python
university_courseworks/year1/semester2/cs1op/week9/practical/solution
university_courseworks/year2/semester1/cs2da/coursework/analysis
university_courseworks/year2/semester1/cs2da/coursework/html
university_courseworks/year2/semester1/cs2da/coursework/images
university_courseworks/year2/semester1/cs2da/coursework/pseudocode
university_courseworks/year2/semester1/cs2da/week1
university_courseworks/year2/semester1/cs2da/week1/lecture
university_courseworks/year2/semester1/cs2da/week1/lecture/html
university_courseworks/year2/semester1/cs2da/week1/lecture/pdf
university_courseworks/year2/semester1/cs2da/week1/practical
university_courseworks/year2/semester1/cs2da/week1/practical/images
university_courseworks/year2/semester1/cs2da/week1/practical/java
university_courseworks/year2/semester1/cs2da/week1/practical/pdf
university_courseworks/year2/semester1/cs2da/week1/practical/pdf/answers
university_courseworks/year2/semester1/cs2da/week1/practical/python
university_courseworks/year2/semester1/cs2da/week10
university_courseworks/year2/semester1/cs2da/week10/lecture
university_courseworks/year2/semester1/cs2da/week10/lecture/html
university_courseworks/year2/semester1/cs2da/week10/lecture/pdf
university_courseworks/year2/semester1/cs2da/week10/practical
university_courseworks/year2/semester1/cs2da/week10/practical/images
university_courseworks/year2/semester1/cs2da/week10/practical/java
university_courseworks/year2/semester1/cs2da/week10/practical/md
university_courseworks/year2/semester1/cs2da/week10/practical/pdf
university_courseworks/year2/semester1/cs2da/week10/practical/python
university_courseworks/year2/semester1/cs2da/week11
university_courseworks/year2/semester1/cs2da/week11/lecture
university_courseworks/year2/semester1/cs2da/week11/lecture/html
university_courseworks/year2/semester1/cs2da/week11/lecture/pdf
university_courseworks/year2/semester1/cs2da/week11/practical
university_courseworks/year2/semester1/cs2da/week11/practical/images
university_courseworks/year2/semester1/cs2da/week11/practical/java
university_courseworks/year2/semester1/cs2da/week11/practical/md
university_courseworks/year2/semester1/cs2da/week11/practical/pdf
university_courseworks/year2/semester1/cs2da/week11/practical/python
university_courseworks/year2/semester1/cs2da/week12
university_courseworks/year2/semester1/cs2da/week12/lecture
university_courseworks/year2/semester1/cs2da/week12/lecture/html
university_courseworks/year2/semester1/cs2da/week12/lecture/pdf
university_courseworks/year2/semester1/cs2da/week12/practical
university_courseworks/year2/semester1/cs2da/week12/practical/images
university_courseworks/year2/semester1/cs2da/week12/practical/java
university_courseworks/year2/semester1/cs2da/week12/practical/md
university_courseworks/year2/semester1/cs2da/week12/practical/pdf
university_courseworks/year2/semester1/cs2da/week12/practical/python
university_courseworks/year2/semester1/cs2da/week2/lecture
university_courseworks/year2/semester1/cs2da/week2/lecture/html
university_courseworks/year2/semester1/cs2da/week2/lecture/pdf
university_courseworks/year2/semester1/cs2da/week2/practical/pdf
university_courseworks/year2/semester1/cs2da/week2/practical/pseudocode
university_courseworks/year2/semester1/cs2da/week3/lecture
university_courseworks/year2/semester1/cs2da/week3/lecture/html
university_courseworks/year2/semester1/cs2da/week3/lecture/html/answers
university_courseworks/year2/semester1/cs2da/week3/lecture/pdf
university_courseworks/year2/semester1/cs2da/week3/practical/images
university_courseworks/year2/semester1/cs2da/week3/practical/pdf
university_courseworks/year2/semester1/cs2da/week3/practical/pdf/answers
university_courseworks/year2/semester1/cs2da/week4/lecture
university_courseworks/year2/semester1/cs2da/week4/lecture/html
university_courseworks/year2/semester1/cs2da/week4/lecture/pdf
university_courseworks/year2/semester1/cs2da/week4/practical/pdf
university_courseworks/year2/semester1/cs2da/week5
university_courseworks/year2/semester1/cs2da/week5/lecture
university_courseworks/year2/semester1/cs2da/week5/lecture/html
university_courseworks/year2/semester1/cs2da/week5/lecture/html/answers
university_courseworks/year2/semester1/cs2da/week5/lecture/pdf
university_courseworks/year2/semester1/cs2da/week5/practical
university_courseworks/year2/semester1/cs2da/week5/practical/images
university_courseworks/year2/semester1/cs2da/week5/practical/java
university_courseworks/year2/semester1/cs2da/week5/practical/pdf
university_courseworks/year2/semester1/cs2da/week5/practical/pdf/answers
university_courseworks/year2/semester1/cs2da/week5/practical/python
university_courseworks/year2/semester1/cs2da/week7/lecture
university_courseworks/year2/semester1/cs2da/week7/lecture/html
university_courseworks/year2/semester1/cs2da/week7/lecture/pdf
university_courseworks/year2/semester1/cs2da/week7/practical/images
university_courseworks/year2/semester1/cs2da/week7/practical/pdf
university_courseworks/year2/semester1/cs2da/week7/practical/python
university_courseworks/year2/semester1/cs2da/week8
university_courseworks/year2/semester1/cs2da/week8/lecture
university_courseworks/year2/semester1/cs2da/week8/lecture/pdf
university_courseworks/year2/semester1/cs2da/week8/practical
university_courseworks/year2/semester1/cs2da/week8/practical/java
university_courseworks/year2/semester1/cs2da/week8/practical/python
university_courseworks/year2/semester1/cs2pp/coursework1/anaconda_projects/data
university_courseworks/year2/semester1/cs2pp/coursework1/anaconda_projects/html
university_courseworks/year2/semester1/cs2pp/coursework1/anaconda_projects/pdf
university_courseworks/year2/semester1/cs2pp/coursework2
university_courseworks/year2/semester1/cs2pp/week1/lecture/html
university_courseworks/year2/semester1/cs2pp/week1/lecture/html/solution
university_courseworks/year2/semester1/cs2pp/week1/lecture/images
university_courseworks/year2/semester1/cs2pp/week1/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week1/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week1/practical/html
university_courseworks/year2/semester1/cs2pp/week1/practical/html/solution
university_courseworks/year2/semester1/cs2pp/week1/practical/pdf
university_courseworks/year2/semester1/cs2pp/week1/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week10/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week10/lecture/static
university_courseworks/year2/semester1/cs2pp/week10/lecture/templates
university_courseworks/year2/semester1/cs2pp/week10/practical
university_courseworks/year2/semester1/cs2pp/week10/practical/pdf
university_courseworks/year2/semester1/cs2pp/week10/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week11
university_courseworks/year2/semester1/cs2pp/week11/lecture
university_courseworks/year2/semester1/cs2pp/week11/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week11/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week11/practical
university_courseworks/year2/semester1/cs2pp/week11/practical/pdf
university_courseworks/year2/semester1/cs2pp/week11/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week12
university_courseworks/year2/semester1/cs2pp/week12/lecture
university_courseworks/year2/semester1/cs2pp/week12/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week12/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week12/practical
university_courseworks/year2/semester1/cs2pp/week12/practical/pdf
university_courseworks/year2/semester1/cs2pp/week2/lecture/html
university_courseworks/year2/semester1/cs2pp/week2/lecture/html/solution
university_courseworks/year2/semester1/cs2pp/week2/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week2/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week2/practical/html
university_courseworks/year2/semester1/cs2pp/week2/practical/html/solution
university_courseworks/year2/semester1/cs2pp/week2/practical/pdf
university_courseworks/year2/semester1/cs2pp/week2/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week3/lecture/html
university_courseworks/year2/semester1/cs2pp/week3/lecture/html/solution
university_courseworks/year2/semester1/cs2pp/week3/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week3/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week3/practical/html
university_courseworks/year2/semester1/cs2pp/week3/practical/html/solution
university_courseworks/year2/semester1/cs2pp/week3/practical/pdf
university_courseworks/year2/semester1/cs2pp/week3/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week4/lecture/html
university_courseworks/year2/semester1/cs2pp/week4/lecture/html/solution
university_courseworks/year2/semester1/cs2pp/week4/lecture/images
university_courseworks/year2/semester1/cs2pp/week4/lecture/jupyter/data
university_courseworks/year2/semester1/cs2pp/week4/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week4/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week4/practical/html
university_courseworks/year2/semester1/cs2pp/week4/practical/html/solution
university_courseworks/year2/semester1/cs2pp/week4/practical/images
university_courseworks/year2/semester1/cs2pp/week4/practical/jupyter/data
university_courseworks/year2/semester1/cs2pp/week4/practical/pdf
university_courseworks/year2/semester1/cs2pp/week4/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week4/practical/solution
university_courseworks/year2/semester1/cs2pp/week4/practical/txt
university_courseworks/year2/semester1/cs2pp/week5/lecture/data
university_courseworks/year2/semester1/cs2pp/week5/lecture/html
university_courseworks/year2/semester1/cs2pp/week5/lecture/html/solution
university_courseworks/year2/semester1/cs2pp/week5/lecture/images
university_courseworks/year2/semester1/cs2pp/week5/lecture/jupyter/solution
university_courseworks/year2/semester1/cs2pp/week5/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week5/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week5/practical/data
university_courseworks/year2/semester1/cs2pp/week5/practical/html
university_courseworks/year2/semester1/cs2pp/week5/practical/html/solution
university_courseworks/year2/semester1/cs2pp/week5/practical/images
university_courseworks/year2/semester1/cs2pp/week5/practical/jupyter/solution
university_courseworks/year2/semester1/cs2pp/week5/practical/pdf
university_courseworks/year2/semester1/cs2pp/week5/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week5/practical/solution
university_courseworks/year2/semester1/cs2pp/week7/lecture
university_courseworks/year2/semester1/cs2pp/week7/lecture/data
university_courseworks/year2/semester1/cs2pp/week7/lecture/html
university_courseworks/year2/semester1/cs2pp/week7/lecture/html/solution
university_courseworks/year2/semester1/cs2pp/week7/lecture/images
university_courseworks/year2/semester1/cs2pp/week7/lecture/jupyter
university_courseworks/year2/semester1/cs2pp/week7/lecture/jupyter/solution
university_courseworks/year2/semester1/cs2pp/week7/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week7/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week7/lecture/solution
university_courseworks/year2/semester1/cs2pp/week7/practical/data
university_courseworks/year2/semester1/cs2pp/week7/practical/html
university_courseworks/year2/semester1/cs2pp/week7/practical/html/solution
university_courseworks/year2/semester1/cs2pp/week7/practical/jupyter/solution
university_courseworks/year2/semester1/cs2pp/week7/practical/pdf
university_courseworks/year2/semester1/cs2pp/week7/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week8/lecture/data
university_courseworks/year2/semester1/cs2pp/week8/lecture/html
university_courseworks/year2/semester1/cs2pp/week8/lecture/html/solution
university_courseworks/year2/semester1/cs2pp/week8/lecture/images
university_courseworks/year2/semester1/cs2pp/week8/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week8/lecture/pdf/solution
university_courseworks/year2/semester1/cs2pp/week8/practical/html
university_courseworks/year2/semester1/cs2pp/week8/practical/html/solution
university_courseworks/year2/semester1/cs2pp/week8/practical/images
university_courseworks/year2/semester1/cs2pp/week8/practical/pdf
university_courseworks/year2/semester1/cs2pp/week8/practical/pdf/solution
university_courseworks/year2/semester1/cs2pp/week9/lecture/html
university_courseworks/year2/semester1/cs2pp/week9/lecture/images
university_courseworks/year2/semester1/cs2pp/week9/lecture/pdf
university_courseworks/year2/semester1/cs2pp/week9/lecture/requirements
university_courseworks/year2/semester1/cs2pp/week9/practical/pdf
university_courseworks/year2/semester1/cs2pp/week9/practical/pdf/solution
university_courseworks/year2/semester2
university_courseworks/year3
university_courseworks/year3/modules
"""

# The suite reads this file but the skip registry pins it as untracked, so it
# is written rather than committed - byte-for-byte the copy on disk today.
FILES = {
    "university_courseworks/year1/semester1/cs1ip/coursework2/data/"
    "sort_comparison.csv": (
        ", 10, 100, 10000\r\n"
        "bubbleSort, 1, 5, 58595\r\n"
        "mergeSort, 0, 1, 187\r\n"
    ),
}


def _tracked_dirs():
    """Directories that contain at least one tracked file, recursively."""
    listed = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    dirs = set()
    for name in listed:
        for parent in Path(name).parents:
            if str(parent) != ".":
                dirs.add(parent.as_posix())
    return dirs


def _scan_dirs():
    """Directories in this working copy that no tracked file sits beneath."""
    tracked = _tracked_dirs()
    found = []
    for dirpath, dirnames, _ in os.walk(REPO_ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE]
        rel = Path(dirpath).relative_to(REPO_ROOT).as_posix()
        if rel != "." and rel not in tracked:
            found.append(rel)
    return sorted(found)


def _restore():
    """Create whatever is missing and report what changed."""
    created = []
    for rel in DIRS.splitlines():
        rel = rel.strip()
        if not rel:
            continue
        target = REPO_ROOT / rel
        if not target.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            created.append(rel)
    for rel, content in FILES.items():
        target = REPO_ROOT / rel
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode("utf-8"))
            created.append(rel)
    return created


def _regenerate():
    """Rewrite the DIRS block from the current working copy."""
    current = "\n".join(_scan_dirs())
    text = Path(__file__).read_text(encoding="utf-8")
    updated = re.sub(
        r'DIRS = """.*?"""',
        lambda _: 'DIRS = """\n' + current + '\n"""',
        text, count=1, flags=re.S,
    )
    Path(__file__).write_text(updated, encoding="utf-8", newline="\n")
    return len(current.splitlines())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--regenerate", action="store_true",
        help="rescan the working copy and rewrite the DIRS list",
    )
    args = parser.parse_args(argv)
    if args.regenerate:
        print(f"DIRS now lists {_regenerate()} directories")
        return 0
    created = _restore()
    if created:
        print(f"restored {len(created)} path(s) a clone lacks:")
        for rel in created:
            print(f"  {rel}")
    else:
        print("nothing to restore: this working copy already has every path")
    return 0


if __name__ == "__main__":
    sys.exit(main())

