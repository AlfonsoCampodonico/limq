# jq and yq in Limen: first timings

One machine: 4-core cloud VM, Linux x86-64, 2026-12-24. Best of 3 runs (18 for startup), tools taking turns, output to a file in memory.
Limen 0.9.18; jq 1.8.1, jaq 3.2.0, gojq 0.12.17, yq (Go) 4.55.1. Milliseconds, then peak memory.

| case | filter | file | Limen | jq | jaq | gojq | yq |
|---|---|---|---|---|---|---|---|
| startup | `-r .metadata.name` | pod.json | 1.9 ms, 14 MB | 2.3 ms, 14 MB | 2.7 ms, 14 MB | 2.1 ms, 14 MB |  |
| identity-c | `-c .` | pods.min.json | 192.3 ms, 111 MB | 1786.0 ms, 530 MB | 2566.7 ms, 612 MB | 1518.2 ms, 542 MB |  |
| pretty | `.` | pods.min.json | 334.4 ms, 111 MB | 2434.2 ms, 530 MB | 3646.4 ms, 612 MB | 1611.0 ms, 542 MB |  |
| names | `-r .items[].metadata.name` | pods.json | 275.6 ms, 295 MB | 2063.4 ms, 524 MB | 877.7 ms, 709 MB | 2128.4 ms, 624 MB |  |
| select | `-r .items[] &#124; select(.status.phase != "Running") &#124; .metadata.name` | pods.json | 273.4 ms, 296 MB | 2063.6 ms, 524 MB | 912.8 ms, 709 MB | 2116.6 ms, 627 MB |  |
| restarts | `-c [.items[] &#124; {n: .metadata.name, r: ([.status.containerStatuses[].restartCount] &#124; add)}] &#124; map(select(.r > 5)) &#124; length` | pods.json | 304.3 ms, 295 MB | 2181.1 ms, 536 MB | 1090.9 ms, 713 MB | 2177.1 ms, 647 MB |  |
| group | `-c .items &#124; group_by(.metadata.namespace) &#124; map({ns: .[0].metadata.namespace, n: length})` | pods.json | 283.1 ms, 295 MB | 2048.1 ms, 527 MB | 987.4 ms, 715 MB | 2180.1 ms, 633 MB |  |
| edit | `-c .items[].spec.containers[].imagePullPolicy = "Always"` | pods.min.json | 428.2 ms, 249 MB | 2003.5 ms, 569 MB | 2673.7 ms, 616 MB | 1833.4 ms, 564 MB |  |
| ndjson-field | `-r .path` | events.ndjson | 412.2 ms, 14 MB | 1383.5 ms, 14 MB | 1564.7 ms, 79 MB | 3058.3 ms, 14 MB |  |
| ndjson-select | `-c select(.status >= 500 and .ms > 200) &#124; {ts, path, u: .user.id}` | events.ndjson | 468.0 ms, 14 MB | 1591.6 ms, 14 MB | 1845.6 ms, 79 MB | 3094.5 ms, 14 MB |  |
| sum | `add` | nums.json | 241.3 ms, 159 MB | 1064.2 ms, 78 MB | 469.6 ms, 133 MB | 584.4 ms, 151 MB |  |
| loop | `-n reduce range(3000000) as $i (0; . + $i)` |  | 321.1 ms, 14 MB | 706.5 ms, 14 MB | 676.5 ms, 14 MB | 798.0 ms, 14 MB |  |
| fib | `-n def f: if . < 2 then . else (. - 1 &#124; f) + (. - 2 &#124; f) end; 25 &#124; f` |  | 52.1 ms, 14 MB | 92.0 ms, 14 MB | 160.9 ms, 58 MB | 71.3 ms, 14 MB |  |
| yaml-startup | `-r .metadata.name` | dep.yaml | 2.4 ms, 14 MB |  | 3.1 ms, 14 MB | 3.0 ms, 14 MB | 5.3 ms, 14 MB |
| yaml-names | `.metadata.name` | deps.yaml | 286.2 ms, 155 MB |  | 271.4 ms, 19 MB | 1097.3 ms, 14 MB | 1061.7 ms, 18 MB |
| yaml-image | `.spec.template.spec.containers[].image` | deps.yaml | 311.0 ms, 156 MB |  | 280.6 ms, 19 MB | 1152.4 ms, 14 MB | 1198.5 ms, 18 MB |
| yaml-to-json | `-o=json -I=0 .` | deps.yaml | 338.2 ms, 156 MB |  | 531.6 ms, 19 MB | 1177.2 ms, 14 MB | 2095.3 ms, 19 MB |
| yaml-one-doc | `.items[] &#124; select(.status.phase != "Running") &#124; .metadata.name` | pods.yaml | 317.9 ms, 170 MB |  | 382.3 ms, 216 MB | 1175.2 ms, 288 MB | 1005.6 ms, 476 MB |

Files: pods.json 153 MB (30,000 pods, indented), pods.min.json the same in 51 MB, events.ndjson 74 MB (400,000 lines), nums.json 19 MB (1,000,000 numbers), deps.yaml 9 MB (5,000 documents), pods.yaml 10 MB (one document).

## Searching for losses (one run each, time/peak memory)

