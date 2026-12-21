# manual timing fixes for words Scribe split differently (B. Bot -> BeBot; "57 to 5" -> 50, 75)
import json
d=json.load(open('ly/06.json'))
fix={'BeBot!':(21.18,21.88),"BeBot's":(87.06,87.64)}
cnt={'first':[(34.18,34.6),(34.7,35.62)],'second':[(81.72,82.1),(82.2,83.16)]}
seen=0
for l in d['lines']:
    for w in l['words']:
        if w['w'] in fix: w['start'],w['end']=fix[w['w']]; w.pop('interp',None)
    if l['text'].startswith('Charging up'):
        key='first' if seen==0 else 'second'; seen+=1
        for w,(s,e) in zip([w for w in l['words'] if w['w'] in ('50,','75,')],cnt[key]): w['start'],w['end']=s,e; w.pop('interp',None)
    l['start']=l['words'][0]['start']; l['end']=max(w['end'] for w in l['words'])
json.dump(d,open('ly/06.json','w'),indent=1)
