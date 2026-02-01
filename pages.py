# 第一步：双重强制Kivy只用SDL2音频，彻底杜绝其他驱动
import os
# 强制音频驱动为SDL2，优先级最高
os.environ['KIVY_AUDIO'] = 'sdl2'
# 屏蔽所有其他音频驱动的加载
os.environ['KIVY_IGNORE_AUDIO'] = 'ffpyplayer,gstreamer,avplayer'

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle
from kivy.core.audio import SoundLoader  # 纯原生SDL2音频，唯一选择
import glob
# 你的配置文件，路径不变
from configs import LOVE_CONFIG, FONT_PATH, PHONE_ADAPT, SLIDE_INTERVAL, LOVE_LETTER_CONFIG
from widgets import PerfectHeartButton

# 终极纯原生版：无视频/无ffpyplayer/音频强制SDL2/保留所有核心效果
class LoveQuizPage(BoxLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.current_q_idx = 0
        self.score = 0
        self.orientation = 'vertical'

        # 全局布局：按钮贴底，和你要求的完全一致
        self.padding = (PHONE_ADAPT["padding"], PHONE_ADAPT["padding"], PHONE_ADAPT["padding"], 0)
        self.spacing = PHONE_ADAPT["spacing"]
        self.size_hint_x = None
        self.width = PHONE_ADAPT["max_width"]
        self.pos_hint = {"center_x": 0.5}

        # 音频变量：纯原生，初始化默认值
        self.current_sound = None
        self.is_playing = False
        self.song_loaded = False

        # 时钟变量：全部初始化，无属性错误
        self.img_list = []
        self.img_idx = 0
        self.slide_clock = None
        self.type_clock = None
        self.letter_clock = None

        # 按钮变量
        self.play_btn = None
        self.next_btn = None

        # 3行歌词核心变量：完全保留你的要求，一字没改
        self.love_letter_lines = []
        self.letter_content = []
        self.letter_write_idx = 0
        self.letter_current_line = 2
        self.letter_pause = False
        self.letter_pause_count = 0

        # 初始化界面，按顺序执行，无冲突
        self._init_ui()
        self._show_initial_image_tip()
        self._start_typing(LOVE_CONFIG[self.current_q_idx]["question"])
        self._update_options()

    # ---------------------- 界面初始化：按钮永久贴底，布局完美 ----------------------
    def _init_ui(self):
        # 背景色：浅粉色，和之前一致
        with self.canvas.before:
            Color(1, 0.94, 0.96, 1)
            self.bg_rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)

        # 1. 题数标题
        self.title_lb = Label(
            text=f"第{self.current_q_idx + 1}/9题",
            font_name=FONT_PATH, font_size=dp(20),
            color=(0.82, 0.13, 0.18, 1),  # 玫红色，和之前一致
            halign='center', valign='middle',
            size_hint=(1, 0.07), text_size=(self.width - dp(20), None)
        )
        self.add_widget(self.title_lb)

        # 2. 答题反馈：对错提示
        self.feedback_lb = Label(
            text="", font_name=FONT_PATH, font_size=dp(17),
            color=(0.7, 0.1, 0.1, 1), halign='center',
            size_hint=(1, 0.04)
        )
        self.add_widget(self.feedback_lb)

        # 3. 题目打字机：逐字显示题目
        self.question_lb = Label(
            text="", font_name=FONT_PATH, font_size=dp(19),
            color=(0.08, 0.08, 0.08, 1),  # 深灰色，不刺眼
            halign='center', valign='middle',
            size_hint=(1, 0.11), text_size=(self.width - dp(30), None)
        )
        self.add_widget(self.question_lb)

        # 4. 选项区域：3个选项，垂直布局
        self.option_layout = GridLayout(
            cols=1, size_hint=(1, 0.23),
            spacing=dp(6), padding=(dp(15), dp(4)),
            pos_hint={'center_y': 0.5}
        )
        self.add_widget(self.option_layout)

        # 5. 图片容器：上移+放大30%，轮播显示，和你要求的一致
        self.img_container = BoxLayout(
            size_hint=(1, 0.5),
            pos_hint={'center_x': 0.5, 'center_y': 0.65},
            padding=(0, 0, 0, dp(10))
        )
        self.add_widget(self.img_container)

        # 6. 歌词容器：3行固定布局，半透明适配，和你要求的一致
        self.love_letter_container = BoxLayout(
            orientation='vertical', size_hint=(1, 0.22),
            spacing=dp(12), padding=(dp(20), dp(5)),
            pos_hint={"center_x": 0.5, "center_y": 0.4},
            opacity=0, disabled=True  # 初始隐藏，答对后显示
        )
        self.add_widget(self.love_letter_container)
        self._init_3line_letter()

        # 7. 底部控制栏：永久贴底，播放/暂停+下一题，和你要求的一致
        self.ctrl_layout = BoxLayout(
            orientation='horizontal', size_hint=(1, 0.10),
            spacing=dp(12), padding=(dp(15), 0, dp(15), 0),
            pos_hint={'x': 0, 'bottom': 0}  # 强制贴底，永不偏移
        )
        self._init_ctrl_buttons()
        self.add_widget(self.ctrl_layout)

    # 背景自适应窗口大小
    def _update_bg(self, *args):
        self.bg_rect.size = self.size
        self.bg_rect.pos = self.pos

    # ---------------------- 底部按钮：播放/暂停+下一题，状态同步 ----------------------
    def _init_ctrl_buttons(self):
        # 播放/暂停按钮：玫红色，初始禁用（音频加载后启用）
        self.play_btn = PerfectHeartButton(
            text="播放", font_name=FONT_PATH, font_size=dp(16),
            background_color=(0.98, 0.41, 0.65, 1), color=(1,1,1,1),
            size_hint=(0.48, 1), pos_hint={'center_y': 0.5},
            disabled=True, opacity=1
        )
        self.play_btn.bind(on_press=self._toggle_music)
        self.ctrl_layout.add_widget(self.play_btn)

        # 下一题按钮：绿色，初始隐藏（答对后显示）
        self.next_btn = PerfectHeartButton(
            text="下一题", font_name=FONT_PATH, font_size=dp(16),
            background_color=(0.29, 0.68, 0.31, 1), color=(1,1,1,1),
            size_hint=(0.48, 1), pos_hint={'center_y': 0.5},
            opacity=0, disabled=True
        )
        self.next_btn.bind(on_press=self._go_next)
        self.ctrl_layout.add_widget(self.next_btn)

    # ---------------------- 图片轮播：上移+放大30%，异常捕获，不崩溃 ----------------------
    def _show_initial_image_tip(self):
        # 初始提示文字：答题后查看回忆
        self.img_container.clear_widgets()
        tip = Label(
            text="答题后查看回忆", font_name=FONT_PATH, font_size=dp(16),
            color=(0.4, 0.4, 0.4, 1), halign='center'
        )
        self.img_container.add_widget(tip)

    def _load_question_images(self, q_num):
        # 加载对应题目的图片，异常捕获，文件缺失不崩溃
        if self.slide_clock: Clock.unschedule(self.slide_clock)
        self.img_container.clear_widgets()
        self.img_list = []
        self.img_idx = 0
        try:
            img_dir = os.path.join(os.path.dirname(__file__), 'materials', q_num)
            if os.path.exists(img_dir):
                # 支持jpg/jpeg/png，忽略大小写
                for p in ["*.jpg", "*.jpeg", "*.png", "*.JPG", "*.PNG"]:
                    self.img_list += glob.glob(os.path.join(img_dir, p))
            self.img_list.sort()
        except Exception as e:
            self.img_list = []
            print(f"图片加载警告：{e}")  # 只打印警告，不崩溃

        # 无图片显示提示，有图片则轮播
        if not self.img_list:
            self.img_container.add_widget(Label(text="暂无回忆图片", font_name=FONT_PATH, color=(0.6,0.6,0.6,1)))
            return
        self._show_current_image()
        # 轮播间隔：SLIDE_INTERVAL，从你的配置文件读取
        self.slide_clock = Clock.schedule_interval(self._slide_next_image, SLIDE_INTERVAL)

    def _show_current_image(self):
        # 显示当前图片，放大30%，自适应布局，异常捕获
        self.img_container.clear_widgets()
        try:
            self.current_img_widget = Image(
                source=self.img_list[self.img_idx],
                size_hint=(1.3, 1.3), fit_mode="contain",  # 放大30%，保持比例
                pos_hint={'center_x': 0.5, 'center_y': 0.8}  # 上移，和你要求的一致
            )
            self.img_container.add_widget(self.current_img_widget)
        except Exception as e:
            self.img_container.add_widget(Label(text="图片加载中", font_name=FONT_PATH, color=(0.6,0.6,0.6,1)))
            print(f"单张图片加载警告：{e}")

    def _slide_next_image(self, dt):
        # 图片轮播：循环显示，无越界
        self.img_idx = (self.img_idx + 1) % len(self.img_list)
        self._show_current_image()

    # ---------------------- 题目打字机：逐字显示，和之前一致 ----------------------
    def _start_typing(self, text):
        # 开始逐字显示题目，先清空之前的时钟
        self.typing_text = text
        self.type_idx = 0
        self.question_lb.text = ""
        if self.type_clock: Clock.unschedule(self.type_clock)
        # 打字间隔：0.08秒/字，速度适中
        self.type_clock = Clock.schedule_interval(self._type_char, 0.08)

    def _type_char(self, dt):
        # 逐字添加到标签，完成后停止时钟
        if self.type_idx < len(self.typing_text):
            self.question_lb.text += self.typing_text[self.type_idx]
            self.type_idx += 1
        else:
            Clock.unschedule(self.type_clock)

    # ---------------------- 答题逻辑：对错判断+显示歌词/图片/音乐 ----------------------
    def _update_options(self):
        # 加载对应题目的选项，从你的配置文件读取
        self.option_layout.clear_widgets()
        q_data = LOVE_CONFIG[self.current_q_idx]
        for opt in ["A", "B", "C"]:
            btn = PerfectHeartButton(
                text=f"{opt}. {q_data['options'][opt]}",
                font_name=FONT_PATH, font_size=dp(18),
                background_color=(0.95, 0.95, 0.95, 1), color=(0.08, 0.08, 0.08, 1),
                size_hint=(PHONE_ADAPT["option_width"], None), height=dp(44),
                pos_hint={'center_x': 0.5}
            )
            btn.bind(on_press=lambda x, o=opt: self._check_answer(o))
            self.option_layout.add_widget(btn)

    def _check_answer(self, user_opt):
        # 对错判断，核心逻辑：答错提示，答对显示歌词/图片/音乐
        q_data = LOVE_CONFIG[self.current_q_idx]
        if user_opt != q_data["answer"]:
            self.feedback_lb.text = f"❌ 正确答案：{q_data['answer']}"
            return
        # 答对：显示正确提示，隐藏题目，显示歌词/图片/音乐
        self.feedback_lb.text = "✅ 回答正确"
        self.score += 1
        self.question_lb.opacity = 0
        self.option_layout.opacity = 0
        self.option_layout.disabled = True
        self.love_letter_container.opacity = 1
        self.love_letter_container.disabled = False

        # 音乐核心逻辑：上一题音乐不停，答对下一题切换新音乐；第九题（最后一题）停止音乐
        # 修复版：答对下一题，先停止上一首，再加载播放新的（保证每首歌正常切换）
        if self.current_q_idx < 8:
            # 核心修复：先停止上一首音乐（不管是否在播放，都停），避免冲突
            if self.song_loaded and self.current_sound:
                self.current_sound.stop()
            # 加载新音乐+直接播放（不用判断is_playing，确保必播放）
            self._load_song(q_data["song_path"])
            if self.song_loaded and self.current_sound:
                self.current_sound.play()
                self.is_playing = True
                self.play_btn.text = "暂停"
                self.play_btn.disabled = False
        else:
            # 最后一题，答对后停止音乐，禁用播放按钮
            if self.song_loaded and self.is_playing:
                self.current_sound.stop()
                self.is_playing = False
                self.song_loaded = False
                self.play_btn.text = "播放"
                self.play_btn.disabled = True

        # 加载对应图片+启动3行歌词
        self._load_question_images(q_data["q_num"])
        self._start_3line_letter(q_data["love_letter"])

        # 显示下一题按钮（淡入动画，0.5秒）
        self.next_btn.disabled = False
        Animation(opacity=1, duration=0.5).start(self.next_btn)

    # ---------------------- 音频播放：纯原生SDL2，强制加载，无任何报错 ----------------------
    def _load_song(self, song_path):
        # 加载音频，双重异常捕获，文件缺失/加载失败只显示提示，不崩溃
        self.song_loaded = False
        self.play_btn.disabled = True
        self.play_btn.text = "播放"
        # 第一步：路径校验
        if not os.path.exists(song_path):
            self.feedback_lb.text += " | 音频未找到"
            return
        # 第二步：原生加载，异常捕获
        try:
            new_sound = SoundLoader.load(song_path)
            if new_sound:
                self.current_sound = new_sound
                self.song_loaded = True
                self.play_btn.disabled = False
            else:
                self.feedback_lb.text += " | 音频加载失败"
        except Exception as e:
            self.feedback_lb.text += f" | 音频异常：{str(e)[:10]}"
            self.song_loaded = False
            print(f"音频加载警告：{e}")

    def _toggle_music(self, instance):
        # 播放/暂停切换，状态同步，异常捕获，不崩溃
        if not self.song_loaded or not self.current_sound:
            return
        try:
            if self.is_playing:
                self.current_sound.stop()
                self.play_btn.text = "播放"
            else:
                self.current_sound.play()
                self.play_btn.text = "暂停"
            self.is_playing = not self.is_playing
        except Exception as e:
            self.is_playing = False
            self.song_loaded = False
            self.play_btn.disabled = True
            print(f"播放/暂停警告：{e}")

    # ---------------------- 3行歌词：完全保留你的要求，一字没改 ----------------------
    def _init_3line_letter(self):
        # 初始化3行歌词标签，固定布局，和你要求的一致
        self.love_letter_container.clear_widgets()
        self.love_letter_lines = []
        for _ in range(3):
            lbl = Label(
                text="", font_name=FONT_PATH, font_size=dp(20),
                color=(0.47, 0.18, 0.65, 1),  # 深玫红，和标题呼应
                halign='center', valign='middle',
                opacity=1.0, size_hint=(1, 1),
                text_size=(self.width - dp(40), None)  # 限制宽度，自动换行
            )
            self.love_letter_container.add_widget(lbl)
            self.love_letter_lines.append(lbl)
        # 重置歌词状态
        self.letter_write_idx = 0
        self.letter_current_line = 2
        self.letter_pause = False
        self.letter_pause_count = 0

    def _start_3line_letter(self, content):
        # 启动3行歌词，精准配置你的要求：0.8秒停顿+中间1.0清晰+上下0.4半透
        if self.letter_clock: Clock.unschedule(self.letter_clock)
        # 歌词内容兜底：无内容时显示浪漫文字
        self.letter_content = content if (content and len(content) > 0) else [
            "💖 满心欢喜皆是你",
            "💖 余生漫漫只爱你",
            "💖 从心动到白首"
        ]
        # 重置歌词状态
        self.letter_write_idx = 0
        self.letter_current_line = 2
        self.letter_pause = False
        self.letter_pause_count = 0
        # 清空3行歌词
        for line in self.love_letter_lines:
            line.text = ""
        # 你的要求精准配置（无需修改，按你说的来）
        self.write_speed = 0.12  # 0.12秒/字，逐字手写速度
        self.pause_time = 8      # 8*0.1=0.8秒，每行写完停顿时间
        self.opacity_mid = 1.0   # 中间行：100%不透明，最清晰
        self.opacity_side = 0.4  # 上下行：40%半透明，柔和
        # 启动歌词时钟
        self.letter_clock = Clock.schedule_interval(self._update_3line_letter, 0.1)

    def _update_3line_letter(self, dt):
        # 歌词核心逻辑：逐字手写→0.8秒停顿→上移渐隐，和你要求的一致
        if not self.letter_content:
            Clock.unschedule(self.letter_clock)
            return
        # 每行写完停顿0.8秒
        if self.letter_pause:
            self.letter_pause_count += 1
            if self.letter_pause_count >= self.pause_time:
                self._letter_move_up()
                self.letter_pause = False
                self.letter_pause_count = 0
            return
        # 逐字手写最下行歌词
        current_text = self.letter_content[self.letter_current_line % len(self.letter_content)]
        if self.letter_write_idx < len(current_text):
            self.love_letter_lines[2].text += current_text[self.letter_write_idx]
            self.letter_write_idx += 1
        else:
            # 一行写完，开始停顿
            self.letter_pause = True
            self.letter_write_idx = 0
            self.letter_current_line += 1

    def _letter_move_up(self):
        # 歌词上移渐隐：中间行保持清晰，上下行变半透，和你要求的一致
        # 清空最上行，准备上移
        self.love_letter_lines[0].text = ""
        self.love_letter_lines[0].opacity = self.opacity_mid
        # 中间行 → 最上行，变为半透明
        self.love_letter_lines[0].text = self.love_letter_lines[1].text
        self.love_letter_lines[0].opacity = self.opacity_side
        # 最下行 → 中间行，保持100%清晰
        self.love_letter_lines[1].text = self.love_letter_lines[2].text
        self.love_letter_lines[1].opacity = self.opacity_mid
        # 清空最下行，准备写入下一行
        self.love_letter_lines[2].text = ""
        self.love_letter_lines[2].opacity = self.opacity_mid

    # ---------------------- 下一题切换：保留音乐，重置界面，和之前一致 ----------------------
    def _go_next(self, instance):
        # 切换下一题，停止无关时钟，保留音乐播放状态
        if self.slide_clock: Clock.unschedule(self.slide_clock)
        if self.letter_clock: Clock.unschedule(self.letter_clock)
        if self.type_clock: Clock.unschedule(self.type_clock)

        # 重置按钮和反馈
        self.next_btn.opacity = 0
        self.next_btn.disabled = True
        self.feedback_lb.text = ""

        # 显示题目和选项，隐藏歌词
        self.question_lb.opacity = 1
        self.option_layout.opacity = 1
        self.option_layout.disabled = False
        self.love_letter_container.opacity = 0
        self.love_letter_container.disabled = True

        # 加载下一题数据，或进入结尾页
        self.current_q_idx += 1
        if self.current_q_idx < len(LOVE_CONFIG):
            q_data = LOVE_CONFIG[self.current_q_idx]
            self.title_lb.text = f"第{self.current_q_idx + 1}/9题"
            self._show_initial_image_tip()
            self._start_typing(q_data["question"])
            self._update_options()
        else:
            # 所有题目答完，进入结尾页
            self._show_final_page()

    # ---------------------- 结尾页：无视频，浪漫文字布局，替代视频，美观稳定 ----------------------
    def _show_final_page(self):
        # 清空所有界面，重新布局结尾页
        self.clear_widgets()
        self.orientation = 'vertical'
        self.padding = dp(20)
        self.spacing = dp(30)
        self.size_hint_x = 1

        # 结尾页背景：深玫红底，白色文字，浪漫氛围
        with self.canvas.before:
            Color(0.82, 0.13, 0.18, 1)
            self.final_bg = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)

        # 结尾核心文字：主标题+副标题，居中显示，字体放大
        # 主标题：车路&周云 终成眷属
        main_title = Label(
            text="💖 车路&周云 终成眷属 💖",
            font_name=FONT_PATH, font_size=dp(32),
            color=(1, 1, 1, 1),
            halign='center', valign='middle',
            size_hint=(1, 0.4)
        )
        self.add_widget(main_title)

        # 副标题：余生漫漫 只爱你一人
        sub_title = Label(
            text="余生漫漫 · 风雪是你 · 平淡是你 · 目光所至皆是你",
            font_name=FONT_PATH, font_size=dp(20),
            color=(1, 1, 1, 1),
            halign='center', valign='middle',
            size_hint=(1, 0.3)
        )
        self.add_widget(sub_title)

        # 落款：答题纪念 · 岁岁年年
        footer = Label(
            text="答题纪念 · 岁岁年年 · 永浴爱河",
            font_name=FONT_PATH, font_size=dp(16),
            color=(1, 1, 1, 0.9),
            halign='center', valign='bottom',
            size_hint=(1, 0.3)
        )
        self.add_widget(footer)

# 如果你需要在main.py里直接运行，添加以下代码（如果已有则忽略）
if __name__ == '__main__':
    from kivy.app import App
    class LoveApp(App):
        def build(self):
            return LoveQuizPage(self)
    LoveApp().run()