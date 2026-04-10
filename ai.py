import torch
import torch.nn as nn
from collections import defaultdict
import random
import re
import json
import os
import time
from datetime import datetime

class Net(nn.Module):
    def __init__(self vs es=64 hs=128):
        super().__init__()
        self.e = nn.Embedding(vs es)
        self.l = nn.LSTM(es hs batch_first=True)
        self.f = nn.Linear(hs vs)
    def forward(self x):
        x = self.e(x)
        x _ = self.l(x)
        return self.f(x)

class K:
    def __init__(self):
        self.w2i = {"<PAD>":0 "<UNK>":1 "<START>":2 "<END>":3}
        self.i2w = {0:"<PAD>" 1:"<UNK>" 2:"<START>" 3:"<END>"}
        self.wc = defaultdict(int)
        self.msgs = []
        self.m = None
        self.dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.ml = 15
        self.load()
        
    def add(self w):
        if w not in self.w2i:
            self.w2i[w] = len(self.w2i)
            self.i2w[self.w2i[w]] = w
            
    def tok(self t):
        t = t.lower()
        return [w for w in re.findall(r'\b\w+\b|[^\w\s]' t) if w.strip()]
    
    def to_t(self t):
        w = self.tok(t)[:self.ml]
        i = [self.w2i["<START>"]] + [self.w2i.get(x self.w2i["<UNK>"]) for x in w] + [self.w2i["<END>"]]
        return torch.tensor(i dtype=torch.long device=self.dev)
    
    def learn(self uid uname t):
        if len(t.strip()) < 2: return
        for w in self.tok(t):
            self.wc[w] += 1
            if self.wc[w] >= 2: self.add(w)
        self.msgs.append({"uid":uid "uname":uname "t":t "ts":datetime.now().isoformat()})
        if len(self.msgs) > 1000: self.msgs = self.msgs[-500:]
        if len(self.msgs) % 30 == 0 and len(self.msgs) > 0: self.train()
        self.save()
    
    def train(self):
        if len(self.msgs) < 20: return
        print("🔄 Обучение...")
        seqs = []
        for m in self.msgs[-300:]:
            t = self.to_t(m["t"])
            if len(t) > 2: seqs.append(t)
        if len(seqs) < 10: return
        ml = max(len(s) for s in seqs)
        pad = []
        for s in seqs:
            if len(s) < ml:
                p = torch.full((ml - len(s)) self.w2i["<PAD>"] device=self.dev)
                pad.append(torch.cat([s p]))
            else: pad.append(s[:ml])
        if self.m is None or self.m.f.out_features != len(self.w2i):
            self.m = Net(len(self.w2i)).to(self.dev)
        crit = nn.CrossEntropyLoss(ignore_index=self.w2i["<PAD>"])
        opt = torch.optim.Adam(self.m.parameters() lr=0.01)
        self.m.train()
        for e in range(5):
            loss = 0
            for s in pad:
                inp = s[:-1].unsqueeze(0)
                tgt = s[1:].unsqueeze(0)
                opt.zero_grad()
                out = self.m(inp)
                l = crit(out.view(-1 len(self.w2i)) tgt.view(-1))
                l.backward()
                opt.step()
                loss += l.item()
            if e % 2 == 0: print(f"  Эпоха{e+1}/5 Потери:{loss/len(pad):.4f}")
        print("✅ Готово")
    
    def gen(self p=""):
        if self.m is None or len(self.w2i) < 8:
            return random.choice(["🍊 Мандаринка учится..." "Каринка ещё маленькая 🥺" "Пиши ещё я запоминаю" "🍊 Скоро научусь"])
        self.m.eval()
        inp = torch.tensor([[self.w2i["<START>"]]] device=self.dev)
        gen = [self.w2i["<START>"]]
        with torch.no_grad():
            for _ in range(self.ml):
                out = self.m(inp)
                log = out[0 -1 :] / 0.9
                p = torch.softmax(log dim=-1)
                p[self.w2i["<UNK>"]] = 0
                nt = torch.multinomial(p 1).item()
                if nt == self.w2i["<END>"]: break
                gen.append(nt)
                inp = torch.cat([inp torch.tensor([[nt]] device=self.dev)] dim=1)
        w = []
        for i in gen[1:]:
            if i not in [0 1 2 3]:
                word = self.i2w.get(i "")
                if word: w.append(word)
        if not w: return "🍊"
        r = " ".join(w)
        if random.random() > 0.8: r += " 🍊"
        return r.capitalize()
    
    def save(self):
        try:
            with open("k_vocab.json" "w" encoding="utf-8") as f:
                json.dump({"w2i":self.w2i "wc":dict(self.wc)} f ensure_ascii=False)
            if self.m: torch.save(self.m.state_dict() "k_model.pt")
        except: pass
    
    def load(self):
        try:
            if os.path.exists("k_vocab.json"):
                with open("k_vocab.json" "r" encoding="utf-8") as f:
                    d = json.load(f)
                    self.w2i = d["w2i"]
                    self.i2w = {int(k):v for k v in self.w2i.items()}
                    self.wc = defaultdict(int d.get("wc" {}))
                print(f"📚 Загружено {len(self.w2i)} слов")
            if os.path.exists("k_model.pt") and len(self.w2i) > 4:
                self.m = Net(len(self.w2i)).to(self.dev)
                self.m.load_state_dict(torch.load("k_model.pt" map_location=self.dev))
                print("🧠 Модель загружена")
        except: pass

k = K()
print(f"🍊 КАРИНКА ГОТОВА | Словарь:{len(k.w2i)}")

while True:
    try:
        if os.path.exists("cmd.txt"):
            with open("cmd.txt" "r" encoding="utf-8") as f:
                cmd = f.read().strip()
            if cmd.startswith("LEARN:"):
                parts = cmd[6:].split("|" 2)
                if len(parts) == 3:
                    k.learn(parts[0] parts[1] parts[2])
                    with open("resp.txt" "w" encoding="utf-8") as f: f.write("ОК")
            elif cmd.startswith("ASK:"):
                q = cmd[4:] if len(cmd) > 4 else ""
                r = k.gen(q)
                with open("resp.txt" "w" encoding="utf-8") as f: f.write(r)
            elif cmd == "STATS":
                with open("resp.txt" "w" encoding="utf-8") as f:
                    f.write(f"слов:{len(k.w2i)}|сообщений:{len(k.msgs)}")
            os.remove("cmd.txt")
        time.sleep(0.1)
    except: pass
