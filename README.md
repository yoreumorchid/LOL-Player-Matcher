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
