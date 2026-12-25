# limq

jq's filter language over JSON and YAML, in one program written in [Limen](https://limen-lang.org).

```console
$ limen build main.lmn -o limq --grant fs=args:ro --grant 'env=*'
$ ./limq '.items[].metadata.name' pods.json
$ ./limq -p yaml '.spec.replicas = 5' deploy.yaml
```

The grants are part of the program: `fs=args:ro` lets it read the files named on its command line and nothing else, and `env=*` is for `$ENV.NAME`. `limen caps limq` lists them.

`limen build --grant` needs a Limen newer than 0.9.20. With 0.9.20 or older, build without it and give the grants on each run, before `--`: `./limq --grant fs=.:ro -- '.items[].metadata.name' pods.json`.

Modules (`-L DIR`, `import`) are files that the command line does not name. To use them, build with `--grant fs=.:ro`, which grants the files below the directory it runs in.

## What it does

- All of jq 1.8.1's language: paths, updates, `reduce`, `foreach`, functions, modules, dates, regular expressions, maths, `@base64` and the like. It passes jq's own tests (522 in the main file, 231 from the manual, 47 for regular expressions).
- jq's options, such as `-r`, `-c`, `-n`, `-s`, `-e`, `--arg`, `--argjson`, `--slurpfile`, `--stream`, `-f` and `-L`.
- YAML with `-p yaml`, and `-o json` or `-o yaml` for what comes out. An edited document keeps its comments, quotes, blank lines and indentation; only what the filter changed is written anew.

## How fast it is

Milliseconds on a 4-core Linux machine, 2026-12-25, best of 5:

| | limq | jq 1.8.1 | jaq 3.2.0 | gojq 0.12.17 |
|---|---|---|---|---|
| `-c .`, 51 MB | 190 | 1795 | 2899 | 1454 |
| `-r .items[].metadata.name`, 153 MB | 284 | 2127 | 904 | 1901 |
| `add`, a million numbers | 234 | 1088 | 487 | 513 |

| | limq | yq 4.55.1 | jaq | gojq |
|---|---|---|---|---|
| one field of 5,000 YAML documents | 166 | 816 | 264 | 915 |
| the same documents as JSON | 202 | 1697 | 566 | 995 |

The YAML times of `limq` depend on the machine: the day before, on the same kind of machine, the first YAML row was 302 ms, behind jaq's 274. More cases, and memory, are in [bench/results.md](bench/results.md).

## What is missing

- `$ENV` and `env` give one variable by name, but not all of them as an object.
- Bessel functions, and Unicode scripts such as `\p{Greek}` in regular expressions.
- Input that is not JSON ends with exit code 2 (jq: 5), and errors do not name the file and line they came from.
- An edit that `limq` cannot make in the text of a YAML document is written without its comments.

## How it works

JSON is checked in one pass into a tape of numbers that says where each value starts. Values are made only when a filter touches them, and parts that no filter touches are written by copying their text.

| file | |
|---|---|
| `tape.lmn`, `wrong.lmn` | reading JSON, and saying what is wrong with it |
| `value.lmn`, `out.lmn` | values and writing them |
| `lang.lmn`, `plan.lmn`, `modules.lmn` | the filter language, made into a plan |
| `run.lmn`, `lib.lmn` | running a plan, and the built-in functions |
| `dates.lmn`, `maths.lmn`, `rx.lmn`, `cats.lmn` | dates, maths, regular expressions, Unicode categories |
| `feed.lmn`, `edit.lmn` | reading files a piece at a time, and changing YAML text |

## Tests

`limen test` runs the unit tests. The others compare with the reference programs, which go in `tools/` as `jq`, `jaq`, `gojq` and `yq`:

```console
$ limen build main.lmn -o limq-modules --grant fs=.:ro --grant 'env=*'
$ (cd test && PAGER=less python3 suite.py ../limq-modules JQ_SOURCE/tests/jq.test)
$ python3 test/yaml_edits.py 1       # random edits of random YAML
$ python3 bench/gen.py               # makes the files, about 300 MB (needs PyYAML)
$ python3 bench/same.py              # the same output as jq and yq?
$ python3 bench/bench.py
```
