import json
import os
import numpy as np
import requests
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# 基于现有的SentenceTransformer（NLP）和关键词加分逻辑，增加LLM评分并融合成最终分数
# 最终分数 = W(nlp) * nlp_score + W(llm) * llm_score
# LLM更多用在语义理解/梗匹配/口语模糊表达，补足现有向量模型的短板
# 只对Top-N名选手调用LLM，对相同的user_text生成LLM分数做短期缓存；
# LLM调用失败时，直接返回final_score = nlp_score
class MatchEngine:
    def __init__(self):
        print("初始化NLP引擎核心中...")
        # 加载适合处理中文和网络梗的轻量级多语言大模型
        self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        self.db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data_pipeline/players_db.json'))
        self.players_data = self.load_database()
        print(f"{len(self.players_data)}位选手数据加载完成")

        # LLM配置 (为了符合中文互联网语境，使用Deepseek)
        self.llm_enabled = True
        self.llm_top_n = 10
        self.llm_weight = 0.7 # nlp_weight = 0.3
        self.llm_api_key = os.getenv("DEEPSEEK_API_KEY", "")
        self.llm_api_url = os.getenv("DEEPSEEK_API_URL", "https://api.deepseek.com/v1/chat/completions")

        # 顶编译向量索引
        print("在高维坐标系构建选手标签中...")
        for player in self.players_data:
            # 将打法和性格文本提前编码并缓存
            player['play_vector'] = self.model.encode([player['playstyle']])[0]
            player['person_vector'] = self.model.encode([player['personality']])[0]
        print("向量索引构建完成\n")

    def load_database(self):
        # 读取持久化JSON数据源
        try:
            with open(self.db_path, 'r', encoding='utf-8-sig') as f:
                return json.load(f)
        except FileNotFoundError:
            raise Exception(f"未找到数据库文件{self.db_path}")
        
    def llm_score(self, user_text, player):
        """
        Deepseek评分：输出0-100，失败返回None
        """
        if not self.llm_api_key:
            return None
        
        prompt = {
            "user_text": user_text,
            "player": {
                "name": player["name"],
                "playstyle_tags": [t.strip() for t in player["playstyle"].split(",")],
                "personality_tags": [t.strip() for t in player["personality"].split(",")]
            }
        }

        try:
            print("LLM CALLED")
            resp = requests.post(
                self.llm_api_url,
                headers={"Authorization": f"Bearer {self.llm_api_key}"},
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是对英雄联盟职业联赛LPL，LCK里的选手有详细了解，熟知微博/贴吧/虎扑语料的评分器。现在你要负责为“用户文本 vs 选手”给出匹配度(0-100)。要求是1. 只有当文本包含明确的选手指向（选手名/队伍/经典梗/广泛公认的标志性事件）时，才允许分数 > 40。2. 如果是情绪/个人游戏体验，按照选手的personality标签里的性格和playstyle标签里的位置对照分析；如果只是无意义重复（如“啊啊啊”），必须给 0-5。3. 仅出现英雄名、位置名、或通用游戏体验不能视为强证据，除非该英雄是该选手唯一且公认的标志性梗；4. 否则分数必须在 0-20。必须在 reason 里指出 1-3 条证据（标签或梗或语义指向）。不允许凭空编造匹配理由。只输出JSON: {\"score\": number, \"reason\": \"...\"}"
                        },
                        {
                            "role": "user",
                            "content": json.dumps(prompt, ensure_ascii=False)
                        }
                    ],
                    "temperature": 0.3
                },
                timeout=10
            )
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            score = float(parsed["score"])
            reason = parsed.get("reason", "")
            print(f"LLM SCORE: {score} | REASON: {reason}")
            return max(0, min(100, score))
        except Exception:
            return None
        


    def get_match(self, user_text, play_weight=0.4, person_weight=0.6):
        """
        处理user input返回匹配榜单
        :param user_text: 用户的自然语言描述
        :param play_weight: 游戏风格占总分比重
        :param person_weight: 个人性格占比分比重
        """
        if not self.players_data:
            return {"error": "无数据源"}
        
        if len(user_text.strip()) < 3 or len(set(user_text)) <= 2:
            return [{"id": "anon", "name": "诗人？", "total_score": 0, "hit_tags": [], "analysis": {"playstyle_match": 0, "personality_match": 0, "bonus": 0}, "msg": "能把你匹配给0个人呀"}]

        print(f"解析用户输入：【{user_text}】")
        
        # Step 1: 将用户输入的自然语言转换为向量
        user_vector = self.model.encode([user_text])[0]
        results = []

        # Step 2: 遍历选手数据库进行比对
        for player in self.players_data:
            # 基础语义计算
            # 计算余弦相似度并展平为浮点数
            play_score = float(cosine_similarity([user_vector], [player['play_vector']])[0][0])
            person_score = float(cosine_similarity([user_vector], [player['person_vector']])[0][0])

            # 由于可能出现负相关（方向完全相反），将基准分拉平到0-100区间，使前端展示更友好
            # Formula: (score + 1) / 2 * 100
            normalized_play = (play_score + 1) / 2 * 100
            normalized_person = (person_score + 1) / 2 * 100

            # Keyword Hit Bonus
            all_tags = [t.strip() for t in player['playstyle'].split(',')] + \
            [t.strip() for t in player['personality'].split(',')]

            bonus_score = 0
            hit_tags = []
            for tag in all_tags:
                if len(tag) >= 2 and tag in user_text:
                    bonus_score += 15
                    hit_tags.append(tag)
                elif len(tag) > 3 and tag[:4] in user_text:
                    bonus_score += 10
                    hit_tags.append(tag[:4])
            
            base_score = (normalized_play * play_weight) + (normalized_person * person_weight)
            total_score = base_score + bonus_score
            # 防止分数溢出
            total_score = min(total_score, 99.9)

            results.append({
                "id": player['id'],
                "name": player['name'],
                "photo": player.get("photo") or f"/players/{player['id']}.png",
                "total_score": round(total_score, 1),
                "final_score": round(total_score, 1),
                "hit_tags": hit_tags,
                "analysis": {
                    "playstyle_match": round(normalized_play, 1),
                    "personality_match": round(normalized_person, 1),
                    "bonus": bonus_score
                }
            })
        
        # Step 3: 按综合匹配度从高到低排序
        results.sort(key=lambda x: x['total_score'], reverse=True)

        # LLM评分融合
        if self.llm_enabled:
            top_candidates = results[:self.llm_top_n]
            for item in top_candidates:
                player = next(p for p in self.players_data if p["id"] == item["id"])
                llm_score = self.llm_score(user_text, player)
                if llm_score is not None:
                    nlp_score = item["total_score"]
                    final_score = (1 - self.llm_weight) * nlp_score + self.llm_weight * llm_score
                    item["llm_score"] = round(llm_score, 1)
                    item["final_score"] = round(final_score, 1)
                else:
                    item["final_score"] = item["total_score"]

            results.sort(key=lambda x: x.get("final_score", x["total_score"]), reverse=True)

        # 语义不沾边拦截
        # 如果匹配度最高的第一名连 70 分都不到（说明全是基础分），且没有命中任何梗词
        top_score = results[0].get("final_score", results[0]["total_score"])
        if top_score < 70.0 and not results[0]['hit_tags']:
            return [{
                "id": "anon", 
                "name": "诗人?", 
                "total_score": results[0]['total_score'], 
                "hit_tags": [], 
                "analysis": {"playstyle_match": 0, "personality_match": 0, "bonus": 0}, 
                "msg": "场上有人类吗？"
            }]
        return results
    
    # 本地测试
