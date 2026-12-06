# HAMARTIA

Don't worry, it gets better :)
![](/media/klukai.jpg)

## PROJECT BANNER

```
 █████                                                     █████     ███           
░░███                                                     ░░███     ░░░            
 ░███████    ██████   █████████████    ██████   ████████  ███████   ████   ██████  
 ░███░░███  ░░░░░███ ░░███░░███░░███  ░░░░░███ ░░███░░███░░░███░   ░░███  ░░░░░███ 
 ░███ ░███   ███████  ░███ ░███ ░███   ███████  ░███ ░░░   ░███     ░███   ███████ 
 ░███ ░███  ███░░███  ░███ ░███ ░███  ███░░███  ░███       ░███ ███ ░███  ███░░███ 
 ████ █████░░████████ █████░███ █████░░████████ █████      ░░█████  █████░░████████
░░░░ ░░░░░  ░░░░░░░░ ░░░░░ ░░░ ░░░░░  ░░░░░░░░ ░░░░░        ░░░░░  ░░░░░  ░░░░░░░░ 
```
> Sick name no?

This project initially created to learn SQLite, with final objective to record a critical moments as a means of evaluation and nostalgia purposes (the latter sounds worrying to be completely honest), and hopefully a simple tool to construct abstract narrative.

SQLite Database to construct a narrative with **Labov's narrative model**. A story is stored within a normalized schema with the following hierarchy **Arc → Plot → Subplot → Segmen**, complete with evaluation annotation, soundtrack, character, dan and image to complete the moment.

## Tech Stack

![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black)

## Concept Summary

Every **plot** is one complete narrative with five Labov's component: *Abstract*, *Orientation*, *Complicating Action*, *Resolution*, and *Coda*. *Complicating Action* component contain **subplot(s)**, episodes that defines the event.

```
Arc               # Level, Stages, or Phase of our life
└─ Plot           # One complete narrative, ordered neatly within an arc
   ├─ Segmen      # Abstract, Orientation, Resolution, Coda (one per category)
   └─ Subplot     # episodes in Complicating Action
      └─ Segmen   # Complicating Action
```

*Evaluation*, **soundtrack**, **character**, and **image** is not a category, but annotation that sticks within any segment.

Few rules declared directly by the database, not the application:

- One Labov's category may only appear once per plot.
- Complicating Action must be in the subplot; other categories must be in the plot.
- The text excerpt of an evaluation must actually appear in its segment.
- Relationship between tables is maintained by foreign keys, and image paths must be relative to `media/` directory.

## Getting Started

This guide builds a database (`demo.db`) with a fictional data, and a little experiment of provided queries with its defined rules.

> [!NOTE]
> It is advised to try this on a bash terminal

### Prerequisites

SQLite 3.37 or newer (skema uses `STRICT` tables). This guide has been tested on SQLite 3.45.1.

```bash
sqlite3 --version
```

### 1. Clone and prepare the project

```bash
git clone https://github.com/yoz-rn/hamartia.git 
cd hamartia
```

### 2. Build the database from zero

```bash
sqlite3 -bail demo.db < sql/schema.sql
sqlite3 -bail demo.db < sql/seed.sql
sqlite3 -bail demo.db < sql/demo.sql
```

if no output whatsoever, then it is a success. `-bail` options stops a process when an error occures. If failed, try deleting `demo.db` (`rm demo.db`) and retry.

### 3. Check the result

```bash
sqlite3 demo.db "PRAGMA integrity_check;"
```

Expected output: `ok`

```bash
sqlite3 demo.db "SELECT id, name, holds_subplots FROM labov_category;"
```

Expected output:

```
1|Abstract|0
2|Orientation|0
3|Complicating Action|1
4|Resolution|0
5|Coda|0
```

### 4. Run an example query

```bash
sqlite3 -header -column demo.db < sql/queries.sql
```

