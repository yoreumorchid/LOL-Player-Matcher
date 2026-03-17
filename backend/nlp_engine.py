import json
import os
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class MatchEngine:
    def __init__(self):
        print("初始化NLP引擎核心中...")
        # 加载适合处理中文和网络梗的轻量级多语言大模型
        self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        self.db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data_pipeline/players_db.json'))
        self.players_data = self.load_database()
        print(f"{len(self.players_data)}位选手数据加载完成")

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
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise Exception(f"未找到数据库文件{self.db_path}")
        
    def get_match(self, user_text, play_weight=0.4, person_weight=0.6):
        """
        处理user input返回匹配榜单
        :param user_text: 用户的自然语言描述
        :param play_weight: 游戏风格占总分比重
        :param person_weight: 个人性格占比分比重
        """
        if not self.players_data:
            return {"error": "无数据源"}
        
        if len(user_text.strip()) < 3:
            return [{"id": "too_short", "name": "你也隐身？", "total_score": 0, "hit_tags": [], "analysis": {"playstyle_match": 0, "personality_match": 0, "bonus": 0}, "msg": "能把你匹配给0个人呀"}]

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
                "photo": player.get("photo") or f"/players/{player['id']}.jpg",
                "intro": player.get("intro", ""),
                "total_score": round(total_score, 1),
                "hit_tags": hit_tags,
                "analysis": {
                    "playstyle_match": round(normalized_play, 1),
                    "personality_match": round(normalized_person, 1),
                    "bonus": bonus_score
                }
            })
        
        # Step 3: 按综合匹配度从高到低排序
        results.sort(key=lambda x: x['total_score'], reverse=True)

        # 语义不沾边拦截
        # 如果匹配度最高的第一名连 55 分都不到（说明全是系统给的50分基础分），且没有命中任何梗词
        if results[0]['total_score'] < 68.0 and not results[0]['hit_tags']:
            return [{
                "id": "crab", 
                "name": "诗人", 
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
        "我打游戏喜欢极致的对线压制，不管队友死活，就是要单杀，平时我胜负欲极其强，甚至容易红温。",
        "我不喜欢打架，我就喜欢在线上稳稳地补刀发育，能不拼就不拼，平时生活里我比较内向社恐，是个乖乖女。",
        "我",
        "我爱吃西红柿炒鸡蛋",
        "你吃了吗"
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
        print(f"你的真心肝是 【{top_match['name']}】 (综合契合度: {top_match['total_score']}%)")
        print(f"打法解析: 相似度 {top_match['analysis']['playstyle_match']}%")
        print(f"性格解析: 相似度 {top_match['analysis']['personality_match']}%")
        if len(matches) > 1 and matches[1]['total_score'] > 68.0:
            print(f"\n苦命鸳鸯: ")
            print(f"   - {matches[1]['name']} (契合度 {matches[1]['total_score']}%)")
        if  len(matches) > 2 and matches[2]['total_score'] > 68.0:
            print(f"   - {matches[2]['name']} (契合度 {matches[2]['total_score']}%)")
        