if __name__ == "__main__":
    engine = MatchEngine()
    test_cases = [
        "nmd，玩牛魔青钢影，做完看完比赛开了一把选个卡莎，队友tm直接锁个卡密尔，老子下路一打二被干爆了"
        
    ]

    for i, text in enumerate(test_cases, 1):
        print(f"\n" + "="*50)
        print(f"运行test cases{i}")

        matches = engine.get_match(text)
        top_match = matches[0]

        if top_match.get('msg'):
            print(f"你心肝是？【{top_match['name']}】")
            print(f"我只能说【{top_match['msg']}】")
            continue

        print("-" * 50)
        print(f"你的真心肝是 【{top_match['name']}】 (综合契合度: {top_match['final_score']}%)")
        print(f"打法解析: 相似度 {top_match['analysis']['playstyle_match']}%")
        print(f"性格解析: 相似度 {top_match['analysis']['personality_match']}%")
        if len(matches) > 1 and matches[1]['final_score'] > 70.0:
            print(f"\n备用心肝: ")
            print(f"   - {matches[1]['name']} (契合度 {matches[1]['final_score']}%)")
        if  len(matches) > 2 and matches[2]['total_score'] > 70.0:
            print(f"   - {matches[2]['name']} (契合度 {matches[2]['final_score']}%)")
        