The first query prints a whole story sequentially, in a way. Query 2, 3, 7, and 9 is deliberately so (no output whatsoever): It means the data is secure.

### 5. Open interactive shell

```bash
sqlite3 -cmd "PRAGMA foreign_keys = ON;" demo.db
```

Foreign keys in SQLite are **disabled by default** and applied per connection, so this `-cmd` option must be used every time you open the database. Read more: [Explanation](docs/explanation/README.md).

### 6. Try to break the rules

In the opened shell, every query **must be rejected**:

```sql
-- Complicating Action must be in a subplot, not in plot
INSERT INTO segment (category_id, plot_id, content) VALUES (3, 1, 'Action in plot level');
```
Expected output:  `-- Runtime error: Kategori ini harus berada di subplot (19)`

```sql
-- Plot must point to an existing arc
INSERT INTO plot (arc_id, title, position) VALUES (99, 'Orphaned plot', 1);
```
Expected output: `-- Runtime error: FOREIGN KEY constraint failed (19)`

```sql
-- An excerpt must be an actual portion of the segment's content
INSERT INTO evaluation (segment_id, device_id, excerpt) VALUES (1, 2, 'kalimat yang tidak ada');
```
Expected output: `-- Runtime error: excerpt tidak ditemukan di content segmen (19)`

Exit the shell with `.quit`. Don't forgter the `.`

### Try it yourself

- Use your own database: build `_whateveryourdatabasenameis_.db` using step 2 without `demo.sql` (See: [How-to](docs/how-to/README.md)).
- Try to understand the table structure: See [Reference](docs/reference/README.md).
- Comprehend the choice of design: See [Explanation](docs/explanation/README.md).

## Documentation

Documentation is structured using [Diátaxis](https://diataxis.fr/): Four types of documents for four different needs.

| I want to... | Read | Content |
|---|---|---|
| **Learn** from scratch | [Tutorial](docs/tutorial/README.md) | Build the database story step-by-step, for those who haven't checked or try SQLite (indluding me, myself, and I while writing this very sentence) |
| **Complete** specific **task** | [How-to](docs/how-to/README.md) | Brief recipe: Table migration, Check for an orphaned entry, backup, and schema export |
| **Looking for fact(s)** about schema | [Reference](docs/reference/README.md) | Data dictionary of each table, ERD, trigger list, index, view, dan Labov's category |
| **Understanding** the design **reason** | [Explanation](docs/explanation/README.md) | Why use this specific schema , what are the limitations, and what direction it is approaching |

## Repository structure

```
.
├── README.md # <-- You are here
├── docs/
│   ├── tutorial/
│   ├── how-to/
│   ├── reference/
│   └── explanation/
├── sql/
│   ├── schema.sql        database structure (tabel, index, trigger, view)
│   ├── seed.sql          compulsory data lookup (Labov's category, evaluation device)
│   ├── demo.sql          A data containing a fictional narrative
│   ├── queries.sql       Example query that only reads data
│   └── migrations/       schema retcon history
└── .gitignore
```

## Status and roadmap

- [ ] Application using Python.
- [ ] Time dimension to clear the background of narrative.
- [ ] A converging multiple, parallel subplot modelling (I have no idea what I'm typing about lol).
- [ ] More polished soundtrack to help flavors a story.

## Last but not least

Database file (`*.db`, `*.db.bak`) and the contents of (`/media`) is not tracked by Git via `.gitignore`, so never upload your own story to the network. Data on this repo is fictional, you should've guessed it already by how corny it is.

> [!IMPORTANT]
> Your story is your divine entity that shapes who you are now. Whether it is the most merry, happy, and full of laughter that sometimes make people around feel nothing but envy; or the most f*cked up tragedy, and left the closest person to you speechless, left, then joined 3 days later with some ice cream they bought to cheer you up. Just watch Steins;Gate and you'd know what I mean, although it is not relevant but still possess one of the sickest narrative to this day anyway