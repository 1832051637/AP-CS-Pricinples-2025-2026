# TaskList

A lightweight macOS task manager with a global CLI (`tl`) and daily background notifications powered by `launchd`.

---

## Features

- Create, edit, delete tasks
- Pin important tasks
- Local persistent storage (serialized)
- Daily due-task notifications
- Java Swing desktop GUI
- macOS `launchd` background scheduler
- Global CLI command (`tl`)

---

## Requirements

- macOS (required)
- Java 14+
- Tested with OpenJDK 25 LTS

Check Java:

```bash
java -version
```

---

## Quick Start

### Install

```bash
./scripts/install.sh
```

This will:

- Build the project
- Install TaskList to `/usr/local/lib/tasklist`
- Register global `tl` command
- Setup permissions

---

### Run GUI

```bash
tl
```

---

## CLI Usage

After installation, you can use `tl` globally:

```bash
tl 
tl remind 7
```

---

## Build

Compile and package the project:

```bash
./scripts/build.sh
```

---

## Clean

Remove build artifacts:

```bash
./scripts/clean.sh
```

---

## Scheduler (macOS launchd)

### Enable daily notifications

```bash
tl sc
```

Creates a `launchd` agent that:

- Runs daily in the background
- Checks due tasks
- Triggers system notifications

---

### Disable scheduler

```bash
tl rm
```
(Removes launchd job only, user data is preserved)

---

## Reset Application
⚠️ Danger: This permanently deletes all user data.

```bash
tl rs
```

---

## Data Storage

All user data is stored in `~/.tasklist`

- Uses Java object serialization
- No external database required

---

## Project Structure

```text
TASKLIST/
├── src/                 Core source code
├── bin/                 Compiled output
├── data/                Persistent user data         (ignored in git)
├── logs/                Runtime logs                 (ignored in git)
├── scripts/             Install & automation scripts
├── TaskList.jar         GUI application
└── TaskListDailyJob.jar Background scheduler job
```

---

## Uninstall

### Manual (advanced users only)

```bash
sudo rm -rf /usr/local/lib/tasklist
sudo rm -rf /usr/local/bin/tl
rm -rf ~/.tasklist
```

---

## Architecture Overview

TaskList consists of three main components:
- Core Engine
  Task management, serialization, scheduling logic
- GUI Layer (Swing)
  Desktop interface for task interaction
- System Integration Layer
  macOS `launchd` background job + CLI wrapper (`tl`)

---

## Notes

- Notifications are handled by `DailyJob`
- Scheduler relies on macOS `launchd`
- CLI acts as a wrapper over core Java runtime
- All scripts are macOS `.sh` files

---

## Design Philosophy

- Local-first (no cloud dependency)
- Minimal setup friction
- CLI-first usability with GUI fallback
- macOS-native scheduling via `launchd`