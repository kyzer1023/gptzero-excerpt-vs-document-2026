import json
from common import *
d=json.load(open('cache/hnet_sel.json')); sel,used=fill_quota(d['selected'],108000)
rows=[dict(source_id=x['source_id'],title=x['book'] or "(H-Net review)",author=x['reviewer'],year=x['year'],url=x['url'],domain="academic_book_review",proof_url=x['url'],
    fetched_at=now(),notes=f"{x['network']} ({x['month']}, {x['year']}); exp2 sha256('exp2-hnet-'+id) rank {x['rank']}",
    word_count_method="H-Net review paragraphs after byline up to notes/footer; omit note markers; whitespace split") for x in sel]
write_manifest('../expansion2_parts/expansion2_academic_book_review.csv',rows)
print(len(sel),sum(x['words'] for x in sel),used, sum(1 for x in sel if not x['book']))
import collections; print(collections.Counter(x['year'] for x in sel))
