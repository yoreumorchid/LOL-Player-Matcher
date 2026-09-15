# 心肝匹配器 (LOL Pro-gamer Matcher)

一个基于NLP&LLM的lol选手心肝匹配器，输入你的描述，输出最适合你的心肝选手<br>
大部分是还活跃于赛场的*冷藏库*和*捞批捞*选手捏，纯小孩子不懂事做着玩的^^<br>
致歉一切Orz，部分选手照片是选的个人认为比较~~帅气~~的时期！

## Features
- Natural language input
- Semantic similarity&keyword bonus
- LLM score fusion
- Card-style frontend display

## Tech Stack
- Frontend：`Vue 3` + `Vite` + `Tailwind`
- Backend：`FastAPI` + `SentenceTransformer`
- LLM：Deepseek

## Get Started

### Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Environment Variables
```bash
DEEPSEEK_API_KEY=your_key
DEEPSEEK_API_URL=https://api.deepseek.com/v1/chat/completions
```

### Data
- Player data: `players_db.json`
- But this file is not tracked in Git^^

### Update
哎又翻到這個。。看最後一個commit是3月18日，先鋒賽決賽前夕，4天后你們五個人在先鋒賽捧起俱樂部第一個也是獨屬於bxkvo的第一個國際賽冠軍。聖保羅的金雨太耀眼了，金雨下的你們也意氣風發，輝煌理所當然地延續到第二賽段，看你們高歌猛進的樣子，我好得意呀，真心覺得好像沒有什麽東西能你們阻止五個人走那條十幾年都沒有隊伍做得到的黃金之路，甚至到MSI決賽面對韓華生命時我都依舊這麽認爲。
怎麽能打那麽好呢，MSI期間碰到强隊根本沒有擔心過的，因爲知道你們會和砍瓜切菜一樣再利落不過地拿下，所有人都等著你們再次創造歷史，可現實并非一直盡如人意。説真的，你們那天打得到底如何我已經想不起來了，只有被3：2后看著所有人都在慶祝對手的勝利時那種苦澀而又憤怒的心情還記憶猶新。但輸掉的話，總歸打得很差就是了。賽後緊接著是鋪天蓋地的清算，那叫一個鑼鼓喧天、鞭炮齊鳴，問蒼天、問陳澤彬、問梁大仁，誰盡力誰犯罪，誰的打法不團隊？EWC又丟人丟個大的，好想知道你們到底在巴黎經歷了什麽？你們的巴黎往事又有多刻骨銘心？哥幾個灰溜溜地結束了自己的國際賽旅程，再然後就是宮鬥，輪換，文波單殺文波，聖槍加入BLG，那個時候我真的覺得bxkvo不復存在了，一時行差踏錯而已，怎會落得個如今這般分崩離析？
好吧，太陽升起就把EWC和MSI都忘掉，帶著高挺的鼻梁同著不再凹陷的鼻基底，可能還打了個幾十針司美？世一上帶著不斷刷屏的兩個數字華麗回歸第三賽段季後賽首發。我也真的很佩服這個隊伍差到驚人的記憶力，繼續嬉皮笑臉，繼續死性不改，BLG向衆神祈禱，回應他們的不知道是去年一號種子十六强還是今年MSI的自己，又或者説這兩個隊伍沒有任何本質上的變化，銀龍杯就這樣拱手讓人，一共四盤，我在輕軌上看在出租車上看在人行道上看，水晶爆炸的時候我在空蕩蕩的大街上發出慘叫，BLG，你們踐踏我感情的第一天，我爲什麽不反抗呢？我看我也是挺樂在其中啊？
坦白講，vibe這個匹配器的時候我對BLG甚至英雄聯盟這個游戲都不甚瞭解，關鍵詞都是從百科上找的，這時候再看心境已是截然不同了。半年過去，我在批碧的輸輸贏贏起起伏伏中也迎來人生許多新節點，許多很艱難的時刻確實是靠著看哥幾個裝瘋賣傻度過的，所以也無所謂吧唉，恨你們恨得咬牙切齒的時候有，看著你們拿到冠軍抱在一起忍不住流淚的時刻也有，失敗本就貫穿人生始終不是嗎，做什麽、怎麽打，無論如何也都是你們自己的選擇對吧。所以我還是想祝福你們，祝你們可以享受每場比賽，祝你們玩得開心，祝你們健康，幸福，然後戰無不勝。
