/* ============================================================
   DEMLX — what a learner needs before any course
   Reference, not a course: no XP, no progress, no quiz. Python and VS
   Code are the whole environment; notebooks run inside VS Code when a
   lesson needs them, so nothing here asks for a notebook install.
   ============================================================ */
import type { LessonBlock } from '@/types';

export interface Tool {
  id: string;
  name: string;
  /** why DEMLX uses it, in one line a beginner can read in a second */
  why: string;
  /** where it comes from, when that is not obvious */
  where?: string;
  /** the command that proves it works, when there is one */
  command?: string;
  /** what a working install looks like */
  expected?: string;
  /** plain-language instruction when there is no command to run */
  check?: string;
}

export interface GuidePart {
  title: string;
  blocks: LessonBlock[];
}

export interface GuideSection {
  title: string;
  parts: GuidePart[];
}

/**
 * The required list. One source of truth: the reference grid and the
 * environment check both read from it, so they can never disagree.
 */
export const TOOLS: Tool[] = [
  {
    "id": "python",
    "name": "Python",
    "why": "Your main programming language throughout the DEMLX learning path.",
    "where": "python.org/downloads",
    "command": "python3 --version",
    "expected": "A version number of 3.10 or newer. On Windows the command is usually python --version."
  },
  {
    "id": "vscode",
    "name": "VS Code",
    "why": "Your main environment for writing and working with code.",
    "where": "code.visualstudio.com",
    "check": "Open VS Code. If the window opens and you can create a file, it is installed.",
    "expected": "VS Code opens without an error."
  },
  {
    "id": "python-extension",
    "name": "Python extension",
    "why": "Adds Python development support directly inside VS Code.",
    "where": "VS Code → Extensions → \"Python\" by Microsoft",
    "check": "In VS Code, press Ctrl+Shift+P (Cmd+Shift+P on macOS) and type \"Python: Select Interpreter\".",
    "expected": "The command appears in the list. If it does not, the extension is not installed."
  },
  {
    "id": "terminal",
    "name": "Terminal",
    "why": "Used to run commands, install packages, and work with your development environment.",
    "where": "already on your machine",
    "command": "python3 -m pip --version",
    "expected": "A pip version. This proves the terminal can reach Python, which is what matters."
  }
];

