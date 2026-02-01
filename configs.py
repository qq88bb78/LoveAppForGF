# -*- coding: utf-8 -*-
from kivy.metrics import dp

# 手机适配配置（恢复原适配，布局更紧凑）
PHONE_ADAPT = {
    "max_width": dp(380),
    "option_width": 0.9,
    "ctrl_btn_width": 0.45,
    "padding": dp(10),
    "spacing": dp(8)
}

# 图片轮播间隔（恢复原轮播速度，3秒切换）
SLIDE_INTERVAL = 3

# 【恢复你满意的情书动画配置】完全还原之前的效果
LOVE_LETTER_CONFIG = {
    "line_height": dp(32),       # 原行高，文字间距舒适
    "show_speed": 1.6,           # 原滚动速度，节奏刚好
    "center_alpha": 1.0,         # 原中间行完全清晰
    "side_alpha": 0.25,          # 原边缘行透明度
    "move_step": dp(14),         # 原上飘步长，丝滑不突兀
    "anim_duration": 0.9        # 原渐显动画时长
}

# 字体路径（恢复原字体，确保情书/文字样式一致）
FONT_PATH = "materials/fonts/SimHei.ttf"

# 答题配置（保留你的专属题目和情书，无修改）
LOVE_CONFIG = [
    {
        "question": "我们是怎么认识的",
        "options": {"A": "小红书发帖", "B": "抖音骚扰", "C": "孔雀开屏"},
        "answer": "A",
        "song_path": "materials/music/有点甜.wav",
        "q_num": "q1",
        "love_letter": ["第一次在小红书看到你，", "就觉得这个女孩好特别，", "忍不住想靠近，", "原来这就是一见钟情的开始～"]
    },
    {
        "question": "我们是什么时候第一次线下见面的",
        "options": {"A": "国庆节", "B": "圣诞节", "C": "端午节"},
        "answer": "B",
        "song_path": "materials/music/暖暖.wav",
        "q_num": "q2",
        "love_letter": ["圣诞节的见面，", "你笑着向我走来，", "那一刻，连风都是甜的，", "我的世界从此有了光～"]
    },
    {
        "question": "咱们是什么时候确定心意的",
        "options": {"A": "见面一年后", "B": "见面十年后", "C": "见面当天晚上"},
        "answer": "C",
        "song_path": "materials/music/小幸运.wav",
        "q_num": "q3",
        "love_letter": ["见面的那晚，", "心跳替我说出了心意，", "原来喜欢一个人，", "连空气都充满了默契～"]
    },
    {
        "question": "我们经常在哪散步",
        "options": {"A": "湘大琴湖", "B": "科大北门", "C": "校外公园"},
        "answer": "A",
        "song_path": "materials/music/简单爱.wav",
        "q_num": "q4",
        "love_letter": ["湘大琴湖的每一次散步，", "牵着手慢慢走，", "不用多说什么，", "身边有你，就是最好的时光～"]
    },
    {
        "question": "你玩过旮旯game吗",
        "options": {"A": "玩的很多", "B": "听我说过", "C": "答案不是C"},
        "answer": "B",
        "song_path": "materials/music/特别的人.wav",
        "q_num": "q5",
        "love_letter": ["随口提的旮旯game，", "你却记在了心里，", "原来被人放在心上的感觉，", "这么甜～"]
    },
    {
        "question": "我什么时候向你表白的",
        "options": {"A": "12月3号", "B": "11月3号", "C": "1月3号"},
        "answer": "C",
        "song_path": "materials/music/告白气球.wav",
        "q_num": "q6",
        "love_letter": ["1月3号的表白，", "不是一时兴起，", "是藏了很久的喜欢，", "只想告诉你，我喜欢你～"]
    },
    {
        "question": "你觉得车路是个什么样的人",
        "options": {"A": "姐姐喜欢的人", "B": "中央空调男", "C": "妈宝男"},
        "answer": "A",
        "song_path": "materials/music/慢慢喜欢你.wav",
        "q_num": "q7",
        "love_letter": ["你说我是你喜欢的人，", "其实我才是最幸运的，", "能被你喜欢，", "是我这辈子最大的福气～"]
    },
    {
        "question": "姐姐在我心里是多少分",
        "options": {"A": "答案不是A", "B": "一直是满分", "C": "答案不是C"},
        "answer": "B",
        "song_path": "materials/music/唯一.wav",
        "q_num": "q8",
        "love_letter": ["你在我心里，", "永远是满分，", "不管多久，", "我的偏爱和例外，永远只给你～"]
    },
    {
        "question": "车路爱周云吗",
        "options": {
            "A": "车路发的好人卡",
            "B": "车路不喜欢周云",
            "C": "车路超级无敌非常巨喜欢周云，做梦梦到周云3次遇到你是最大幸运，爱上你是最大幸福"
        },
        "answer": "C",
        "song_path": "materials/music/甜甜的.wav",
        "q_num": "q9",
        "love_letter": ["车路超级爱周云，", "从相遇的那一刻，", "到余生的每一天，", "爱你是我这辈子唯一的答案～"]
    }
]