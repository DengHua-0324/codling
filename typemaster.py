"""
TypeMaster - 英文打字练习应用 (Python桌面版)
功能：指法训练、实时反馈、游戏化元素、成就系统
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import time
import random
from datetime import datetime, timedelta

# 配置文件路径
CONFIG_FILE = "typemaster_data.json"

# 课程数据
COURSES = [
    {
        "id": 1, "name": "基础键位", "icon": "🎯",
        "desc": "ASDF JKL; 基础指法",
        "text": "asdf jkl; asdf jkl; asdf jkl; asdf jkl; asdf jkl;"
    },
    {
        "id": 2, "name": "上排字母", "icon": "⬆️",
        "desc": "QWERTYUIOP 练习",
        "text": "qwerty uiop qwerty uiop qwerty uiop qwerty uiop"
    },
    {
        "id": 3, "name": "下排字母", "icon": "⬇️",
        "desc": "ZXCVBNM 练习",
        "text": "zxcvbnm zxcvbnm zxcvbnm zxcvbnm zxcvbnm zxcvbnm"
    },
    {
        "id": 4, "name": "数字键", "icon": "🔢",
        "desc": "1234567890 练习",
        "text": "1234567890 1234567890 1234567890 1234567890"
    },
    {
        "id": 5, "name": "常用单词", "icon": "📝",
        "desc": "the, and, have 等",
        "text": "the and have that this with from they been said each which their will one all would there their what about"
    },
    {
        "id": 6, "name": "句子练习", "icon": "📄",
        "desc": "完整句子输入",
        "text": "the quick brown fox jumps over the lazy dog Pack my box with five dozen liquor jugs"
    },
    {
        "id": 7, "name": "段落挑战", "icon": "📚",
        "desc": "长文本输入训练",
        "text": "Success is not final failure is not fatal it is the courage to continue that counts. The only way to do great work is to love what you do."
    },
    {
        "id": 8, "name": "速度挑战", "icon": "🚀",
        "desc": "限时速度测试",
        "text": "type quickly and accurately to achieve the highest score possible practice makes perfect"
    }
]

# 成就数据
ACHIEVEMENTS = [
    {"id": 1, "name": "初学者", "icon": "🌱", "desc": "完成第一次练习", "condition": "first"},
    {"id": 2, "name": "速度新星", "icon": "⭐", "desc": "达到 30 WPM", "condition": "wpm30"},
    {"id": 3, "name": "准确大师", "icon": "🎯", "desc": "准确率达到 98%", "condition": "acc98"},
    {"id": 4, "name": "速度之星", "icon": "💫", "desc": "达到 50 WPM", "condition": "wpm50"},
    {"id": 5, "name": "完美主义者", "icon": "💎", "desc": "准确率100%", "condition": "perfect"},
    {"id": 6, "name": "键盘侠", "icon": "🦸", "desc": "累计练习10分钟", "condition": "time10"},
    {"id": 7, "name": "打字大师", "icon": "👑", "desc": "达到 80 WPM", "condition": "wpm80"},
    {"id": 8, "name": "坚持不懈", "icon": "🔥", "desc": "连续练习3次", "condition": "streak3"}
]

# 指法映射
FINGER_MAP = {
    'a': 'index', 's': 'ring', 'd': 'middle', 'f': 'index',
    'j': 'index', 'k': 'middle', 'l': 'ring', ';': 'pinky',
    'q': 'pinky', 'w': 'ring', 'e': 'middle', 'r': 'index',
    't': 'index', 'y': 'index', 'u': 'index', 'i': 'middle',
    'o': 'ring', 'p': 'pinky',
    'z': 'pinky', 'x': 'ring', 'c': 'middle', 'v': 'index',
    'b': 'index', 'n': 'index', 'm': 'index', ',': 'middle',
    '.': 'ring', '/': 'pinky'
}

# 颜色配置
COLORS = {
    "bg_dark": "#1a1a2e",
    "bg_card": "#16213e",
    "bg_input": "#0f3460",
    "text": "#ffffff",
    "text_secondary": "#a0a0a0",
    "accent_blue": "#4A90E2",
    "accent_green": "#7ED321",
    "accent_red": "#D0021B",
    "accent_orange": "#F5A623",
    "accent_purple": "#9B59B6"
}


class TypeMasterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TypeMaster - 英文打字练习")
        self.root.geometry("1000x700")
        self.root.configure(bg=COLORS["bg_dark"])
        
        # 状态变量
        self.current_course = None
        self.target_text = ""
        self.current_index = 0
        self.start_time = None
        self.correct_count = 0
        self.wrong_count = 0
        self.is_practicing = False
        self.streak_count = 0
        self.total_practice_time = 0
        self.timer_id = None
        
        # 加载数据
        self.load_data()
        
        # 创建UI
        self.create_ui()
        
        # 绑定键盘事件
        self.root.bind('<Key>', self.on_key_press)
        self.root.bind('<Escape>', lambda e: self.reset_practice())
    
    def load_data(self):
        """加载本地数据"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.total_practice_time = data.get('total_practice_time', 0)
                self.streak_count = data.get('streak_count', 0)
                self.unlocked_achievements = data.get('achievements', [])
            except:
                self.unlocked_achievements = []
        else:
            self.unlocked_achievements = []
    
    def save_data(self):
        """保存本地数据"""
        data = {
            'total_practice_time': self.total_practice_time,
            'streak_count': self.streak_count,
            'achievements': self.unlocked_achievements
        }
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def create_ui(self):
        """创建用户界面"""
        # 主框架
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_dark"])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 标题
        title_frame = tk.Frame(self.main_frame, bg=COLORS["bg_dark"])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(
            title_frame, text="⌨️ TypeMaster", 
            font=("Arial", 24, "bold"), fg=COLORS["accent_blue"], bg=COLORS["bg_dark"]
        ).pack(side=tk.LEFT)
        
        # 统计信息
        stats_frame = tk.Frame(title_frame, bg=COLORS["bg_dark"])
        stats_frame.pack(side=tk.RIGHT)
        
        self.wpm_label = tk.Label(
            stats_frame, text="WPM: 0", 
            font=("Arial", 12), fg=COLORS["text"], bg=COLORS["bg_card"],
            padx=10, pady=5
        )
        self.wpm_label.pack(side=tk.LEFT, padx=5)
        
        self.acc_label = tk.Label(
            stats_frame, text="准确率: 100%", 
            font=("Arial", 12), fg=COLORS["text"], bg=COLORS["bg_card"],
            padx=10, pady=5
        )
        self.acc_label.pack(side=tk.LEFT, padx=5)
        
        self.time_label = tk.Label(
            stats_frame, text="用时: 0s", 
            font=("Arial", 12), fg=COLORS["text"], bg=COLORS["bg_card"],
            padx=10, pady=5
        )
        self.time_label.pack(side=tk.LEFT, padx=5)
        
        # 课程选择区域
        course_frame = tk.LabelFrame(
            self.main_frame, text="📚 选择课程", 
            font=("Arial", 14, "bold"), fg=COLORS["text"], bg=COLORS["bg_dark"],
            bd=2, relief=tk.GROOVE
        )
        course_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.course_buttons = []
        for i, course in enumerate(COURSES):
            btn = tk.Button(
                course_frame, text=f"{course['icon']} {course['name']}",
                font=("Arial", 10), fg=COLORS["text"], bg=COLORS["bg_card"],
                activebackground=COLORS["accent_blue"],
                command=lambda c=course: self.select_course(c),
                width=12, height=2, relief=tk.RAISED, bd=2
            )
            btn.grid(row=i // 4, column=i % 4, padx=5, pady=5, sticky="nsew")
            self.course_buttons.append(btn)
        
        for i in range(4):
            course_frame.columnconfigure(i, weight=1)
        
        # 文本显示区域
        text_frame = tk.LabelFrame(
            self.main_frame, text="🔤 练习文本", 
            font=("Arial", 14, "bold"), fg=COLORS["text"], bg=COLORS["bg_dark"],
            bd=2, relief=tk.GROOVE
        )
        text_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.text_display = tk.Text(
            text_frame, font=("Consolas", 16), height=3,
            bg=COLORS["bg_input"], fg=COLORS["text"],
            insertbackground=COLORS["text"], wrap=tk.WORD,
            state=tk.DISABLED, padx=10, pady=10
        )
        self.text_display.pack(fill=tk.X, padx=10, pady=10)
        
        # 输入区域
        input_frame = tk.Frame(self.main_frame, bg=COLORS["bg_dark"])
        input_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.input_entry = tk.Entry(
            input_frame, font=("Consolas", 14), 
            bg=COLORS["bg_input"], fg=COLORS["text"],
            insertbackground=COLORS["text"],
            state=tk.DISABLED, relief=tk.FLAT
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=8)
        self.input_entry.bind('<KeyRelease>', self.on_input_change)
        
        self.start_btn = tk.Button(
            input_frame, text="▶️ 开始", font=("Arial", 12, "bold"),
            fg=COLORS["text"], bg=COLORS["accent_green"],
            activebackground="#5cb85c", command=self.start_practice,
            width=10, relief=tk.FLAT
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.reset_btn = tk.Button(
            input_frame, text="🔄 重置", font=("Arial", 12, "bold"),
            fg=COLORS["text"], bg=COLORS["accent_orange"],
            activebackground="#e8941a", command=self.reset_practice,
            width=10, relief=tk.FLAT
        )
        self.reset_btn.pack(side=tk.LEFT)
        
        # 指法提示
        hint_frame = tk.Frame(self.main_frame, bg=COLORS["bg_dark"])
        hint_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            hint_frame, text="指法提示：", 
            font=("Arial", 10, "bold"), fg=COLORS["text"], bg=COLORS["bg_dark"]
        ).pack(side=tk.LEFT)
        
        fingers = [
            ("食指", COLORS["accent_green"]),
            ("中指", COLORS["accent_blue"]),
            ("无名指", COLORS["accent_orange"]),
            ("小指", COLORS["accent_red"])
        ]
        for name, color in fingers:
            tk.Label(
                hint_frame, text=f"  ■ {name}", 
                font=("Arial", 10), fg=color, bg=COLORS["bg_dark"]
            ).pack(side=tk.LEFT)
        
        # 成就区域
        achievement_frame = tk.LabelFrame(
            self.main_frame, text="🏆 成就", 
            font=("Arial", 14, "bold"), fg=COLORS["text"], bg=COLORS["bg_dark"],
            bd=2, relief=tk.GROOVE
        )
        achievement_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.achievement_labels = []
        for i, ach in enumerate(ACHIEVEMENTS):
            frame = tk.Frame(achievement_frame, bg=COLORS["bg_card"], padx=8, pady=5)
            frame.grid(row=i // 4, column=i % 4, padx=5, pady=5, sticky="nsew")
            
            unlocked = ach["id"] in self.unlocked_achievements
            fg = COLORS["text"] if unlocked else COLORS["text_secondary"]
            text = f"{ach['icon']} {ach['name']}"
            
            lbl = tk.Label(
                frame, text=text, font=("Arial", 10),
                fg=fg, bg=COLORS["bg_card"]
            )
            lbl.pack()
            self.achievement_labels.append((lbl, ach))
        
        for i in range(4):
            achievement_frame.columnconfigure(i, weight=1)
        
        # 状态栏
        self.status_label = tk.Label(
            self.main_frame, text="请选择一个课程开始练习", 
            font=("Arial", 10), fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        )
        self.status_label.pack(pady=(10, 0))
    
    def select_course(self, course):
        """选择课程"""
        self.current_course = course
        self.target_text = course["text"]
        self.current_index = 0
        self.correct_count = 0
        self.wrong_count = 0
        
        # 更新按钮样式
        for btn in self.course_buttons:
            btn.configure(bg=COLORS["bg_card"])
        
        # 更新文本显示
        self.update_text_display()
        
        # 启用输入
        self.input_entry.configure(state=tk.NORMAL)
        self.input_entry.delete(0, tk.END)
        self.input_entry.focus()
        
        self.status_label.configure(text=f"已选择: {course['name']} - 按开始按钮或直接输入")
    
    def update_text_display(self):
        """更新文本显示"""
        self.text_display.configure(state=tk.NORMAL)
        self.text_display.delete(1.0, tk.END)
        
        for i, char in enumerate(self.target_text):
            if i < self.current_index:
                # 已输入的正确字符
                self.text_display.insert(tk.END, char, "correct")
            elif i == self.current_index:
                # 当前字符
                self.text_display.insert(tk.END, char, "current")
            else:
                # 待输入字符
                self.text_display.insert(tk.END, char, "pending")
        
        # 配置标签样式
        self.text_display.tag_configure("correct", foreground=COLORS["accent_green"])
        self.text_display.tag_configure("current", foreground=COLORS["accent_blue"], background=COLORS["bg_input"])
        self.text_display.tag_configure("pending", foreground=COLORS["text_secondary"])
        
        self.text_display.configure(state=tk.DISABLED)
    
    def start_practice(self):
        """开始练习"""
        if not self.current_course:
            messagebox.showinfo("提示", "请先选择一个课程！")
            return
        
        self.is_practicing = True
        self.start_time = time.time()
        self.current_index = 0
        self.correct_count = 0
        self.wrong_count = 0
        
        self.input_entry.configure(state=tk.NORMAL)
        self.input_entry.delete(0, tk.END)
        self.input_entry.focus()
        
        self.update_text_display()
        self.update_stats()
        
        self.status_label.configure(text="练习中... 按 ESC 重置")
        
        # 启动计时器
        self.update_timer()
    
    def reset_practice(self):
        """重置练习"""
        self.is_practicing = False
        self.current_index = 0
        self.correct_count = 0
        self.wrong_count = 0
        self.start_time = None
        
        # 取消定时器
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        
        # 清空输入框并禁用
        self.input_entry.delete(0, tk.END)
        self.input_entry.configure(state=tk.DISABLED)
        
        # 清空文本显示
        self.text_display.configure(state=tk.NORMAL)
        self.text_display.delete(1.0, tk.END)
        self.text_display.configure(state=tk.DISABLED)
        
        # 重置统计显示
        self.wpm_label.configure(text="WPM: 0")
        self.acc_label.configure(text="准确率: 100%")
        self.time_label.configure(text="用时: 0s")
        
        self.status_label.configure(text="已重置，请选择课程重新开始")
    
    def update_timer(self):
        """更新计时器"""
        if self.is_practicing and self.start_time:
            elapsed = int(time.time() - self.start_time)
            self.time_label.configure(text=f"用时: {elapsed}s")
            self.timer_id = self.root.after(1000, self.update_timer)
    
    def update_stats(self):
        """更新统计信息"""
        elapsed = (time.time() - self.start_time) / 60 if self.start_time else 0
        total = self.correct_count + self.wrong_count
        accuracy = (self.correct_count / total * 100) if total > 0 else 100
        wpm = int((self.correct_count / 5) / elapsed) if elapsed > 0 else 0
        
        self.wpm_label.configure(text=f"WPM: {wpm}")
        self.acc_label.configure(text=f"准确率: {accuracy:.0f}%")
    
    def on_key_press(self, event):
        """键盘事件处理"""
        if not self.is_practicing or not self.current_course:
            return
        
        # 忽略特殊按键
        if len(event.char) == 0 or event.char in '\x00\x1b':
            return
        
        expected_char = self.target_text[self.current_index]
        typed_char = event.char
        
        if typed_char == expected_char:
            self.correct_count += 1
            self.current_index += 1
        else:
            self.wrong_count += 1
            # 错误时震动窗口
            self.root.bell()
        
        self.update_text_display()
        self.update_stats()
        
        # 检查是否完成
        if self.current_index >= len(self.target_text):
            self.complete_practice()
    
    def on_input_change(self, event):
        """输入框内容变化处理"""
        if not self.is_practicing:
            return
        
        input_text = self.input_entry.get()
        if not input_text:
            return
        
        # 获取最后输入的字符
        typed_char = input_text[-1]
        expected_char = self.target_text[self.current_index]
        
        if typed_char == expected_char:
            self.correct_count += 1
            self.current_index += 1
        else:
            self.wrong_count += 1
            self.root.bell()
        
        # 清空输入框
        self.input_entry.delete(0, tk.END)
        
        self.update_text_display()
        self.update_stats()
        
        # 检查是否完成
        if self.current_index >= len(self.target_text):
            self.complete_practice()
    
    def complete_practice(self):
        """完成练习"""
        self.is_practicing = False
        elapsed = time.time() - self.start_time
        
        # 更新总练习时间
        self.total_practice_time += elapsed / 60
        
        # 计算最终统计
        total = self.correct_count + self.wrong_count
        accuracy = (self.correct_count / total * 100) if total > 0 else 0
        wpm = int((self.correct_count / 5) / (elapsed / 60)) if elapsed > 0 else 0
        
        # 检查成就
        new_achievements = self.check_achievements(wpm, accuracy)
        
        # 更新连胜
        self.streak_count += 1
        
        # 保存数据
        self.save_data()
        
        # 显示结果
        result_msg = f"""
🎉 练习完成！

📊 统计结果:
   • 速度: {wpm} WPM
   • 准确率: {accuracy:.1f}%
   • 用时: {elapsed:.1f} 秒
   • 正确: {self.correct_count} / {total}

🏆 成就进度: {len(self.unlocked_achievements)}/{len(ACHIEVEMENTS)}
"""
        
        if new_achievements:
            result_msg += "\n🆕 新解锁成就:\n"
            for ach in new_achievements:
                result_msg += f"   {ach['icon']} {ach['name']} - {ach['desc']}\n"
        
        messagebox.showinfo("练习完成", result_msg)
        
        # 更新成就显示
        self.update_achievement_display()
        
        self.status_label.configure(text=f"完成！速度: {wpm} WPM, 准确率: {accuracy:.1f}%")
    
    def check_achievements(self, wpm, accuracy):
        """检查并解锁成就"""
        new_achievements = []
        
        # 初学者
        if 1 not in self.unlocked_achievements:
            self.unlocked_achievements.append(1)
            new_achievements.append(ACHIEVEMENTS[0])
        
        # 速度新星 30 WPM
        if wpm >= 30 and 2 not in self.unlocked_achievements:
            self.unlocked_achievements.append(2)
            new_achievements.append(ACHIEVEMENTS[1])
        
        # 准确大师 98%
        if accuracy >= 98 and 3 not in self.unlocked_achievements:
            self.unlocked_achievements.append(3)
            new_achievements.append(ACHIEVEMENTS[2])
        
        # 速度之星 50 WPM
        if wpm >= 50 and 4 not in self.unlocked_achievements:
            self.unlocked_achievements.append(4)
            new_achievements.append(ACHIEVEMENTS[3])
        
        # 完美主义者
        if accuracy == 100 and 5 not in self.unlocked_achievements:
            self.unlocked_achievements.append(5)
            new_achievements.append(ACHIEVEMENTS[4])
        
        # 键盘侠 10分钟
        if self.total_practice_time >= 10 and 6 not in self.unlocked_achievements:
            self.unlocked_achievements.append(6)
            new_achievements.append(ACHIEVEMENTS[5])
        
        # 打字大师 80 WPM
        if wpm >= 80 and 7 not in self.unlocked_achievements:
            self.unlocked_achievements.append(7)
            new_achievements.append(ACHIEVEMENTS[6])
        
        # 坚持不懈 连续3次
        if self.streak_count >= 3 and 8 not in self.unlocked_achievements:
            self.unlocked_achievements.append(8)
            new_achievements.append(ACHIEVEMENTS[7])
        
        return new_achievements
    
    def update_achievement_display(self):
        """更新成就显示"""
        for lbl, ach in self.achievement_labels:
            unlocked = ach["id"] in self.unlocked_achievements
            fg = COLORS["text"] if unlocked else COLORS["text_secondary"]
            lbl.configure(fg=fg)


def main():
    root = tk.Tk()
    app = TypeMasterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
