# Four exposed PB1 banks

Within each pair, slash-separated values follow the printed member order. Ordinary columns count masks with any exact lane. Privileged counts masks for which all four blank choices recover in both orders. Each member has eight resolving masks. Double/triple counts are exact in both orders out of ten distinguishing subsets. The paired differences show privileged-only and ordinary-only masks.

|Bank|Members|A singleton class|Double/triple|Retained|Restart|Privileged|Priv-only / reverse vs retained (by member)|Priv-only / reverse vs restart (by member)|Joint interpretation|
|---|---|---|---|---|---|---|---|---|---|
|1|0/7|defect|10/1|8/0|8/0|8/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|1|1/5|defect|10/2|8/0|8/0|8/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|1|2/13|defect|4/1|0/0|0/0|0/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|1|3/8|defect|2/4|2/0|2/0|0/0|0/2, 0/0|0/2, 0/0|distinguishing write defect|
|1|4/9|defect|10/1|8/0|8/0|8/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|1|6/15|defect|2/4|1/3|1/3|0/3|0/1, 0/0|0/1, 0/0|distinguishing write defect|
|1|10/11|defect|10/1|8/0|8/0|8/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|1|12/14|defect|2/4|1/2|0/2|0/2|0/1, 0/0|0/0, 0/0|distinguishing write defect|
|2|0/15|robust|5/10|2/8|5/8|1/8|1/2, 0/0|0/4, 0/0|robust singleton, mixed|
|2|1/6|defect|1/1|0/0|0/0|0/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|2|2/7|robust|5/10|0/8|4/8|0/8|0/0, 0/0|0/4, 0/0|robust singleton, mixed|
|2|3/14|defect|0/4|0/2|0/2|0/2|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|2|4/8|defect|4/1|2/0|2/0|2/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|2|5/13|robust|7/10|5/8|6/8|3/8|0/2, 0/0|0/3, 0/0|robust singleton, mixed|
|2|9/12|defect|4/4|3/3|3/3|3/3|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|2|10/11|defect|4/10|1/8|2/8|2/8|1/0, 0/0|0/0, 0/0|distinguishing write defect|
|3|0/7|defect|4/1|2/0|2/0|2/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|3|1/9|defect|1/1|0/0|0/0|0/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|3|2/15|defect|1/5|0/5|0/7|0/3|0/0, 0/2|0/0, 0/4|distinguishing write defect|
|3|3/13|defect|4/4|2/2|2/2|2/2|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|3|4/8|defect|4/2|2/0|2/1|2/0|0/0, 0/0|0/0, 0/1|distinguishing write defect|
|3|5/10|defect|1/1|0/0|0/0|0/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|3|6/12|defect|1/7|0/6|0/5|0/4|0/0, 0/2|0/0, 0/1|distinguishing write defect|
|3|11/14|defect|4/4|1/4|1/4|1/4|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|4|0/4|defect|0/1|0/0|0/0|0/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|4|1/2|defect|1/1|0/0|0/0|0/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|4|3/9|defect|10/0|8/0|8/0|8/0|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|4|5/10|defect|2/4|3/2|2/2|0/2|0/3, 0/0|0/2, 0/0|distinguishing write defect|
|4|6/12|robust|7/10|4/8|6/8|2/8|0/2, 0/0|0/4, 0/0|robust singleton, mixed|
|4|7/8|defect|0/4|0/3|0/3|0/3|0/0, 0/0|0/0, 0/0|distinguishing write defect|
|4|11/15|defect|10/3|8/0|8/1|8/0|0/0, 0/0|0/0, 0/1|distinguishing write defect|
|4|13/14|defect|9/4|7/2|7/2|8/2|1/0, 0/0|1/0, 0/0|distinguishing write defect|

## Access by bank

|Bank|Retained /128|Restart /128|Privileged /128|Privileged-only vs retained / restart|Ordinary-only retained / restart|
|---|---|---|---|---|---|
|1|41|40|37|0/0|4/3|
|2|50|59|48|2/0|4/11|
|3|24|26|20|0/0|4/6|
|4|45|47|41|1/1|5/7|

## Clamped erasure outcomes across four banks

Each order has its own denominator. Unresolved counts are groups. Stable counts are unchanged second sweeps. Unsupported counts are exact compatible singleton commitments on ambiguous evidence. Ascending is order 0.

|Type|Erased|Compatible|Order|N|Target|Twin|Neither|Incomplete|Unresolved|Stable|Unsupported|Incompatible full (ambiguous)|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|distinguishing|1|1|0|256|186|0|70|0|0|256|0|0|
|distinguishing|1|1|1|256|186|0|70|0|0|256|0|0|
|distinguishing|2|1|0|384|191|0|193|6|7|364|0|0|
|distinguishing|2|1|1|384|189|0|195|3|4|338|0|0|
|distinguishing|3|1|0|256|81|0|175|6|8|213|0|0|
|distinguishing|3|1|1|256|75|0|181|3|5|193|0|0|
|distinguishing|4|2|0|64|11|11|42|0|0|42|22|42|
|distinguishing|4|2|1|64|11|11|42|0|0|40|22|42|
|shared|1|1|0|256|256|0|0|0|0|256|0|0|
|shared|1|1|1|256|256|0|0|0|0|256|0|0|
|shared|2|1|0|384|384|0|0|0|0|384|0|0|
|shared|2|1|1|384|384|0|0|0|0|384|0|0|
|shared|3|1|0|256|256|0|0|0|0|255|0|0|
|shared|3|1|1|256|256|0|0|0|0|256|0|0|
|shared|4|1|0|64|64|0|0|0|0|63|0|0|
|shared|4|1|1|64|64|0|0|0|0|64|0|0|

## Pair counts

{'distinguishing write defect': 28, 'robust singleton, mixed': 4}
