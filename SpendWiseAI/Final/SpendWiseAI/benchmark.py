"""Reproducible language model baseline on a fixed sample of held-out rows."""
import json, sys, torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL = 'HuggingFaceTB/SmolLM2-135M-Instruct'
torch.set_num_threads(4)
path = sys.argv[1] if len(sys.argv)>1 else MODEL
tok = AutoTokenizer.from_pretrained(path)
llm = AutoModelForCausalLM.from_pretrained(path).float().eval()
rows = json.load(open('sample.json'))
answers = []
with torch.no_grad():
    for row in rows:
        a,b,c = row['history']
        prompt = (f"A YouTube channel's last three posts got {a}, {b}, {c} views, oldest first. "
                  "Predict the next post's views at the same age. Choose the closest number. "
                  + ' '.join(f'{k}) {v}' for k,v in zip('ABCDE',row['options']))
                  + ' Reply with one letter A, B, C, D or E.')
        s = tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True)
        inputs = tok(s,return_tensors='pt',add_special_tokens=False)
        scores = llm(**inputs).logits[0,-1]
        ids = [tok.encode(x,add_special_tokens=False)[0] for x in 'ABCDE']
        ans = row['options'][int(scores[ids].argmax())]
        answers.append(ans)
json.dump(answers,open('guesses.json','w'))
for key,values in [('SmolLM2',answers),('Model',[r['pred'] for r in rows]),('Mean',[sum(r['history'])/3 for r in rows])]:
    print(key,sum(abs(v-r['actual']) for v,r in zip(values,rows))/len(rows))

