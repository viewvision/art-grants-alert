import sys,json; sys.path.insert(0,'.')
from chatgen import Gen
g=Gen('x'); g.ui_comp('ep15_UI_곧땅사실분','곧 땅 사실분')
json.dump(g.ops,open('ui2_ops.json','w'),ensure_ascii=False,separators=(',',':')); print(len(g.ops))
