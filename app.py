import streamlit as st
import requests
import json
from openai import OpenAI
from dotenv import load_dotenv
import os
HERO_NAMES = {
    1: "antimage", 2: "axe", 3: "bane", 4: "bloodseeker", 5: "crystal_maiden",
    6: "drow_ranger", 7: "earthshaker", 8: "juggernaut", 9: "mirana",
    10: "morphling", 11: "nevermore", 14: "pudge", 16: "sand_king",
    18: "sven", 19: "tiny", 20: "vengeful_spirit", 21: "windrunner",
    22: "zuus", 23: "kunkka", 25: "lina", 26: "lion", 27: "shadow_shaman",
    28: "slardar", 29: "tidehunter", 30: "witch_doctor", 31: "lich",
    32: "riki", 33: "enigma", 34: "tinker", 35: "sniper", 36: "necrolyte",
    37: "warlock", 38: "beastmaster", 39: "queenofpain", 40: "venomancer",
    41: "faceless_void", 42: "skeleton_king", 43: "death_prophet",
    44: "phantom_assassin", 45: "pugna", 46: "templar_assassin",
    47: "viper", 48: "luna", 49: "dragon_knight", 50: "dazzle",
    51: "rattletrap", 52: "leshrac", 53: "furion", 54: "life_stealer",
    55: "dark_seer", 56: "clinkz", 57: "omniknight", 58: "enchantress",
    59: "huskar", 60: "night_stalker", 61: "broodmother", 62: "bounty_hunter",
    63: "weaver", 64: "jakiro", 65: "batrider", 66: "chen", 67: "spectre",
    68: "ancient_apparition", 69: "doom_bringer", 70: "ursa",
    71: "spirit_breaker", 72: "gyrocopter", 73: "alchemist",
    74: "invoker", 75: "silencer", 76: "obsidian_destroyer", 77: "lycan",
    78: "brewmaster", 79: "shadow_demon", 80: "lone_druid",
    81: "chaos_knight", 82: "meepo", 83: "treant", 84: "ogre_magi",
    85: "undying", 86: "rubick", 87: "disruptor", 88: "nyx_assassin",
    89: "naga_siren", 90: "keeper_of_the_light", 91: "wisp",
    92: "visage", 93: "slark", 94: "medusa", 95: "troll_warlord",
    96: "centaur", 97: "magnataur", 98: "shredder", 99: "bristleback",
    100: "tusk", 101: "skywrath_mage", 102: "abaddon", 103: "elder_titan",
    104: "legion_commander", 105: "techies", 106: "ember_spirit",
    107: "earth_spirit", 108: "abyssal_underlord", 109: "terrorblade",
    110: "phoenix", 111: "oracle", 112: "winter_wyvern",
    113: "arc_warden", 114: "monkey_king", 119: "dark_willow",
    120: "pangolier", 121: "grimstroke", 126: "void_spirit",
    128: "snapfire", 129: "mars", 135: "dawnbreaker",
    136: "marci", 137: "primal_beast", 138: "muerta"
}
# 游戏模式对照表
GAME_MODES = {
    1: "全英雄选择",
    2: "队长模式",
    3: "随机征召",
    4: "单一征召",
    5: "全阵营随机",
    16: "队长征召",
    18: "技能征召",
    20: "全英雄死亡随机",
    21: "1v1 中路对单",
    22: "加速模式",
    23: "加速模式",
}
# 加载环境变量
load_dotenv()

# 获取API密钥
api_key = os.getenv("DEEPSEEK_API_KEY")

# 配置AI客户端
client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

# ==================== 数据获取函数 ====================
def get_match_data(match_id):
    """从OpenDota API获取比赛数据"""
    url = f"https://api.opendota.com/api/matches/{match_id}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"获取比赛数据失败: {e}")
        return None

