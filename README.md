# Data Science Project

A personal project to advance my career in Data Science.

Markdown reference: [Markdown Cheat Sheet](https://www.markdownguide.org/cheat-sheet/)

---

## Completed Tasks

- CLI Commands from **Powershell/CMD (mainly used)** and **Ubuntu/Linux (eventually will come later on in main projects)**
- Git Version Control from **GitHub & GitLab (both of them synchronized with VSC as a 'middle man')** and **Git Bash (rarely used)**

*The rest of the tasks are categorised into its own subheadings respectively below:*

---

## Python Fundamental Topics

All fundamental and applied topics learnt in their respective folder, known as `fundamental_topics`.

---

### Imperative Programming

| Topic Name                    | Descriptions                                                                                                          |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Environment & Execution       | **(PyCharm / Visual Studio Code) IDE installation, interpreter mechanics, `print()`**                         |
| Variables & Core Types        | **Data declarations, interactive `input()`, type casting via `int()` / `float()`**                        |
| String Manipulation           | **F-strings, index parsing, multi-line strings, string methods**                                                |
| Arithmetic & Maths Operations | **Operators, BIDMAS operatortions, maths module functions**                                                     |
| Conditions & Control Flow     | **`if`, `elif`, `else`, logical `and` / `or` / `not`, comparison operators**                        |
| Loops & State Control         | **`while` loops, `for` loops, nested loops, `break` statements**                                          |
| Lists & Matrices              | **Arrays, 2D Matrices, index modification, list methods like `.append()` and `.sort()`**                    |
| Tuples & Dictionaries         | **Immutable sequences, tuple unpacking, key-value data structures**                                             |
| Functions                     | **`def` blocks, positional/keyword arguments, parameter passing, `return` statements**                      |
| Exceptions                    | **`try`, `except` error handling structures**                                                               |
| Reusable Logic & Code Style   | **Function refactoring, `#` syntax comments documentation**                                                   |
| Modules                       | **Importing, creating modules and descriptions of its various types**                                           |
| Scope Resolution              | **Range of variable scopes within functions i.e. (LEGB) Local -> Enclosed -> Global -> Built-in**               |
| `__main__`                  | **Software Development Practical and Security Function using `def main():` and `if __name__ == __main__:`** |
| `datetime`                  | **Applied dates, times, timezones, formatting, and time-based comparisons via `datetime` module**             |

---

### Object-Oriented Programming

| Topic Name                         | Descriptions                                                                                                                                                                             |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Classes                            | **Objects and classes through import created modules, and fundamental variable assignments**                                                                                       |
| Class Variables                    | **Outside of constructor's scope as a global variable**                                                                                                                            |
| Constructors                       | **`def __init__ (self)` -> `self.variable == variable` and printing the objects within the class itself**                                                                      |
| Inheritance                        | **Combination of the classes, methods and constructors and derived the basic definitions to grasp its full use and applications**                                                  |
| Multiple & Multi-Level Inheritance | **Extension of inheritance with applied child and parent classes, its methods, attributes and functions all intertwined / interconnected to each other**                           |
| Abstract Classes                   | **Applied classes of non - instantitated rules to understand its own functions through parent and child classes**                                                                  |
| `super()`                        | **Applied constructors of `def __init__(self,...)` -> `super().__init__(...)`**                                                                                                |
| Polymorphism                       | **Fundamental OOP concept. *Go to **Inheritence** as reference***                                                                                                          |
| Aggregation                        | **"Has-a" relationship -> refers 'independent' classes**                                                                                                                           |
| Composition                        | **"Owns-a" relationship. Uses 'components' (dependents) to represent a composite object (independent)**                                                                            |
| Nested Classes                     | **Similar to `Nested Loops` in `Imperative Programming`. *Go towards `Inheritence` for more fundamental reasons***                                                         |
| Static Methods                     | **Alternative to `Instance Methods`. *Go to `Nested Loops` for further context***                                                                                            |
| Class Methods                      | **Alternative to `Static Methods`. *Go to `Nested Classes` and `Static Methods` for further context***                                                                     |
| Magic Methods                      | **Branch of `Class Methods` and `Constructors`. *Refer to `Nested Classes` for further context***                                                                          |
| Decorator                          | **Unique method used to make functions into attributes. *Go to `Abstract Methods` and `Class Methods` for more information***                                                |
| Property                           | **Combination of functions as attributes i.e. objects functioning as its own attributes. *Go to `Decorator`, `Magic Methods` and `Class Methods` for its full responses*** |
| Iterator                           | **`__iter__` and `__next__` as OOP alternatives to `while` loops and (index) increments respectively**                                                                       |
| Generator                          | **`yield` method as an alternative to `return` within `def` blocks i.e. an iterator function**                                                                               |

---

### Functional Programming

| Topic Name            | Descriptions                                                                                                                                                                                                                                                                             |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Any & All             | **`any()` and `all()` short-circuit predicate checks over iterables, including their empty-iterable semantics**                                                                                                                                                                |
| Closures              | **Nested functions capturing ("remembering") a value from their outer function even after it has finished running**                                                                                                                                                                |
| Comprehensions        | **List, set, and dictionary comprehensions as compact, declarative loops with optional `if` filters**                                                                                                                                                                            |
| Currying              | **Turning a multi-argument function into a chain of single-argument functions, i.e. `add(a, b)` becomes `add(a)(b)`**                                                                                                                                                          |
| Filter                | **`filter()` combined with lambda predicates to conditionally select items from a list - even and odd numbers, values both above and below a threshold, and non-empty strings**                                                                                                  |
| First-Class Functions | **Functions treated as values - stored in variables, passed as arguments, and returned from other functions**                                                                                                                                                                      |
| itertools Module      | **`itertools` building blocks such as `chain`, `count`, `islice`, `cycle`, `repeat` and `product`, alongside combinatoric and lazy-iterator helpers (`accumulate`, `batched`, `combinations`, `permutations`, `groupby`, `pairwise`, `tee` and more)** |
| functools Module      | **`functools` higher-order helpers: `cache` / `lru_cache`, `partial`, `reduce`, `singledispatch` and `wraps`**                                                                                                                                                       |
| statistics Module     | **Core descriptive statistics over one-shot data: `mean`, `median` family, `mode`, `stdev` / `variance` and more**                                                                                                                                                       |
| Lambda                | **Anonymous one-expression functions assigned to variables, applied across arithmetic, comparison, and conditional (ternary) use cases**                                                                                                                                           |
| Map                   | **`map()` applying a lambda across single and multiple iterables - squaring/doubling values, type conversion, and pairwise combination of 2 lists**                                                                                                                              |
| Partial Application   | **`functools.partial` pre-filling arguments to create specialised versions of a general function**                                                                                                                                                                               |
| Pipelines             | **Chaining functional steps (`filter` -> `map` -> `sorted` -> `reduce`) into immutable data flows**                                                                                                                                                                        |
| Pure Functions        | **Deterministic, side-effect-free functions contrasted with impure functions that read or change external state**                                                                                                                                                                  |
| Reduce                | **`functools.reduce` accumulating an iterable down to a single value - running sums, products, and largest items**                                                                                                                                                               |
| Sorted                | **`sorted()` returning a NEW sorted list with lambda `key` functions and `reverse`, without mutating the original**                                                                                                                                                          |
| Zip                   | **`zip()`combining multiple iterables into paired tuples, with unpacking via for loop across matched indices**                                                                                                                                                                   |

---

## Applied Foundation Projects

All python files have been made into their respective folders from each programming methods used throughout based on the applications from `fundamental_topics` folder as its reference.

---

### Imperative Programming

---

**Unit & Format Converters:**

| File Name                | Topics Covered                                                                                     |
| ------------------------ | -------------------------------------------------------------------------------------------------- |
| Fahrenheit & Celcius     | **Function fundamentals with basic conditional loops**                                       |
| Phone Number Converter   | **`match case` function & conditional loops**                                              |
| Roman Numerals Converter | **Conditional loops, `input()` functions, `match cases` fundamentals & exception rules** |
| Time Coverter            | **Fundamental `match cases`, including error catching within conditional loops**           |
| Weight Converter         | **Conditional logic integration**                                                            |

---

**Interactive Games:**

| File Name               | Topics Covered                                                                                                           |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Dice Game               | **Fundamental dictionary / sets, applied arrays / lists and applied conditional loops with creative TUI display**  |
| Haiku - Madlibs         | **F-strings with lists and `import random`**                                                                     |
| Hangman Game            | **Applied Dictionaries, for loops, tuples and conditional statements with `import random`**                      |
| Numerical Guessing Game | **`while` loop & `break` engine execution**                                                                    |
| Quiz Game               | **Fundamental lists and conditional `for` loops, including basic mathematical operations i.e. percentage score** |
| Rock Paper Scissors     | **Applied `def` functions, conditional loops with ASCII Art and formatting**                                     |
| Word Guessing Game      | **Conditional loops, `input()` functions & list fundamentals**                                                   |

---

**Math & Science Calculators:**

| File Name                     | Topics Covered                                                                                                                                |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Area & Volume Calculator      | **Functions combining 2 basic files with advanced user `input()`**                                                                    |
| Area                          | **Basic arithmetic functions with 2 values**                                                                                            |
| Area of Circle                | **Mathematical functions, including user `input()`**                                                                                  |
| Area of Triangle              | **Basic mathematical functions, with a fundamental user input function**                                                                |
| Annual Rate Calculator        | **Exception functions & formatting within mathematical formulas**                                                                       |
| Arithmetic Calculator         | **Basic `match cases` with extensive conditional loops and f-strings with the inclusion of fundamental mathematical unit formatting** |
| Arithmetic Expressions        | **Created `import math` module i.e. `Arithmetic Calculator`, f-strings and TUI displays based on `Arithmetic Calculator`**        |
| Arithmetic Iteration          | **Imported created modules, f-strings with the inclusion of fundamental mathematical formulas and TUI displays**                        |
| Card Validator Program        | **Applied for loops and list indexing with fundamental variable assignments**                                                           |
| Circle Calculator             | **Fundamental mathematical functions and imported created modules, with applied user error catching and TUI**                           |
| Circumference of Circle       | **Mathematical functions, including user `input()`**                                                                                  |
| Compound Debt Calculator      | **Mathematical formulas in relation to `Compound Interest Rate`, including fundamental conditional loops**                            |
| Compound Interest Rate        | **Mathematical formulas, including fundamental conditional loops, `try-except` error catching and f-strings**                         |
| Cosine Rule                   | **Advanced Mathematical functions**                                                                                                     |
| Euclidean Distance Calculator | **Applied mathematical functions thorugh user `input()` and an example case to check its functionality and durability**               |
| Gradient Calculator           | **Mathematical functions for calculating graphical slopes and gradients**                                                               |
| Perimeter of Triangle         | **Basic mathematical functions with user `input()`**                                                                                  |
| Pythagoras Theorem            | **Advanced Mathematical functions**                                                                                                     |
| Simple Debt Calculator        | **Mathematical formulas in relation to `Simple Interest Rate`, including fundamental conditional loops**                              |
| Simple Interest Rate          | **Mathematical formulas, including fundamental conditional loops, `try-except` error catching and f-strings**                         |
| Sine Rule                     | **Advanced Mathematical functions**                                                                                                     |
| Square Number Times Tables    | **Mathematical iteration using a single loop, modules `import`, and formatted f-strings**                                             |
| Times Tables                  | **Mathematical iteration using nested loops, advanced user `input()`, and formatted f-strings**                                       |
| Triangle Calculator           | **Functions combining 2 basic and 2 advanced files with advanced user `input()`**                                                     |
| Volume                        | **Basic arithmetic functions with 3 values**                                                                                            |

---

**Syntax Exercises:**

| File Name                  | Topics Covered                                                                                                                                                                                 |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Activity Log.txt           | *Go to `File Handling` for more*                                                                                                                                                           |
| Add                        | **`+` -> Addition**                                                                                                                                                                    |
| AIM.txt                    | *Go to `File Writer` for more*                                                                                                                                                             |
| Alarm Clock                | **`import datetime`, `import time`, `import os` and `import pygame`, with the application of alarm clocks via personalised / customised sound files when time's up**             |
| Banking Program            | **Applied arithmetic formulas under fintech, error catching, `def` functions and `match case` with TUI displays**                                                                    |
| Checkout System            | **User `input()` and type conversions**                                                                                                                                                |
| Count Up Timer             | **Foundational default arguments and `import time`**                                                                                                                                   |
| Distance Calculator        | **`floats` and user `input()` demonstration.**                                                                                                                                       |
| Divide                     | **`/` -> Division**                                                                                                                                                                    |
| Drink Script Example       | **Imports `favourite_food` from a created module and defines `favourite_drink`; runs standalone**                                                                                    |
| Email Slicer               | **Index formatting fundamentals**                                                                                                                                                        |
| Even & Odd Loop Detector   | **Fundamental conditional `for` loop and modulus operator (`%`)**                                                                                                                    |
| Factorials                 | **Iterative Sequence Multiplication**                                                                                                                                                    |
| File Handling              | **Comprehensive file I/O operations and context managers**                                                                                                                               |
| File Reader                | **Read functions and string parsing fundamentals**                                                                                                                                       |
| File Writer                | **File I/O fundamentals**                                                                                                                                                                |
| Food Menu                  | **Dictionaries and/or sets and applied conditional loops**                                                                                                                               |
| Food Script Example        | **Exposes `favourite_food` for import and a content-named `show_food_script()` entry with a `__main__` guard**                                                                     |
| Grade Boundary Calculator  | **Integers with conditional `if-else` loops**                                                                                                                                          |
| Hour Clock                 | **Fundamental `import time` and scaling it up to its real world resemblence through previous files made on such**                                                                      |
| Input / Output CSVs        | *Go to `File Handling` for more*                                                                                                                                                           |
| Input / Output JSONs       | *Go to `File Handling` for more*                                                                                                                                                           |
| Input / Output / Test TXTs | *Go to `File Handling` for more*                                                                                                                                                           |
| LeapYear                   | **Basic Mathematical functions under conditional loops**                                                                                                                                 |
| Math File                  | **Fundamental `import` modules and basic printing various cases**                                                                                                                      |
| Math Module                | **Fundamental created `import` modules and basic mathematical functions**                                                                                                              |
| Minute Time                | **Fundamental `import time` and basic scaling from its previous file to test its functionality**                                                                                       |
| Multiply                   | **`*` -> Multiplication**                                                                                                                                                              |
| Number Matrix Display      | **Nested loops with advanced formatted grid outputs**                                                                                                                                    |
| Num Pad                    | **2D lists and nested conditional loops**                                                                                                                                                |
| Prime Numbers              | **Iterative sequence filtration and identification**                                                                                                                                     |
| Random Cipher              | **`import random` and `import string`, with applied `input()` functions, f-strings and conditional loops**                                                                         |
| Random Colour Generator    | **`from random import randint`, `match-case` statements, applied f-strings, nested for loops and `try-except` error catching.**                                                    |
| Reverse List Program       | **Fundamental list manipulation via slicing and comprehensions, applied type validation using `all()` method, and conditional string formatting.**                                     |
| Seconds Countdown          | **Fundamental `import time` under its essential `def` function including f-string methods to present it accurately**                                                                 |
| Shipping Label             | **Foundational `xArgs` and `xKwargs`, applied dictionaries, and walrus operator (`:=`) under a specific for conditional loop as well as string methods being applied throughout.** |
| Shopping Cart              | **Fundamental lists under a function within a `for` conditoinal loop, including `try-except` error catching and f-string methods.**                                                  |
| Square                     | **`pow(x, y)` == `**`**                                                                                                                                                              |
| Subtract                   | **`-` -> Subtraction**                                                                                                                                                                 |
| Symbol Generator           | **Fundamental nested loops with user `input()`s, `try-except` error catching and conditional loops.**                                                                                |
| Username Status            | **Fundamental conditional expressions with advanced string methods.**                                                                                                                    |

---

### Object-Oriented Programming

---

**Syntax Fundamentals:**

| File Name            | Topics Covered                                                                                                                                                       |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bank Account         | **Encapsulation, instance methods, custom string formatting (`__str__`), state mutation through deposits and withdrawals, and object-level data management** |
| Calculator           | **Static methods, utility functions, and reusable class-level operations for arithmetic logic**                                                                |
| Car                  | **Fundamental classes, attributes, methods, constructors, and importing created modules**                                                                      |
| Device               | **Abstract classes, inheritance, method overriding, base/derived class design, and `super()` call mechanics**                                                |
| Dice                 | **Applied import modules within OOP (e.g., `from dice_game import dice_art`), object-based simulation, and basic file interaction**                          |
| Employee Contract    | **Multiple inheritance, combined class behaviour, and real-world worker role modelling**                                                                       |
| Food                 | **Multi-level inheritance, layered class hierarchies, and specialised food categories such as snacks, desserts, and drinks**                                   |
| Grocery Caloric List | **Class methods as alternative constructors, duck typing across differing grocery item types, and iterative aggregation for total caloric summation**          |
| Item                 | **Magic methods, dunder methods, custom comparisons, item lookup, and built-in operator behaviour**                                                            |
| Order                | **Class variables versus instance variables, constructors (`__init__`), object tracking, and aggregated calculations**                                       |
| Payment              | **Polymorphism, shared interfaces, and differing implementations for cash, card, and bank transfer payments**                                                  |
| Person               | **Fundamental classes, methods, and importing created modules for object practice**                                                                            |
| Point                | **Fundamental classes, methods, constructors, and importing created modules**                                                                                  |
| Real Estate          | **Property decorators, validation logic, getter/setter patterns, and real-world attribute checking**                                                           |
| Restaurant           | **Aggregation and composition, managing nested objects such as menus, and dynamic state updating**                                                             |
| School               | **Class relationships, has-a / owns-a modelling, collection management inside classes, and multi-class interaction**                                           |
| Sports               | **Nested classes, grouped related classes, and domain-specific object organisation**                                                                           |
| User Access          | **Decorator-based access control, login validation, permission checks, and wrapper logic**                                                                     |
| Worker               | **Inheritance hierarchies, subclass-specific behaviour, and switch-style matching through object type dispatch**                                               |

---

## Functional Programming

---

**Syntax Fundamentals:**

| File Name        | Topics Covered                                                                                                                  |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Grade Summary    | **Applied `filter()`, `reduce()` and `any()` / `all()` to summarise passing, failing and average student grades** |
| Number Pipeline  | **A basic `filter` -> `map` -> `reduce` data flow computing the sum of squared even numbers**                       |
| Shopping Receipt | **Applied `map()`, `filter()` and `reduce()` to total a shopping basket and print a formatted receipt**             |
| Word Frequency   | **Applied `sorted()` with lambda keys and a set comprehension to tally repeated words**                                 |

---

# University Courseworks

This is where university modules and its coursework goes under for the application of Python (*Read Above for more information about its topic usage*)

---

## CS1IP

Imperative Programming: first started as `Java` and then translated to `python` for ease.

---

**Coursework 1 -> 1st half of Semester 1 at Year 1**

| File Name      | Topics Covered                                                                                                                                                                      |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Average Grades | **`Python Fundamental Topics` -> `Imperative Programming` -> `Lists & Matrices`, `Loops & State Control`, `Conditions & Control Flow`, `Functions` and `Main`** |
| Hello          | **`Python Fundamental Topics` -> `Imperative Programming` -> `Environment & Execution`**                                                                                |
| Ice Cream      | **`Python Fundamental Topics` -> `Imperative Programming` -> `Conditions & Control Flow`, `Loops & State Control` and `Exceptions`**                                |
| Seven Segment  | **`Python Fundamental Topics` -> `Imperative Programming` -> `Lists & Matrices`, `Loops & State Control`, `Conditions & Control Flow`, `Functions` and `Main`** |
| Volume         | **`Python Fundamental Topics` -> `Imperative Programming` -> `Functions`, `Modules` and `Arithmetic & Maths Operations`**                                           |

---

**Coursework 2 -> 2nd half of Semester 1 at Year 1**

| File Name       | Topics Covered                                                                                                                                                                                   |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Sort Comparison | **`Python Fundamental Topics` -> `Imperative Programming` -> `Lists & Matrices`, `Loops & State Control`, `Conditions & Control Flow`, `Functions`, `Modules` and `Main`** |

---

## CS1OP

Object - Oriented Programming: first started as `Java` and then translated to `python` for ease despite the complexity.

---

**Project -> Semester 2 at Year 1**

| File Name | Topics Covered |
| --- | --- |
| Space Mission | **`Python Fundamental Topics` -> `Object-Oriented Programming` -> `Classes`, `Constructors`, `Inheritance`, `Abstract Classes`, `Polymorphism`, `Singleton`, `Factory` and `Observer`; `Swing GUI`, `Event Handling` and `File I/O`** |

---

## CS2PP

Dedicated for python and its third libraries to be assessed

---

**Coursework 1 -> Semester 1 at Year 2**

| File Name | Topics Covered |
| --- | --- |
| Network Analysis | **`Python Fundamental Topics` -> `Imperative Programming` -> `Functions`, `Lists & Matrices`, `Tuples & Dictionaries`, `Loops & State Control`, `Exceptions`, `Modules`, `CSV File I/O` and `Graph Theory`** |
| Car Tournament | **`Python Fundamental Topics` -> `Object-Oriented Programming` -> `Classes`, `Constructors`, `Methods` and `Operator Overloading`; `JSON & CSV File I/O`, `Greedy Algorithms` and `Dynamic Programming`** |

---

## Advanced Projects

This is for extensive and multi-level applications such as machine learning and specific topics dedicated for data science.

---

**Machine Learning**

| Folder Name   | File Types                                                                                                        |
| ------------- | ----------------------------------------------------------------------------------------------------------------- |
| Music         | **multiple `music_---.ipynb`, `music-recommender.dot`, `music-recommender.joblib` and `music.csv`** |
| Video Games   | **multiple `vg_---.ipynb`, `vg-sales-recommender.dot`, `vg-recommender.joblib` and `vgsales.csv`**  |
| Data Outliers | **`data_outlier.ipynb` and `data_outlier.py`**                                                          |

---

**Music Player**

| Folder Name | File Types                               |
| ----------- | ---------------------------------------- |
| TUI         | `mp3_` & `wav_` -> `tui_player.py` |
| GUI         | `mp3_` & `wav_` -> `gui_player.py` |

---

**Transactions**

| File Name           | File Usage / Purpose                                         |
| ------------------- | ------------------------------------------------------------ |
| transactions.py     | **Python Excel Automation Script**                     |
| transactions.xlsx   | **Raw / Original Excel Spreadsheet / Dataset**         |
| transactionsv1.xlsx | **Modified Excel sheet with barcharts and references** |

---

## Timetable

*Summer 2026 block (Jun 1 – Sep 13, now historical; kept as a tickable record. Unticked items roll into Summer 2027 Block II.)*

**Career-resource status (Oct 2026):** Applications have been started on Gradcracker, Bright Network and company websites. TargetConnect, FutureLearn and The Forage are login-credentials only — no course, virtual internship, module or certificate completed in depth on them. Bright Network, Gradcracker and the other listed resources are part of the constant internship search/application routine (CodeCracker excepted).

### Phase 1: Environment & Pure Syntax (Jun 1 – Jun 28)

- [X] **Week 1 — CLI & environment** (Windows CMD, VS Code, Boot.dev): CLI navigation without the mouse (`cd`, `mkdir`, `dir`, `cls`); install Python 3 and VS Code via terminal prompts; 25–30 h/wk
  - [X] TargetJobs: build undergraduate profile, set "Data Analyst Placements" filters (completed; ongoing internship searches/applications)
- [X] **Week 2 — Git & GitHub** (CMD, Git, Boot.dev, GitHub, TargetConnect): `git init`, `git status`, staging and commits; daily push snapshots; 28–35 h/wk
  - [ ] TargetConnect: authenticate credentials, sector notifications, career-fair dates (login credentials only; no course/module completed)
- [X] **Week 3 — Object properties & conditionals** (Coddy.tech, Códex, VS Code, GitHub, FutureLearn): typecasting logic, `if/elif/else` conditional trees evaluating console hardware configurations; 28–35 h/wk
  - [ ] FutureLearn: short business analytics course (login credentials only; course not completed)
- [X] **Week 4 — Loops & state control** (Coddy.tech, W3Schools, VS Code, GitLab, TargetJobs): `for`/`while`, control breaks, range variations, index bounds, nested loop automation scripts; 28–35 h/wk
  - [X] CV infrastructure: highlight active daily commits on resume (unverified)

---

### Phase 2: Data Structures & Algorithmic Logic (Jun 29 – Jul 26)

- [X] **Week 5 — Data collection models** (Coddy.tech, W3Schools, VS Code, GitHub, The Forage): lists, dictionaries, tuples, sets with multi-level key lookups; in-memory catalogue of 85 sports/racing games; 28–35 h/wk
  - [X] Forage: profile setup, Data Analytics virtual internships (login credentials only; no virtual internship/module completed)
- [X] **Week 6 — Functional abstraction** (Coddy.tech, VS Code, GitLab, The Forage): `def` functions, arguments, returns, local/global scope; refactor loops into a reusable search utility; 28–35 h/wk
  - [ ] Forage: virtual simulation modules, spreadsheet cleaning and client summaries (login credentials only; no module completed)
- [ ] **Week 7 — Algorithmic node charts** (GetCracked.io, Roadmap.sh, VS Code, GitHub, The Forage): Roadmap.sh (AI / Data Scientist) traversal workflows; GetCracked.io "Easy" Arrays & Sorting challenges on a 30-minute timer (unverified)
  - [ ] Forage: complete corporate tasks, extract verified certificate (login credentials only; no certificate)
- [X] **Week 8 — Indexing & Big O** (GetCracked.io, W3Schools, VS Code, GitLab, Highered): quick-lookup hash architectures, manual loop-speed tracing, markdown documentation profiles; 28–35 h/wk
  - [X] Highered: international student hub setup + target sector filters (completed; ongoing networking/search use)

---

### Phase 3: OOP & Data Analytics (Jul 27 – Aug 23)

- [X] **Week 9 — OOP patterns** (Coddy.tech, VS Code, GitHub, TargetConnect): `__init__` constructors, object state attributes, class inheritance; base `Media` class with custom-flag subclasses; 28–35 h/wk
  - [ ] TargetConnect: submit resume layout to Careers team for critique (login credentials only; no critique submitted)
- [X] **Week 10 — File I/O & NumPy** (W3Schools, Windows CMD, VS Code, GitHub, TargetJobs): `with open` filesystem interaction, `pip install numpy`, text logs into multi-dimensional matrix files; 28–36 h/wk
  - [X] TargetJobs: document entry parameters and calendars of top 15 insight-track firms (completed; ongoing internship searches/applications)
- [X] **Week 11 — Pandas DataFrames** (365 Data Science, VS Code, GitHub, Highered): Data Analyst Track; CSV game inventory ingest with `.loc`/`.iloc` slices; 28–35 h/wk
  - [X] Highered: networking panels, virtual forums, remote events (completed; ongoing networking/search use)
- [X] **Week 12 — Data cleaning & grouping** (365 Data Science, W3Schools, VS Code, GitLab): missing variables, `.groupby()` statistics; `feature-analytics` experiment branch merged back; 28–35 h/wk
  - [ ] Ecosystem alignment: finalise resume from feedback, anchor GitHub/GitLab links (unverified)

---

### Phase 4: Industrial Capstone (Aug 24 – Sep 13)

- [X] **Week 13 — Pipeline ingestion** (ProjectPro, Roadmap.sh, VS Code, Git, TargetJobs): enterprise file-tree layouts, ingestion layers trapping broken cells and dropping duplicate files; 28–35 h/wk
  - [ ] Live Application Wave 1: Spring Insight / Winter placement early-bird submissions (ongoing; Bright Network, Gradcracker and other completed resources are part of this routine)
- [X] **Week 14 — Transformation & ML/AI paths** (ProjectPro, Windows CMD, VS Code, GitHub): statistical matrix queries on cleaned dataframes, auto-export report sheets, Roadmap.sh ML / AI Paths; 28–35 h/wk
  - [ ] Live Application Wave 2: Summer 2027 Data Analyst internship applications (ongoing; Bright Network, Gradcracker and other completed resources are part of this routine)
- [X] **Week 15 — Production README & final sync** (365 Data Science, VS Code, GitHub, GitLab, Highered): API documentation and markup design; compose production-grade README; final GitHub/GitLab sync; 25–30 h/wk
  - [ ] Final profile sync: LinkedIn, Highered, TargetConnect audit (Highered completed; TargetConnect remains login-only)

---

## Project Architecture

Folders are listed first (alphabetically), then root-level files (alphabetically). Generated/vendored paths (`.git`, `.venv-win`, `.venv-wsl`, `.pytest_cache`, `__pycache__`, `.coverage`, `htmlcov`, `.mypy_cache`, `.ruff_cache`, `.ipynb_checkpoints`) are omitted, matching `TREE_SKIP` in `scripts/execution_time.py`.

```text
Data-Science-Project/
│
├── .github/                                # Dependabot configuration and the CI test workflow
├── .opencode/                              # OpenCode CLI settings for this project (pins /bin/bash for WSL launches; overrides global PowerShell default)
├── .vscode/                                # IDE local runtime environment configuration
├── agentic_models/                         # Free-tier model rotation: what to read before switching models
│   ├── AGENTS.md                           # Operating rules, project constraints, model rotation, and commit conventions
│   ├── MODEL_ALLOWANCE.md                  # Per-model route ceilings, local token usage, and the allowance left before a switch
│   └── TASK_MODEL_GUIDE.md                 # Which model for which task, at which effort level, with citations
│
├── data/                                   # Storage layer for project datasets and tracking assets
│   └── sandbox/                            # Raw pipeline source data (e.g. aim.csv)
│
├── git_repo_progress/                      # Running records of the project (progress log, retrospective, and session history)
│   ├── HISTORY_REVIEW.md                   # 22-week retrospective: contributor register, what went well and wrong, evidence-based improvements
│   └── PROGRESSION.md                      # Narrative record of learning stages, corrections, and AI use
│
├── htmlcov/                                # Generated pytest HTML coverage report (gitignored build artefact)
│
├── postgresql/                             # Relational database assets and planned query work
│   └── sandbox/                            # Schemas, migrations and query scripts (e.g. aim.sql)
│
├── python/                                 # Four paradigm lanes plus applied projects and an untested sandbox
│   ├── advanced_projects/                  # Applied portfolio builds: ML notebooks, audio players, Excel reporting
│   │   ├── machine_learning/               # scikit-learn experiments on curated CSVs, notebooks plus fitted models
│   │   │   ├── data_outliers/              # IQR outlier-capping sklearn transformer plus one report notebook
│   │   │   ├── music/                      # Fitted music recommender with accuracy, prediction and visualisation notebooks
│   │   │   └── video_games/                # VG-sales recommender, hypothesis tests and per-region IQR analysis
│   │   │
│   │   ├── music_player/                   # MP3 and WAV players in both tkinter GUI and terminal interfaces
│   │   │   ├── gui/                        # tkinter windows for MP3 and WAV playback
│   │   │   └── tui/                        # Keyboard-driven terminal players, pygame playback with ANSI menus
│   │   │
│   │   └── transactions/                   # openpyxl pipeline: xlsx in, grouped totals plus bar chart out
│   │
│   ├── functional_programming/             # Functional demos of the standard toolkit plus four pipeline-built programs
│   │   ├── fundamental_topics/             # One-file demos of the functional toolkit: map/reduce/filter through itertools and statistics
│   │   └── syntax_fundamentals/            # Four complete programs, each built from chained pure functions
│   │
│   ├── imperative_programming/             # Procedural-fundamentals lanes: topics, games, calculators, drills, converters
│   │   ├── fundamental_topics/             # Language core: collections, variables, typing, formats, scope, modules, errors
│   │   ├── interactive_games/              # Seven terminal games: dice, hangman, madlibs, quiz and guessing loops
│   │   ├── math_and_science_calculators/   # Finance, geometry and trig calculators, plus times tables and card validation
│   │   ├── syntax_exercises/               # Everyday syntax drills: file I/O, clocks, ciphers, carts and grade boundaries
│   │   └── unit_and_format_converters/     # Temperature, weight, time, phone, Roman numerals and QR PNG
│   │
│   ├── object_oriented_programming/        # Class-based modelling: frozen concept demos plus domain models
│   │   ├── fundamental_topics/             # One-file demos of the object-oriented toolkit: inheritance, composition, dunders, dataclasses, decorators
│   │   └── syntax_fundamentals/            # Domain models: BankAccount, Car, Order, Point, Worker, dice art
│   │
│   └── sandbox/                            # aim.py only - deliberately untested scratch space
│
├── rank_file_scores/                        # Generated ranking outputs and the guide explaining their criteria
│   ├── FILE_RANKING_GUIDE.md               # 0-100 scoring guide: five criteria, weighted per learning or applied tier
│   └── FILE_SCORES.md                      # Ranking results for all 160 tracked Python files under python/
│
├── requirements/                           # Dependency manifests, the script that synchronises them, and DEPENDENCIES.md (the catalogue of both)
│
├── roadmap/                                # Reference guides for the Python and data-science study path
│
├── scripts/                                # Repository inspection and benchmark utilities
│
├── tests/                                  # Checks for behaviour, invariants, structure and documentation figures
│   ├── test_advanced_projects/             # sklearn IQR capping, openpyxl pipelines and music players (mocked)
│   │   └── music_player/                   # cs1op-style sub-package: TUI engines and GUI wrappers (pygame/tkinter mocked)
│   ├── test_functional_programming/        # Deterministic, side-effect-free data transformations
│   ├── test_imperative_programming/        # Procedural state changes, conditional loops and user I/O logic
│   ├── test_object_oriented_programming/   # Object lifecycles, attribute states and mocked dependencies
│   ├── test_scripts/                       # Repo hygiene, ranking arithmetic, doc figures and rotation guards
│   └── test_university_courseworks/        # Coursework behaviour plus the lecture/practical layout guards
│
├── university_courseworks/                 # Module briefings and transposed coursework
│   ├── university_modules/                 # Rolling three-year module reference (UNIVERSITY_MODULES.md)
│   │
│   ├── year1/                              # CS1 briefings (AC, CA, DB, IP, MA, OP)
│   │   ├── modules/                        # Year 1 module briefings and the January 2026 briefing pack
│   │   │
│   │   ├── semester1/
│   │   │   └── cs1ip/                      # Java lectures with Python translations for syntax comparison
│   │   │       ├── coursework1             # hello, ice_cream, volume, seven_segment, average_grades
│   │   │       │   ├── java/               # Java sources and the IDE settings.json
│   │   │       │   └── python/             # Python translations of the Java submissions
│   │   │       │
│   │   │       ├── coursework2/            # sort_comparison with partial and full dataset exports
│   │   │       │   ├── data/               # Deck fixtures: sort10, sort100, sort10000 and the results CSV
│   │   │       │   ├── java/               # Java twin of the comparison script
│   │   │       │   └── python/             # Python translation of the comparison script
│   │   │       │
│   │   │       └── week1/ ... week12/      # Weekly lecture and practical material, one folder per week
│   │   │           ├── lecture/            # Lecture-source material for the week
│   │   │           │   ├── java/           # Java lecture sources (primary)
│   │   │           │   ├── pdf/            # Lecture slides and worked-example PDFs
│   │   │           │   └── python/         # Python translations for syntax comparison
│   │   │           │
│   │   │           └── practical           # Practical material for the week
│   │   │               ├── java/           # Java practical sources (primary)
│   │   │               ├── pdf/            # Practical briefs and solution PDFs
│   │   │               └── python/         # Python translations of the practical submissions
│   │   │
│   │   └── semester2/
│   │       ├── cs1db/                      # Databases module: sql/ and data/ beneath each week
│   │       └── cs1op/                      # Java lectures with Python translations; game coursework
│   │           ├── coursework/             # Space Mission game: java/ (30 classes) and python/ (31 files) plus pdf/
│   │           │   ├── java/               # Java game sources, gradle build, resources and JUnit tests
│   │           │   ├── python/             # Python translation of the game, resources and pytest suite
│   │           │   └── pdf/                # Coursework brief and report
│   │           └── week1/ ... week11/      # Weekly lecture and practical material, one folder per week
│   │               ├── lecture/            # Lecture-source material for the week
│   │               │   ├── java/           # Java lecture sources (primary)
│   │               │   ├── pptx/           # Lecture slides
│   │               │   └── python/         # Python translations for syntax comparison
│   │               └── practical           # Practical material for the week
│   │                   ├── java/           # Java practical sources (primary)
│   │                   ├── pdf/            # Practical briefs and solution PDFs
│   │                   └── python/         # Python translations of the practical submissions
│   │
│   ├── year2/                              # CS2 briefings (DA, AI, ON, PP, SD, SE)
│   │   ├── modules/                        # Year 2 module briefings, semester plans and the CS2PP roadmap
│   │   │
│   │   ├── semester1/
│   │   │   ├── cs2da/                      # Data analytics: java/ and python/ per week, Python translated from Java
│   │   │   └── cs2pp/                      # Python programming: lecture/ and practical/, notebooks in jupyter/
│   │   │
│   │   └── semester2/                      # Semester 2 planned, not yet populated
│   │
│   └── year3/                              # CS3 briefings (not shown yet)
│       └── modules                         # Year 3 module briefings
│
├── .gitattributes                          # LF line-ending pin (* text=auto eol=lf) and binary-file markers
├── .gitignore                              # Ignore rules: venvs, caches, artefacts, credentials (see below)
├── AGENTS.md                               # Compact entrypoint; full rules in agentic_models/AGENTS.md
├── LICENSE                                 # MIT terms
├── NOTES.md                                # Maintenance journal, study tracks and career direction
├── pyproject.toml                          # pytest, coverage, ruff and black configuration
└── README.md                               # Tasks & Projects, Project Architecture, and References
```

The `university_courseworks/` weeks share one convention, stated once rather than
repeated for all: each `weekN/` folder holds a `lecture/` and a
`practical/` half, and each half holds type folders that vary by module.
`cs1db/` carries `sql/` and `data/`, `cs1op/` and `cs1ip/` carry `java/`,
and `cs2pp/` adds a `jupyter/` folder for notebook practicals. `cs2da/`
splits by language without a lecture/practical level. In year 1 (`cs1ip/`),
year 2 (`cs2da/`) and the year 1 semester 2 OOP module (`cs1op/`), the
`java/` folder holds the primary lecture material and `python/` holds
line-by-line translations for syntax comparison; the remaining modules
carry both languages as parallel peer submissions. Each half may also carry a
`solution/` subfolder that holds the week's answer material, kept apart from
the teaching material beside it; it is optional rather than required - like an
empty `pdf/` half for CS1OP - because git cannot commit an empty folder, and a
solution that has not been written yet is legitimately empty. The exact shape is
asserted by `tests/test_university_courseworks/test_structure.py`, so the
tree above cannot drift from the folders on disk without the suite failing.
Architecture comments state each entry's purpose or meaning first; a framework
is named only where it explains that purpose. Generated and vendored paths
(`.git`, `.venv`, `.venv-win`, `.venv-wsl`, `.pytest_cache`, `__pycache__`,
`.coverage`, `htmlcov`, `.mypy_cache`, `.ruff_cache`, `.ipynb_checkpoints`) are
omitted, matching `TREE_SKIP` in `scripts/execution_time.py`.

Other root-level files are deliberately absent from the tree because they are
gitignored rather than tracked. They are not architecture: they are produced
locally and never committed, and a reader should not expect to find them in a
fresh clone. The categories are:

- Credentials: `.env`, `.env.local`, `.env.*.local` — local secrets; never
  committed (rule 6).
- Virtual environments: `.venv/`, `.venv-win/`, `.venv-wsl/`, `env/`, `venv/`
  — platform-specific Python installs (3.14.5 Windows / 3.12.3 WSL); recreated
  locally, not shared.
- Tool caches: `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `__pycache__/`,
  `.cache/` — regenerated by pytest, mypy and ruff.
- Coverage artefacts: `.coverage`, `.coverage.*`, `htmlcov/`, `coverage.xml` —
  regenerated by pytest --cov.
- CWD-relative script outputs: `/output.csv`, `/output.json`, `/transactionv1.xlsx`,
  `/qrcode.png` — written by `transactions.py` and `qrcode_generator.py` into
  whatever directory they are launched from (rules 3 and 4).
- Practice material: `/python/sandbox/aim.py` — untracked on purpose so a careless
  `git add .` cannot sweep practice code into a commit.
- Bulk data and exports: `data/` contents (except `README.md` and `sample_data/`),
  `*.parquet`, `*.feather`, `*.h5`, `*.hdf5`, `*.sql`, `*.dump`, `*.pdf`,
  `*.html` — datasets and generated reports.
- Root-level generated logs and placeholders: `activity_log.txt`, `aim.txt`,
  `clients.txt`, `system_logs.txt`, `*.txt` — runtime/owner notes.

### Project documentation (markdown files that state the project structure)

The architecture above is the map; these markdown files are the legend. Each is
tracked and states part of the project's structure, rules or progress:

- `README.md` — this file: the architecture tree, references and project overview.
- `AGENTS.md` — compact entrypoint: commands, architecture summary, key rules.
- `agentic_models/AGENTS.md` — single source of truth: full rules, model rotation,
  conventions and the running instruction set.
- `agentic_models/MODEL_ALLOWANCE.md` — per-model route ceilings, local token usage
  and allowance remaining before a switch.
- `agentic_models/TASK_MODEL_GUIDE.md` — task-to-model mapping with effort levels.
- `requirements/DEPENDENCIES.md` — dependency catalogue: tiers A/B/C, pinned
  versions and the sync workflow (Windows + WSL).
- `rank_file_scores/FILE_RANKING_GUIDE.md` — 0-100 file scoring guide.
- `rank_file_scores/FILE_SCORES.md` — ranking results for all 160 tracked Python files.
- `git_repo_progress/PROGRESSION.md` — narrative record of learning stages; session log now lives in `git_repo_progress/YYYY/YYYY-MM_SESSIONS.md`.
- `git_repo_progress/HISTORY_REVIEW.md` — 22-week retrospective (WWW/EBI).
- `NOTES.md` — maintenance journal, study tracks and career direction.

---

## References

- [1]: CLI Environment: Navigation and script execution via PowerShell/CMD and Linux/Ubuntu workflows.
- [2]: Version Control: Repository sync via GitHub, GitLab, and VS Code, supported by Git Bash CLI.
- [3]: IDE Setup (`.vscode/`): Debugger paths (`launch.json`), settings (`settings.json`), and build tasks (`tasks.json`).
- [4]: Build & Compliance: Tool setup in `pyproject.toml`, .`gitignore` data protection, and MIT LICENSE terms.
- [5]: Imperative Programming: Syntax, datatypes, control flow, functions, LEGB scope, error handling, and `main` entry guards.
- [6]: OOP Architecture (`fundamental_topics/`): Classes, abstraction, inheritance, polymorphism, encapsulation, nested classes, types of class methods and constructors.
- [7]: Functional Programming: Pure functions, mathematical data processing, and immutable data flow pipelines.
- [8]: Data Converters: Conversions for rates, temperatures, phone numbers, Roman numerals, time, and weights.
- [9]: CLI Games: Interactive terminal games including Dice (TUI), Hangman, Quiz, RPS, and Word Guessing.
- [10]: Maths & Fintech: Geometry, trigonometry, interest/debt calculators, and a TUI banking application.
- [11]: Syntax Utilities: Standalone scripts covering File I/O, timers, factorials, ciphers, and walrus operators.
- [12]: OOP Models (`syntax_fundamentals/`): Domain models including `car.py`, `person.py`, `point.py`, and `dice.py` with custom TUI graphics.
- [13]: University Courseworks: Translated CS1IP coursework including `Average Grades`, `Seven Segment`, and `Volume` logic.
- [14]: Machine Learning: Recommendation models for Music and Video Games using `.csv`, `.dot`, and `.joblib` assets.
- [15]: Excel Automation: Scripting (`transactions.py`) for processing Excel sheets and generating bar chart outputs.
- [16]: Multi-Language Layer: Raw CSV data pipelines and PostgreSQL database schemas.
- [17]: Pytest Framework: Unit tests under `tests/` mirroring imperative, OOP, and functional Python paradigms.
- [18]: Data Safety: The `[Dd]ata/` rule in `.gitignore` protects both uppercase and lowercase data tracks.
- [19]: Open Source: MIT legal framework chosen for repository distribution compliance.
- [20]: Legal Terms: Standard permissions, copyright notices, and liability limits under open-source licensing.
- [21]: Roadmap Guides: Data Science and Python learning-path references (`.pdf` / `.txt`) under `roadmap/`, guiding the study phases.
- [22]: Advanced Projects: ML experiments (`Machine Learning/`), media-playback interfaces (`Music Player/`), and Excel automation (`Transactions/`).
- [23]: Courseworks Archive: Year 1–3 module briefings and the Java-to-Python CS1IP transposition pairs under `University Courseworks/`.
- [24]: Dependencies: Tiered environment catalogue (`requirements/DEPENDENCIES.md`) splitting cross-platform All-Rounder libraries (`requirements.in`/`requirements.txt`) from Windows Dev Kits (`requirements-win_dev.in`/`requirements-win_dev.txt`).

---
