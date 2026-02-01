# 编码声明
# -*- coding: utf-8 -*-
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.animation import Animation
from kivy.metrics import dp
import random
from kivy.core.audio import SoundLoader
import os

# 爱心控件（基础，加图片存在性判断）
class HeartWidget(Image):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.heart_path = os.path.join(os.path.dirname(__file__), 'materials', 'heart.png')
        # 仅当图片存在时设置源，否则隐藏
        self.source = self.heart_path if os.path.exists(self.heart_path) else ""
        self.size_hint = (None, None)
        self.size = (int(dp(20)), int(dp(20)))  # 转整数，避免布局浮点数问题

# 带爱心特效的按钮（核心修复：浮点数转整数+无图跳过特效）
class PerfectHeartButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.heart_anims = []
        self.heart_available = False  # 标记爱心图片是否可用
        # 检查爱心图片是否存在
        self.heart_path = os.path.join(os.path.dirname(__file__), 'materials', 'heart.png')
        if os.path.exists(self.heart_path):
            self.heart_available = True
        # 加载点击音效（可选，无则跳过）
        sound_path = os.path.join(os.path.dirname(__file__), 'materials', 'click.wav')
        self.click_sound = SoundLoader.load(sound_path) if os.path.exists(sound_path) else None

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos) and not self.disabled:
            # 播放点击音效
            if self.click_sound:
                self.click_sound.play()
            # 仅当爱心图片可用时生成特效，避免报错
            if self.parent and self.heart_available:
                self._spawn_heart(touch.pos)
        return super().on_touch_down(touch)

    def _spawn_heart(self, pos):
        """生成爱心漂浮特效（核心修复：所有数值转整数，避免randint报错）"""
        dp5 = int(dp(5))
        dp10 = int(dp(10))
        dp30 = int(dp(30))
        dp80 = int(dp(80))
        for _ in range(3):
            heart = HeartWidget()
            # 爱心初始位置（点击位置附近随机，所有数值转整数）
            heart.pos = (
                int(pos[0]) - dp10 + random.randint(-dp5, dp5),
                int(pos[1]) - dp10 + random.randint(-dp5, dp5)
            )
            self.parent.add_widget(heart)
            # 爱心动画：上飘+放大+透明（尺寸转整数）
            anim = Animation(
                pos=(heart.x + random.randint(-dp30, dp30), heart.y + dp80),
                size=(int(dp(30)), int(dp(30))),
                opacity=0,
                duration=1.2,
                t='out_cubic'
            )
            # 动画结束移除爱心（双重判断父容器，无报错）
            anim.bind(on_complete=lambda _, w: w.parent.remove_widget(w) if w.parent else None)
            anim.start(heart)
            self.heart_anims.append(anim)