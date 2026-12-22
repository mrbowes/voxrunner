"""Generates firestore.rules. Re-run whenever scoring or level generation in index.html changes.

The caps are the highest score a perfect first-try run could reach after clearing
each level, mirroring build() and award() in index.html.
"""
import math

DIFF = {'easy': dict(n=3, sp=1.9), 'medium': dict(n=4, sp=1.7), 'hard': dict(n=6, sp=1.5)}
DM = {'easy': dict(n=2, hi=3, cap=6), 'medium': dict(n=3, hi=4, cap=7), 'hard': dict(n=3, hi=6, cap=9)}
MAX_LEVEL = 60

def level_max(diff, music, lv):
    if music == 'flap':
        d = DIFF[diff]
        sp = max(1.4, d['sp'] - .05 * (lv - 1))
        n = min(d['n'] + lv - 1, int(21 / sp) + 1)
        per = lambda i: 200 * (1 + .1 * min(i, 5))
    elif music:
        m = DM[diff]
        n = min(6, m['n'] + (lv - 1) // 2)
        notes = min(m['cap'], m['hi'] + (lv - 1) // 3)
        per = lambda i: (notes * 100 + 200) * (1 + .1 * min(i, 5))
    else:
        d = DIFF[diff]
        sp = max(1.15, d['sp'] - .06 * (lv - 1))
        n = min(d['n'] + lv - 1, int(21 / sp) + 1)
        per = lambda i: 200 * (1 + .1 * min(i, 5))
    return sum(math.ceil(per(i)) for i in range(n)) + 500 * lv

caps = {}
for diff in DIFF:
    for music in (True, 'flap'):
        total, row = 0, []
        for lv in range(1, MAX_LEVEL + 1):
            total += level_max(diff, music, lv)
            row.append(total + 100)  # slack for rounding
        caps[f"{diff}-{'music' if music is True else 'flap'}"] = row

body = ',\n        '.join(f"'{k}': {v}" for k, v in caps.items())
rules = f"""rules_version = '2';
service cloud.firestore {{
  match /databases/{{database}}/documents {{

    // (Fast boards reuse the normal caps; keeping the table small stays under Firestore's per-request expression limit.)
    // Highest believable score after clearing level N (index N-1) on each board.
    function caps() {{
      return {{
        {body}
      }};
    }}

    match /boards/{{board}}/scores/{{docId}} {{
      function incoming() {{ return request.resource.data; }}

      // One doc per anonymous user per player name (so family members can share a device).
      function mine() {{ return docId == request.auth.uid || docId == request.auth.uid + '_' + incoming().name.lower(); }}

      function shapeOk() {{
        return incoming().keys().hasOnly(['name', 'score', 'level', 'board', 'ch', 'v', 'ts'])
          && incoming().keys().hasAll(['name', 'score', 'level', 'board', 'ch', 'ts'])
          && (!('v' in incoming()) || incoming().v in ['bass', 'baritone', 'tenor', 'alto', 'mezzo', 'soprano'])
          && incoming().ch is string
          && incoming().ch.matches('^[0-9a-f]{{30}}$')
          && incoming().name is string
          && incoming().name.matches('^[A-Za-z0-9 ._-]{{1,12}}$')
          && incoming().score is int
          && incoming().level is int
          && incoming().board == board
          && incoming().ts == request.time
          && board.matches('^(easy|medium|hard)-(music|flap)(-fast)?$')
          && incoming().level >= 1 && incoming().level <= {MAX_LEVEL}
          && incoming().score >= 1
          && incoming().score <= caps()[board.replace('-fast', '')][incoming().level - 1];
      }}

      allow get: if true;
      allow list: if request.query.limit <= 25;

      // One entry per anonymous user and player name, per board.
      allow create: if request.auth != null && mine() && shapeOk();

      // Scores only go up (or an older entry without a voice may be re-saved once to add it),
      // levels never go down, and at most one write per 15 seconds.
      allow update: if request.auth != null && mine() && shapeOk()
        && (incoming().score > resource.data.score
            || (incoming().score == resource.data.score && !('v' in resource.data) && 'v' in incoming()))
        && incoming().level >= resource.data.level
        && request.time >= resource.data.ts + duration.value(15, 's');

      allow delete: if false;
    }}
  }}
}}
"""
open('firestore.rules', 'w').write(rules)
print('wrote firestore.rules', len(rules), 'bytes')
for k, v in caps.items():
    print(k, 'L1:', v[0], 'L3:', v[2], 'L10:', v[9])