def analyze_laning_phase(match_data, player_hero=None):
    """分析对线期的补刀数据（基于全场数据+每分钟效率评级）"""
    if not match_data or 'players' not in match_data:
        return None
    
    duration_min = match_data.get('duration', 0) // 60
    if duration_min == 0:
        duration_min = 1  # 防止除以0
    
    players_data = []
    
    for player in match_data['players']:
        # 使用整场比赛的补刀数据
        last_hits = player.get('last_hits', 0)
        denies = player.get('denies', 0)
        total_cs = last_hits + denies
        
        # 根据每分钟补刀效率评级
        per_min_cs = total_cs / duration_min
        
        if per_min_cs < 5:
            cs_level = "差"
            level_emoji = "🔴"
        elif per_min_cs < 9:
            cs_level = "良好"
            level_emoji = "🟡"
        else:
            cs_level = "优秀"
            level_emoji = "🟢"
        
        # 通过hero_id获取英雄名
        hero_id = player.get('hero_id', 0)
        hero_name = HERO_NAMES.get(hero_id, f"Hero_{hero_id}")
        
        player_info = {
            'hero': hero_name,
            'hero_id': hero_id,
            'player_name': player.get('personaname') or 'Unknown',
            'player_slot': player.get('player_slot', 0),
            'is_radiant': player.get('player_slot', 0) < 128,
            'last_hits': last_hits,
            'denies': denies,
            'total_cs': total_cs,
            'per_min_cs': round(per_min_cs, 1),
            'duration_min': duration_min,
            'cs_level': cs_level,
            'level_emoji': level_emoji,
            'kills': player.get('kills', 0),
            'deaths': player.get('deaths', 0),
            'assists': player.get('assists', 0),
            'gold_per_min': player.get('gold_per_min', 0),
            'xp_per_min': player.get('xp_per_min', 0)
        }
        players_data.append(player_info)
    
    if player_hero:
        for p in players_data:
            if player_hero.lower() == p['hero'].lower() or player_hero.lower() in p['hero'].lower():
                return p
        return None
    
    return players_data
