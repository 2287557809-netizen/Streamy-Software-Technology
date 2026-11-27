import tkinter as tk
from tkinter import messagebox
from streamy_core import TVShow, Season, Episode, Actor, Genre

class StreamyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Streamy 流媒体控制台 - 扩展版")
        self.root.geometry("600x500")
        
        # 初始化数据
        self.genre = Genre("Sci-Fi")
        
        # 标题
        tk.Label(root, text="Streamy 视频流媒体平台", font=("Arial", 20, "bold")).pack(pady=10)
        
        # --- 1. 添加剧集区域 ---
        frame_add = tk.LabelFrame(root, text="🎬 添加新剧集", padx=10, pady=10)
        frame_add.pack(fill="x", padx=20, pady=10)
        
        tk.Label(frame_add, text="剧名:").grid(row=0, column=0, sticky="e")
        self.entry_name = tk.Entry(frame_add)
        self.entry_name.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(frame_add, text="年份:").grid(row=0, column=2, sticky="e")
        self.entry_year = tk.Entry(frame_add)
        self.entry_year.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Button(frame_add, text="添加并注册到分类", command=self.add_show, bg="#4CAF50", fg="white").grid(row=0, column=4, padx=10)
        
        # --- 2. 展示与操作区域 ---
        frame_list = tk.LabelFrame(root, text="📺 当前剧集列表", padx=10, pady=10)
        frame_list.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.text_area = tk.Text(frame_list, height=10, font=("Consolas", 11))
        self.text_area.pack(fill="both", expand=True)
        
        # --- 3. 模拟播放与删除区域 ---
        frame_actions = tk.LabelFrame(root, text="⚙️ 系统操作与级联验证", padx=10, pady=10)
        frame_actions.pack(fill="x", padx=20, pady=10)
        
        tk.Button(frame_actions, text="模拟合法播放 (200 OK)", command=lambda: self.play_media("VALID_TOKEN"), bg="#2196F3", fg="white").pack(side="left", padx=10)
        tk.Button(frame_actions, text="模拟非法播放 (401 Error)", command=lambda: self.play_media("EXPIRED_TOKEN"), bg="#FF9800", fg="white").pack(side="left", padx=10)
        tk.Button(frame_actions, text="清空系统数据 (级联删除)", command=self.purge_data, bg="#F44336", fg="white").pack(side="left", padx=10)
        
        self.update_display()

    def add_show(self):
        name = self.entry_name.get().strip()
        year_str = self.entry_year.get().strip()
        if not name or not year_str:
            messagebox.showwarning("提示", "请输入完整的剧名和年份！")
            return
            
        try:
            year = int(year_str)
            # 创建剧集并自动装配一季一集
            new_show = TVShow(name, year, "Netflix")
            season_1 = Season(1)
            ep_1 = Episode(f"{name} - 第一集", 3000)
            season_1.add_episode(ep_1)
            new_show.add_season(season_1)
            
            # 注册到 Genre（聚合/关联）
            self.genre.register_title(new_show)
            messagebox.showinfo("成功", f"成功添加并构建了 TVShow 对象：{name}")
            self.update_display()
        except ValueError:
            messagebox.showerror("格式错误", "年份必须是数字！")

    def update_display(self):
        self.text_area.delete(1.0, tk.END)
        if not self.genre.catalog_titles:
            self.text_area.insert(tk.END, "目前系统中没有任何剧集，请先添加。\n")
            return
            
        self.text_area.insert(tk.END, f"分类: {self.genre.genre_name}\n" + "-"*40 + "\n")
        for title in self.genre.catalog_titles:
            self.text_area.insert(tk.END, f"🎬 剧名: {title.name} ({title.release_year})\n")
            for season in title.seasons:
                self.text_area.insert(tk.END, f"  └── 第 {season.season_number} 季 (包含 {len(season.episodes)} 集)\n")
                for ep in season.episodes:
                    self.text_area.insert(tk.END, f"       └── {ep.episode_title} ({ep.duration_seconds}s)\n")
            self.text_area.insert(tk.END, "-"*40 + "\n")

    def play_media(self, token):
        if not self.genre.catalog_titles:
            messagebox.showwarning("提示", "系统没有数据，无法播放！")
            return
        # 随便拿一个剧来测
        target_show = self.genre.catalog_titles[0]
        success = target_show.play_media(token)
        if success:
            messagebox.showinfo("播放成功", "200 OK: 返回 HLS 播放地址。")
        else:
            messagebox.showerror("播放失败", "401 Unauthorized: Token 无效。")

    def purge_data(self):
        if not self.genre.catalog_titles:
            return
        target_show = self.genre.catalog_titles[0]
        # 触发你之前写的级联删除逻辑
        target_show.purge_tv_show_data()
        self.genre.catalog_titles.remove(target_show)
        messagebox.showinfo("内存管理", f"{target_show.name} 已触发级联删除，Season 和 Episode 已被清理。")
        self.update_display()

if __name__ == "__main__":
    root = tk.Tk()
    app = StreamyApp(root)
    root.mainloop()