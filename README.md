# limq

jq's filter language over JSON and YAML, in one program written in [Limen](https://limen-lang.org).

```console
$ limq '.items[].metadata.name' pods.json
$ limq -p yaml '.spec.replicas = 5' deploy.yaml
$ kubectl get pods -o json | limq -r '.items[].metadata.name'
```

It can read the files you name on its command line and its environment variables (for `$ENV.NAME`). It cannot write files or use the network. Limen checks this in the program, and the operating system's sandbox backs it up where there is one (macOS, and Linux 5.13 or later).

## Install

Homebrew, on macOS (Apple silicon) and Linux:

```sh
brew install alfonsocampodonico/limen/limq
```

Debian 12+ and Ubuntu 22.04+, from Limen's apt repository:

```sh
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://alfonsocampodonico.github.io/limen-apt/limen.gpg | sudo tee /etc/apt/keyrings/limen.gpg >/dev/null
echo "deb [signed-by=/etc/apt/keyrings/limen.gpg] https://alfonsocampodonico.github.io/limen-apt stable main" | sudo tee /etc/apt/sources.list.d/limen.list
sudo apt update && sudo apt install limq
```

Or take the file for your system from the [releases](https://github.com/AlfonsoCampodonico/limq/releases). The Linux ones are one static file that needs nothing else, so they also run on Alpine and in an empty container image:

```dockerfile
FROM scratch
COPY limq /limq
ENTRYPOINT ["/limq"]
```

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

- Modules in the released programs (see below).
- Editing a file in place (`yq -i`): `limq` writes to standard output only.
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

## Building it

```console
$ limen build main.lmn -o limq --grant fs=args:ro --grant 'env=*'
```

The grants become part of the program: `fs=args:ro` lets it read the files named on its command line, and `env=*` is for `$ENV.NAME`. `limen caps limq` lists them. `limen build --grant` needs a Limen newer than 0.9.20. With 0.9.20, build without it and give the grants on each run, before `--`: `./limq --grant fs=.:ro -- '.items[].metadata.name' pods.json`.

### Modules

The files of modules (`-L DIR`, `import`, `include`) are not named on the command line, so the released `limq` cannot read them. To use modules, build it with `--grant fs=.:ro`, which grants the files below the directory it runs in.

`dev/release.sh` builds the released files.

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

## Licence

[MIT](LICENSE). Parts of it come from jq, mimalloc, musl and Unicode: [THIRD-PARTY.txt](THIRD-PARTY.txt).