# ==================== AI建议生成 ====================
def generate_ai_advice(player_data):
    """调用大模型生成个性化建议"""
    
    # 构建提示词
    prompt = f"""
作为一个Dota2专家教练，请根据以下玩家的补刀数据给出专业建议：

玩家英雄：{player_data['hero']}
比赛时长：{player_data['duration_min']}分钟

补刀数据：
- 正补：{player_data['last_hits']}
- 反补：{player_data['denies']}
- 总补刀：{player_data['total_cs']}
- 每分钟补刀：{player_data['per_min_cs']} CS/min
补刀评级：{player_data['cs_level']}

其他数据：
- KDA：{player_data['kills']}/{player_data['deaths']}/{player_data['assists']}
- GPM：{player_data['gold_per_min']}
- XPM：{player_data['xp_per_min']}

请给出：
1. 对补刀表现的具体评价（1-2句话）
2. 针对这个英雄的改进建议（2-3条实用技巧）
3. 推荐的对线练习方法（1个具体建议）

要求：建议要具体、可操作，语气友好鼓励。
"""
    
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",  # DeepSeek的模型
            messages=[
                {"role": "system", "content": "你是一个专业的Dota2教练，擅长分析对线期表现并给出实用建议。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=20000
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"AI建议生成失败: {e}")
        return "暂时无法生成AI建议，请稍后再试。"

# ==================== UI界面 ====================
def main():
    st.title("🎮 Dota2 AI补刀分析Agent")
    st.markdown("---")
    
    # 说明区域
    with st.expander("📖 使用说明", expanded=False):
        st.write("""
        1. 在Dota2客户端查看你的比赛ID
        2. 输入比赛ID和你使用的英雄名称（英文）
        3. AI将分析你前5分钟的补刀表现并给出建议
        
        **注意**：比赛需要是公开比赛数据
        """)
    
    # 输入区域
    col1, col2 = st.columns([2, 1])
    with col1:
        match_id = st.text_input(
            "比赛ID",
            placeholder="请输入Dota2比赛ID，例如：6969506213",
            help="在Dota2客户端-观战-我的比赛中可以找到"
        )
    with col2:
        hero_name = st.text_input(
            "你的英雄（英文名）",
            placeholder="例如：anti-mage",
            help="输入英雄的英文名称"
        )
    
    # 分析按钮
    if st.button("🔍 开始分析", type="primary", use_container_width=True):
        if not match_id:
            st.warning("请输入比赛ID")
            return
        
        if not hero_name:
            st.warning("请输入你的英雄名称")
            return
        
        # 显示加载状态
        with st.spinner("正在获取比赛数据..."):
            match_data = get_match_data(match_id)
        
        if not match_data:
            st.error("无法获取比赛数据，请检查比赛ID是否正确")
            return
        # ====== 调试代码 ======
        with st.expander("🔍 调试：查看原始数据", expanded=False):
            if 'players' in match_data:
                player = match_data['players'][0]  # 第一个玩家
                st.write("### benchmarks字段：")
                st.json(player.get('benchmarks', {}))
                st.write("### lh_t字段：")
                st.json(player.get('benchmarks', {}).get('lh_t', '无'))
                st.write("### dn_t字段：")
                st.json(player.get('benchmarks', {}).get('dn_t', '无'))
                st.write("### 第一个玩家完整数据：")
                st.json(player)
            else:
                st.json(match_data)
        # ====== 调试结束 ======
        # 显示比赛基本信息
        st.markdown("---")
        st.subheader("📊 比赛信息")
        col1, col2, col3 = st.columns(3)
        with col1:
            game_mode = match_data.get('game_mode', 'N/A')
            mode_display = GAME_MODES.get(game_mode, f"模式{game_mode}")
            st.metric("比赛模式", mode_display)
        with col2:
            duration_min = match_data.get('duration', 0) // 60
            st.metric("比赛时长", f"{duration_min}分钟")
        with col3:
            radiant_win = "天辉" if match_data.get('radiant_win') else "夜魇"
            st.metric("获胜方", radiant_win)
        
        # 分析玩家数据
        with st.spinner("正在分析你的补刀数据..."):
            player_data = analyze_laning_phase(match_data, hero_name)
        
        if not player_data:
            # 显示所有可用英雄名供参考
            all_players = analyze_laning_phase(match_data, None)
            if all_players:
                hero_list = [p['hero'] for p in all_players]
                st.error(f"未找到使用 '{hero_name}' 的玩家")
                st.info(f"本场比赛的英雄有：{', '.join(hero_list)}")
                st.info("请从上面列表中选择准确的英雄名（复制粘贴）")
            else:
                st.error("无法解析比赛数据")
            return
        
        # 显示补刀数据
        st.markdown("---")
        st.subheader("🎯 你的补刀数据")
            
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
                st.metric("正补", player_data['last_hits'])
        with col2:
                st.metric("反补", player_data['denies'])
        with col3:
                st.metric("总补刀", player_data['total_cs'])
        with col4:
                st.metric("CS/min", player_data['per_min_cs'])
        with col5:
                st.metric("评级", f"{player_data['level_emoji']} {player_data['cs_level']}")
        
        # 生成AI建议
        st.markdown("---")
        st.subheader("🤖 AI教练建议")
        
        with st.spinner("AI教练正在分析你的表现..."):
            ai_advice = generate_ai_advice(player_data)
        
        st.markdown(ai_advice)
        
        # 额外数据展示
        with st.expander("📈 详细数据"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("KDA", f"{player_data['kills']}/{player_data['deaths']}/{player_data['assists']}")
            with col2:
                st.metric("GPM", player_data['gold_per_min'])
            with col3:
                st.metric("XPM", player_data['xp_per_min'])

if __name__ == "__main__":
    main()