export const GUIDE: Record<string, GuideSection> = {
  "install": {
    "title": "Install the core tools",
    "parts": [
      {
        "title": "Python",
        "blocks": [
          {
            "type": "paragraph",
            "text": "This is the one piece nothing else works without, so do it first and confirm it before moving on. A surprising share of “my code will not run” problems are really “Python was never on the PATH”."
          },
          {
            "type": "setup",
            "title": "Install Python 3.10 or newer",
            "description": "Take the installer from python.org for your system. Do not use the Microsoft Store version on Windows, and do not rely on the Python that ships with macOS — both are restricted in ways that break package installs later.",
            "items": [
              "Open python.org/downloads and download the installer it offers.",
              "On Windows: tick “Add python.exe to PATH” on the first screen, before clicking Install. This is the single most-missed step.",
              "On macOS: run the .pkg and accept the defaults.",
              "On Linux: you almost certainly have it already — run the check below before installing anything.",
              "Close every open terminal and open a new one. PATH changes only apply to new terminals."
            ],
            "lang": "bash",
            "code": "python3 --version",
            "expected_output": "a version number, not an error",
            "hint": "On Windows the command is usually python, without the 3. If you get “command not found” or the Microsoft Store opens, PATH was not set — rerun the installer, choose Modify, and tick the PATH box."
          },
          {
            "type": "paragraph",
            "text": "PATH is simply the list of folders your terminal searches when you type a command. When it says “command not found”, the program is on disk; the terminal just has not been told where to look. That is why reinstalling rarely helps and reopening the terminal often does."
          }
        ]
      },
      {
        "title": "VS Code",
        "blocks": [
          {
            "type": "paragraph",
            "text": "VS Code is where you will spend most of your time. It is free, runs on every platform, and is what the courses show — which means the help you find online will match what is on your screen."
          },
          {
            "type": "setup",
            "title": "Install VS Code",
            "description": "The editor itself. The extension that makes it understand Python comes next.",
            "items": [
              "Download VS Code from code.visualstudio.com and install it.",
              "Open it once to confirm it launches.",
              "File → Open Folder, and choose a folder for your work — open the folder, never a single file."
            ],
            "hint": "Opening the folder rather than a file matters more than it sounds: VS Code behaves differently when it knows your project root — the built-in terminal opens in the right place and the interpreter picker works."
          },
          {
            "type": "tip",
            "text": "VS Code has a terminal built into it (Ctrl+` — the backtick key, usually above Tab) and it opens in your project folder. Using it removes a whole class of “wrong directory” errors."
          }
        ]
      },
      {
        "title": "The Python extension",
        "blocks": [
          {
            "type": "paragraph",
            "text": "On its own, VS Code is a text editor: it will happily let you type Python and understand none of it. The Python extension is what adds autocompletion, error underlining, a Run button, and the interpreter picker."
          },
          {
            "type": "setup",
            "title": "Add Python support to VS Code",
            "description": "One extension, installed from inside VS Code. This is the step that connects the editor to the Python you installed.",
            "items": [
              "In VS Code, click the Extensions icon in the left bar (four squares).",
              "Search for “Python” and install the one published by Microsoft.",
              "Press Ctrl+Shift+P (Cmd+Shift+P on macOS) to open the command palette.",
              "Run “Python: Select Interpreter” and pick the version you installed."
            ],
            "hint": "The interpreter VS Code is using is shown in the bottom-right status bar. When an import works in your terminal but not in VS Code, they are pointing at different Pythons — look there first."
          },
          {
            "type": "paragraph",
            "text": "That is the whole core environment: Python to run the code, VS Code to write it in, the extension to join the two, and a terminal to drive it all."
          },
          {
            "type": "tip",
            "text": "Some later DEMLX lessons use Jupyter Notebooks for data work. You can open and run .ipynb notebooks directly inside VS Code by adding the Jupyter extension — but you do not need it now, and the lesson that uses it will say so. There is nothing to install today."
          }
        ]
      }
    ]
  },
  "project": {
    "title": "Set up a project properly",
    "parts": [
      {
        "title": "One folder, one environment",
        "blocks": [
          {
            "type": "paragraph",
            "text": "This is the habit that separates people who fight their tools from people who do not, and it takes about a minute. A virtual environment is a private folder of packages belonging to one project. Install something inside it and no other project can be affected, because they share nothing."
          },
          {
            "type": "paragraph",
            "text": "Without one, every project shares a single system-wide Python. Upgrading a package for a new project then breaks the old one, and you cannot have both. With one, that situation simply cannot arise."
          },
          {
            "type": "code",
            "lang": "bash",
            "code": "# once, inside your project folder\nmkdir demlx && cd demlx\npython3 -m venv .venv\n\n# every new terminal you open for this project\nsource .venv/bin/activate        # macOS / Linux\n.venv\\Scripts\\activate           # Windows\n\n# your prompt now starts with (.venv)\npip install pandas"
          },
          {
            "type": "tip",
            "text": "The (.venv) prefix appearing in your prompt is the proof it is active. If it is not there, pip installs system-wide instead — the exact problem you are avoiding. Check the prompt before you install anything."
          },
          {
            "type": "paragraph",
            "text": "Once packages are installed, record them. Anyone — including you on another machine — can rebuild the same environment from that one file."
          },
          {
            "type": "code",
            "lang": "bash",
            "code": "pip freeze > requirements.txt\n\n# elsewhere, in a fresh activated .venv\npip install -r requirements.txt"
          },
          {
            "type": "warning",
            "text": "Never commit the .venv folder anywhere. It is large and machine-specific, and requirements.txt already captures everything that matters."
          }
        ]
      },
      {
        "title": "Knowing where you are",
        "blocks": [
          {
            "type": "paragraph",
            "text": "A terminal always has a current folder, and commands act on it. Almost every beginner error in a terminal is really “I was in a different folder than I thought”, which is why the first command to learn is the one that tells you where you are."
          },
          {
            "type": "table",
            "headers": [
              "Goal",
              "macOS / Linux",
              "Windows"
            ],
            "rows": [
              [
                "Where am I?",
                "pwd",
                "cd"
              ],
              [
                "What is in here?",
                "ls",
                "dir"
              ],
              [
                "Go into a folder",
                "cd projects",
                "cd projects"
              ],
              [
                "Go up one level",
                "cd ..",
                "cd .."
              ],
              [
                "Make a folder",
                "mkdir demlx",
                "mkdir demlx"
              ]
            ]
          },
          {
            "type": "tip",
            "text": "Use the terminal inside VS Code (Ctrl+`) rather than a separate window — it opens in your project folder already, so there is nothing to navigate to."
          }
        ]
      }
    ]
  },
  "ready": {
    "title": "Check you are ready",
    "parts": [
      {
        "title": "Confirm each tool",
        "blocks": [
          {
            "type": "paragraph",
            "text": "Confirm each tool below. Nothing is sent anywhere — your answers stay on this device, and you can change them at any time."
          },
          {
            "type": "summary",
            "items": [
              "Python, VS Code, the Python extension and a terminal. That is the core environment.",
              "One folder per project, with its own .venv, activated before you install anything.",
              "Notebooks run inside VS Code when a lesson needs them — nothing to install today.",
              "Once the four checks below are green, every course in the library will run."
            ]
          }
        ]
      }
    ]
  }
};

export const GUIDE_ORDER = Object.keys(GUIDE);