```
walk          limen 3235ms/754M  jq 11187ms/813M  jaq 10225ms/634M  gojq 6878ms/919M 
strings       limen 1116ms/305M  jq 3942ms/572M  jaq 5472ms/616M  gojq 7396ms/1075M 
paths         limen 3123ms/1206M  jq 5443ms/1074M  jaq 2760ms/1022M  gojq 7015ms/1435M 
split-join    limen 210ms/114M  jq 1814ms/526M  jaq 1128ms/614M  gojq 1268ms/407M 
sort          limen 185ms/117M  jq 1368ms/527M  jaq 1059ms/616M  gojq 1292ms/403M 
sort-num      limen 725ms/274M  jq 3626ms/139M  jaq 2855ms/125M  gojq 2154ms/167M 
map-num       limen 322ms/64M  jq 1577ms/111M  jaq 834ms/155M  gojq 1300ms/244M 
del           limen 395ms/198M  jq 1204ms/551M  jaq 983ms/616M  gojq 1542ms/436M 
entries       limen 266ms/131M  jq 1572ms/531M  jaq 1297ms/616M  gojq 1435ms/461M 
with-entries  limen 263ms/127M  jq 1883ms/536M  jaq 1260ms/614M  gojq 1329ms/511M
reduce-count  limen 177ms/112M  jq 1292ms/524M  jaq 854ms/612M  gojq 1161ms/415M
tojson        limen 234ms/112M  jq 2265ms/530M  jaq 1336ms/614M  gojq 1799ms/592M
dates-str     limen 184ms/117M  jq 1233ms/526M  jaq 885ms/616M  gojq 1258ms/399M
build         limen 347ms/175M  jq 574ms/162M  jaq 747ms/211M  gojq 495ms/162M
explode       limen 60ms/14M  jq 281ms/14M  jaq 441ms/15M  gojq 98ms/14M
```

The filters are in hunt.py.

## Later on 2026-12-24, with all of jq's language in

Every test of jq 1.8.1 that suite.py runs passes. All 18 outputs above are still identical to jq's and yq's, and the JSON times are the same within noise.

YAML is now read one document at a time, and edits keep comments and layout (best of 3; yedit and yident best of 2):

```
yaml-startup  limen 2.1ms cpu 2 rss 14M  yq 5.0ms cpu 6 rss 14M  jaq 2.8ms cpu 3 rss 14M  gojq 2.3ms cpu 2 rss 14M
yaml-names    limen 313.5ms cpu 313 rss 26M  yq 953.7ms cpu 1237 rss 18M  jaq 269.4ms cpu 269 rss 19M  gojq 1043.0ms cpu 1115 rss 14M
yaml-image    limen 341.3ms cpu 339 rss 26M  yq 1069.4ms cpu 1420 rss 18M  jaq 278.8ms cpu 278 rss 19M  gojq 1053.3ms cpu 1133 rss 14M
yaml-to-json  limen 402.5ms cpu 397 rss 26M  yq 1977.4ms cpu 2480 rss 19M  jaq 526.8ms cpu 525 rss 19M  gojq 1144.4ms cpu 1230 rss 14M
yaml-one-doc  limen 362.3ms cpu 358 rss 190M  yq 1001.9ms cpu 1460 rss 477M  jaq 383.8ms cpu 383 rss 216M  gojq 1172.2ms cpu 1528 rss 291M
yedit   .spec.replicas = 7 on deps.yaml   limen 558ms/27M  yq 1974ms/18M
yident  .   on deps.yaml                  limen 357ms/41M  yq 1894ms/41M
paths   [paths]|length on pods.min.json   limen 1976ms/1264M  (jaq 2717ms/1022M, jq 4643ms/1074M earlier the same evening)
```

## 2026-12-25: Limen 0.9.20 against jaq 3.2.0

Best of 7 runs (56 for startup), tools taking turns, milliseconds. The limq source is the same in all three columns; "main" is limen-lang b9c9510, with the grants built in.

| case | limq, Limen 0.9.20 | limq, main | limq, Limen 0.9.18 | jaq |
|---|---|---|---|---|
| startup | 1.5 | 1.5 | 1.5 | 2.1 |
| identity-c | 189.1 | 184.3 | 183.3 | 2847.3 |
| pretty | 322.5 | 331.0 | 327.2 | 4158.4 |
| names | 282.1 | 280.0 | 279.0 | 895.1 |
| select | 291.7 | 288.0 | 286.1 | 943.0 |
| restarts | 310.3 | 308.1 | 303.2 | 1130.7 |
| group | 287.9 | 287.1 | 286.8 | 972.8 |
| edit | 413.2 | 415.7 | 409.6 | 2964.7 |
| ndjson-field | 372.1 | 372.2 | 368.6 | 1663.4 |
| ndjson-select | 429.6 | 424.3 | 426.8 | 1956.2 |
| sum | 243.9 | 237.3 | 239.0 | 491.4 |
| loop | 322.4 | 320.5 | 345.3 | 715.9 |
| fib | 54.9 | 54.5 | 54.7 | 165.9 |
| yaml-startup | 1.7 | 1.6 | 1.6 | 2.5 |
| yaml-to-json | 204.7 | 199.6 | 201.9 | 565.2 |

The compiler makes no difference beyond noise. The output is the same as jaq's in every row.

By default limq answers YAML with YAML, and jaq with JSON. Both writing JSON (`-p yaml -o json -c`, the same bytes), Limen 0.9.20, best of 9:

| filter | file | limq | jaq |
|---|---|---|---|
| `.metadata.name` | deps.yaml | 153 | 264 |
| `.spec.template.spec.containers[].image` | deps.yaml | 158 | 276 |
| yaml-one-doc | pods.yaml | 371 | 373 |
| `.spec.replicas = 7` | deps.yaml | 200 | 573 |

Writing YAML, limq takes 162, 166, 386 and 430 ms and jaq 263, 275, 367 and 666; in the last one limq keeps the comments and jaq does not.

The YAML reads were 302 to 313 ms on 2026-12-24, behind jaq. That is the machine and not the program: the very binary of that evening takes 169 ms today, while jaq's time did not change.
