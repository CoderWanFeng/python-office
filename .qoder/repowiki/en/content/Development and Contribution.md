# Development and Contribution

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [README-CN.md](file://README-CN.md)
- [setup.py](file://setup.py)
- [setup.cfg](file://setup.cfg)
- [office/__init__.py](file://office/__init__.py)
- [office/api/__init__.py](file://office/api/__init__.py)
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/word.py](file://office/api/word.py)
- [office/lib/excel/excel2csv.py](file://office/lib/excel/excel2csv.py)
- [office/lib/word/docx_replace.py](file://office/lib/word/docx_replace.py)
- [skills/README.md](file://skills/README.md)
- [skills/word/docx_replace/SKILL.md](file://skills/word/docx_replace/SKILL.md)
- [tests/test_main.py](file://tests/test_main.py)
- [tests/test_code/test_merged_contributions_api.py](file://tests/test_code/test_merged_contributions_api.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Contribution Principles](#contribution-principles)
4. [Step 1: Link a Valid Issue](#step-1-link-a-valid-issue)
5. [Step 2: Develop on the develop Branch](#step-2-develop-on-the-develop-branch)
6. [Step 3: Modify the Official Directories](#step-3-modify-the-official-directories)
7. [Step 4: Tests, Documentation and Pull Request](#step-4-tests-documentation-and-pull-request)
8. [How Qoder Helps Maintain the Project](#how-qoder-helps-maintain-the-project)
9. [Coding Standards and FAQ](#coding-standards-and-faq)

## Introduction
This document describes the development and contribution workflow of python-office. The library is a real open-source project: every reviewed contribution is merged into the mainline and shipped with `pip install python-office`. Each capability is exposed as an independent Skill with its own `SKILL.md` so that both humans and AI tools can discover and call it.

> **Maintenance note**: Day-to-day Issue triage, PR review, regression testing, conflict resolution and Wiki synchronization are assisted by [Qoder](https://qoder.com/). Final merge decisions are confirmed by the project maintainer.

**Section sources**
- [README.md](file://README.md)
- [README-CN.md](file://README-CN.md)

## Project Structure
The repository is organized around a small set of official directories. Community code lives in the same official module structure as the rest of the project, so reviewed features ship together with the package.

- `office/api/`: public API entry points.
- `office/lib/`: concrete implementations grouped by module (`excel/`, `file/`, `word/`, ...).
- `skills/`: 86 per-function Skills, each with `SKILL.md`.
- `tests/test_code/`: unit tests; fixtures live in `tests/assets/`.
- `examples/`: runnable usage examples.
- `.qoder/repowiki/`: the Qoder-generated documentation knowledge base.

```mermaid
graph TD
A[python-office] --> B[office]
A --> C[skills]
A --> D[examples]
A --> E[tests]
A --> F[wiki]
A --> G[gui]
B --> H[api]
B --> I[lib]
I --> J[excel]
I --> K[file]
I --> L[word]
E --> M[test_code]
```

**Diagram sources**
- [README.md](file://README.md)
- [setup.py](file://setup.py)

**Section sources**
- [README.md](file://README.md)
- [skills/README.md](file://skills/README.md)

## Contribution Principles
- **Contributions in official directories**: the legacy `contributors/` personal-folder model has been removed. Useful code was merged into `office/lib/`, `office/api/`, `skills/` and `tests/`. Do not create personal contribution folders — such PRs will not be merged and are not shipped.
- **Issue first, then PR**: every PR should be linked to a valid Issue.
- **One PR, one problem**: do not mix unrelated changes or reformat untouched files.
- **Tests and docs together**: fix bugs with regression tests, add normal and boundary tests for new features, and add a `SKILL.md` plus an update to `skills/README.md` for new Skills.
- **Stay compatible**: do not break existing API usage; import new optional dependencies lazily inside functions.

**Section sources**
- [README.md](file://README.md)
- [README-CN.md](file://README-CN.md)

## Step 1: Link a Valid Issue
Search for an existing Issue first; if none exists, open one describing:

- **Bug**: python-office version, OS / Python version, minimal reproduction, full traceback, expected vs. actual behavior.
- **Feature**: use case, expected call signature, input/output examples.
- **Large changes** (new modules, public interface changes, new dependencies): discuss the design in the Issue before writing code.

General Python learning questions or personal exercises unrelated to python-office should not be submitted as Issues or PRs.

**Section sources**
- [README.md](file://README.md)
- [README-CN.md](file://README-CN.md)

## Step 2: Develop on the develop Branch

```bash
# Fork the repository and clone it locally
git clone https://github.com/YOUR_USERNAME/python-office.git
cd python-office

# Create your branch from the latest develop
git checkout develop
git pull upstream develop
git checkout -b fix/xxx   # use fix/ for bugs, feat/ for features
```

**Section sources**
- [README-CN.md](file://README-CN.md)

## Step 3: Modify the Official Directories

| Directory | Purpose |
|-----------|---------|
| `office/api/` | Public API entry points; expose new functions here |
| `office/lib/` | Concrete implementations grouped by module (`excel/`, `file/`, `word/`, ...) |
| `skills/<category>/<function>/` | Skill wrapper and `SKILL.md` for every public function |
| `tests/test_code/` | Unit tests; test data goes to `tests/assets/` |

Merged contributions as examples:
- Excel utilities (`excel2csv`, `excel_filter`, `excel_sort`, ...) live in `office/lib/excel/` and are exposed by `office/api/excel.py`.
- `docx_replace` lives in `office/lib/word/docx_replace.py`, is exposed by `office/api/word.py`, and has a Skill at `skills/word/docx_replace/`.
- `batch_rename_by_excel` lives in `office/lib/file/batch_rename_by_excel.py` and is exposed by `office/api/file.py`.

```mermaid
flowchart TD
U["User code"] --> S["skills/<category>/<function>/__init__.py"]
S --> L["office/lib/<module>/<impl>.py"]
U --> A["office/api/<module>.py"]
A --> L
T["tests/test_code/test_*.py"] --> A
T --> L
```

**Diagram sources**
- [office/api/excel.py](file://office/api/excel.py)
- [office/lib/excel/excel2csv.py](file://office/lib/excel/excel2csv.py)
- [office/lib/word/docx_replace.py](file://office/lib/word/docx_replace.py)
- [skills/word/docx_replace/SKILL.md](file://skills/word/docx_replace/SKILL.md)

**Section sources**
- [office/api/word.py](file://office/api/word.py)
- [office/lib/word/docx_replace.py](file://office/lib/word/docx_replace.py)

## Step 4: Tests, Documentation and Pull Request
1. Run the related tests locally:

   ```bash
   python -m pytest tests/test_code/<your_test_file>.py -q
   ```

2. Complete the documentation: describe parameters, return values and dependencies in docstrings; add a `SKILL.md` for new Skills and update `skills/README.md`; update the corresponding `.qoder/repowiki/` pages when public APIs or Skill counts change.
3. Push your branch and open a PR against `develop` (not `main`), link the Issue (for example `Fixes #123`), and explain the change and how it was verified.
4. Wait for CI and review; after addressing feedback, the maintainer merges the PR into `develop`.

```mermaid
flowchart TD
Start["Link a valid Issue"] --> Branch["Create fix/ or feat/ branch from develop"]
Branch --> Code["Modify office/api, office/lib, skills, tests"]
Code --> Test["Run pytest"]
Test --> Doc["Update docs and wiki"]
Doc --> PR["Open PR to develop with Issue link"]
PR --> CI["CI and Qoder review"]
CI --> Human["Maintainer confirms merge"]
Human --> Release["Shipped with the next release"]
```

**Diagram sources**
- [README.md](file://README.md)
- [tests/test_code/test_merged_contributions_api.py](file://tests/test_code/test_merged_contributions_api.py)

**Section sources**
- [README.md](file://README.md)
- [tests/test_main.py](file://tests/test_main.py)

## How Qoder Helps Maintain the Project
- **Issue triage**: separate reproducible bugs and valid feature requests from invalid questions, and ask for reproduction details before development starts.
- **PR review**: check whether changes follow the official directory layout, duplicate existing functionality, introduce unnecessary dependencies, or break compatibility.
- **Local verification**: run relevant tests, compile checks and conflict checks to confirm a PR can be merged safely.
- **Conflicts and wrap-up**: resolve merge conflicts, tidy tests and docs, and clean up legacy directories when necessary (for example the removal of `contributors/` and the updated contribution workflow).
- **Human sign-off**: breaking changes, releases and final merges are still confirmed by the maintainer.

**Section sources**
- [README.md](file://README.md)
- [README-CN.md](file://README-CN.md)

## Coding Standards and FAQ
- Start files with `# -*- coding: UTF-8 -*-` and a short Chinese description, matching existing modules.
- Import optional dependencies lazily inside functions so that importing a module does not force installing every dependency.
- Do not touch unrelated files, and never commit personal data, secrets or local cache directories (`.qoder/`, `.venv/`, `__pycache__`).
- If you cannot find an old `contributors/` file: useful implementations were moved to `office/lib/`, `office/api/` and `tests/test_code/` — modify the official directories instead.
- If the Wiki disagrees with the code: the current `develop` branch wins; fixing the Wiki in the same PR is welcome.

**Section sources**
- [README.md](file://README.md)
- [office/api/excel.py](file://office/api/excel.py)
- [office/lib/word/docx_replace.py](file://office/lib/word/docx_replace.py)
- [setup.cfg](file://setup.cfg)
