# -*- coding: utf-8 -*-
from kivy.app import App
from pages import LoveQuizPage

class LoveApp(App):
    def build(self):
        self.title = "车路&周云 情人节告白"
        return LoveQuizPage(self)

if __name__ == '__main__':
    LoveApp().run()