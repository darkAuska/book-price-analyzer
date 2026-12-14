"""图书价格采集与分析_fy。使用 Python 3 自带的 Tkinter 运行。"""
import sys
from decimal import Decimal, ROUND_HALF_UP
import csv
import queue
import re
import threading
import tkinter as tk
from html import unescape
from statistics import mean, median
from tkinter import filedialog, messagebox, ttk
from urllib.request import urlopen

URL_fy = "https://books.toscrape.com/"
# 每条记录依次保存完整书名、整数便士、星级。离线数据取自同一首页。
SAMPLE_fy = [('A Light in the Attic', 5177, 3),
 ('Tipping the Velvet', 5374, 1),
 ('Soumission', 5010, 1),
 ('Sharp Objects', 4782, 4),
 ('Sapiens: A Brief History of Humankind', 5423, 5),
 ('The Requiem Red', 2265, 1),
 ('The Dirty Little Secrets of Getting Your Dream Job', 3334, 4),
 ('The Coming Woman: A Novel Based on the Life of the Infamous Feminist, Victoria Woodhull', 1793, 3),
 ('The Boys in the Boat: Nine Americans and Their Epic Quest for Gold at the 1936 Berlin Olympics', 2260, 4),
 ('The Black Maria', 5215, 1),
 ('Starving Hearts (Triangular Trade Trilogy, #1)', 1399, 2),
 ("Shakespeare's Sonnets", 2066, 4),
 ('Set Me Free', 1746, 5),
 ("Scott Pilgrim's Precious Little Life (Scott Pilgrim #1)", 5229, 5),
 ('Rip it Up and Start Again', 3502, 5),
 ('Our Band Could Be Your Life: Scenes from the American Indie Underground, 1981-1991', 5725, 3),
 ('Olio', 2388, 1),
 ('Mesaerion: The Best Science Fiction Stories 1800-1849', 3759, 1),
 ('Libertarianism for Beginners', 5133, 2),
 ("It's Only the Himalayas", 4517, 2)]
FONT_fy = "Microsoft YaHei UI" if sys.platform == "win32" else "Noto Sans CJK SC"
BG_fy, INK_fy, GREEN_fy = "#eff4f7", "#162f48", "#00796c"


def parse_fy(html_fy):
    """按商品卡片分隔，防止缺失字段时把相邻图书的数据拼在一起。"""
    stars_fy = "Zero One Two Three Four Five".split()
    rows_fy = {}
    for card_fy in re.findall(r'<article\b[^>]*>(.*?)</article>', html_fy, re.S):
        title_fy = re.search(r'<h3>.*?title="([^"]+)"', card_fy, re.S)
        price_fy = re.search(r'class="price_color">£(\d+\.\d{2})<', card_fy)
        rating_fy = re.search(r'class="star-rating (\w+)"', card_fy)
        link_fy = re.search(r'<h3>.*?href="([^"]+)"', card_fy, re.S)
        if not (title_fy and price_fy and rating_fy and link_fy):
            continue
        if rating_fy[1] in stars_fy[1:]:
            rows_fy[link_fy[1]] = (unescape(title_fy[1]), int(price_fy[1].replace(".", "")),
                                    stars_fy.index(rating_fy[1]))
    if not rows_fy:
        raise ValueError("没有解析到有效图书，请检查网页结构。")
    return list(rows_fy.values())


def collect_fy(out_fy):
    # 工作线程只负责网络请求和解析，通过队列交给主线程显示。
    try:
        with urlopen(URL_fy, timeout=12) as response_fy:
            out_fy.put(parse_fy(response_fy.read().decode("utf-8")))
    except Exception as error_fy:
        out_fy.put(str(error_fy))


def select_fy(rows_fy, word_fy, floor_fy, order_fy):
    result_fy = [row_fy for row_fy in rows_fy
                 if word_fy.strip().casefold() in row_fy[0].casefold() and row_fy[2] >= floor_fy]
    if order_fy:
        result_fy.sort(key=lambda item_fy: item_fy[1], reverse=order_fy == 2)
    return result_fy


def stats_fy(rows_fy):
    prices_fy = [row_fy[1] for row_fy in rows_fy]
    bins_fy = [0] * 5
    for price_fy in prices_fy:
        bins_fy[max(0, min(4, price_fy // 1000 - 1))] += 1
    values_fy = [mean(prices_fy), median(prices_fy), max(prices_fy)] if prices_fy else []
    return [str(len(rows_fy))] + (["£" + str((Decimal(str(v_fy))/100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)) for v_fy in values_fy] or ["—"]*3), bins_fy


def save_fy(path_fy, rows_fy):
    with open(path_fy, "w", encoding="utf-8-sig", newline="") as file_fy:
        writer_fy = csv.writer(file_fy)
        writer_fy.writerow(["书名", "价格（英镑）", "星级"])
        for title_fy, cents_fy, stars_fy in rows_fy:
            if title_fy.lstrip().startswith(("=", "+", "-", "@")):
                title_fy = "'" + title_fy
            writer_fy.writerow([title_fy, f"{cents_fy/100:.2f}", stars_fy])


def main_fy():
    root_fy = tk.Tk()
    root_fy.title("图书价格采集与分析_fy")
    root_fy.geometry("1180x720")
    root_fy.minsize(980, 620)
    root_fy.configure(bg=BG_fy)
    root_fy.option_add("*Font", (FONT_fy, -16))
    style_fy = ttk.Style()
    style_fy.theme_use("clam")
    style_fy.configure("Treeview", rowheight=36, font=(FONT_fy, -15),
                       foreground=INK_fy, borderwidth=0)
    style_fy.configure("Treeview.Heading", font=(FONT_fy, -15, "bold"),
                       background="#e4edf2", foreground=INK_fy, relief="flat")
    style_fy.map("Treeview", background=[("selected", GREEN_fy)])
    rows_fy = SAMPLE_fy
    current_fy = []
    out_fy = queue.Queue()
    source_fy = tk.StringVar(value="离线样本  /  20 本")
    status_fy = tk.StringVar(value="已载入首页样本。双击表格行可查看完整书名。")

    def label_fy(parent_fy, text_fy, size_fy=16, color_fy=INK_fy, bold_fy=False):
        return tk.Label(parent_fy, text=text_fy, fg=color_fy, bg=parent_fy["bg"],
                        font=(FONT_fy, -size_fy, "bold" if bold_fy else "normal"))

    def button_fy(parent_fy, text_fy, action_fy, color_fy=GREEN_fy):
        widget_fy = tk.Button(parent_fy, text=text_fy, command=action_fy, bg=color_fy,
                              fg="white", relief="flat", padx=16, pady=6, cursor="hand2",
                              activebackground="#146457", activeforeground="white", bd=0)
        widget_fy.pack(side="left", padx=5)
        return widget_fy

    def redraw_fy(event_fy=None):
        nonlocal current_fy
        current_fy = select_fy(rows_fy, search_fy.get(), stars_fy.current()+1, sort_fy.current())
        tree_fy.delete(*tree_fy.get_children())
        for i_fy, (name_fy, price_fy, star_fy) in enumerate(current_fy):
            tree_fy.insert("", "end", values=(name_fy, f"£{price_fy/100:.2f}", f"{star_fy} 星"),
                           tags=("odd" if i_fy % 2 else "even",))
        values_fy, counts_fy = stats_fy(current_fy)
        for box_fy, value_fy in zip(boxes_fy, values_fy):
            box_fy.config(text=value_fy)
        canvas_fy.delete("all")
        for i_fy, (text_fy, count_fy) in enumerate(zip(
                ["低于 20", "20 至 <30", "30 至 <40", "40 至 <50", "50 及以上"], counts_fy)):
            y_fy = 25 + i_fy*44
            canvas_fy.create_text(4, y_fy, text=text_fy, anchor="w", fill=INK_fy)
            canvas_fy.create_rectangle(100, y_fy-7, 264, y_fy+7, fill="#edf2f5", width=0)
            if count_fy:
                canvas_fy.create_rectangle(100, y_fy-7, 100+164*count_fy/max(counts_fy),
                                           y_fy+7, fill=GREEN_fy, width=0)
            canvas_fy.create_text(298, y_fy, text=str(count_fy), anchor="e", fill=INK_fy)
        export_fy.config(state="normal" if current_fy else "disabled")
        status_fy.set(f"当前显示 {len(current_fy)} / {len(rows_fy)} 本   ·   双击查看完整书名"
                      if current_fy else "没有匹配结果，请调整条件或点击重置。")

    def reset_fy():
        search_fy.delete(0, "end")
        stars_fy.current(0)
        sort_fy.current(0)
        redraw_fy()

    def sample_fy():
        nonlocal rows_fy
        rows_fy = SAMPLE_fy
        source_fy.set("离线样本  /  20 本")
        reset_fy()

    def poll_fy():
        nonlocal rows_fy
        try:
            result_fy = out_fy.get_nowait()
        except queue.Empty:
            root_fy.after(100, poll_fy)
            return
        online_fy.config(state="normal")
        offline_fy.config(state="normal")
        if isinstance(result_fy, str):
            status_fy.set("采集失败，已保留原数据。可使用离线样本。")
            messagebox.showwarning("采集失败", result_fy)
        else:
            rows_fy = result_fy
            source_fy.set(f"在线采集  /  {len(rows_fy)} 本")
            reset_fy()

    def fetch_fy():
        online_fy.config(state="disabled")
        offline_fy.config(state="disabled")
        status_fy.set("正在读取 books.toscrape.com 首页…")
        threading.Thread(target=collect_fy, args=(out_fy,), daemon=True).start()
        poll_fy()

    def write_fy():
        path_fy = filedialog.asksaveasfilename(title="导出当前结果", defaultextension=".csv",
                  initialfile="books_fy.csv", filetypes=[("CSV", "*.csv")])
        if path_fy:
            try:
                save_fy(path_fy, current_fy)
                status_fy.set(f"已导出 {len(current_fy)} 条记录   ·   {path_fy}")
            except OSError as error_fy:
                messagebox.showerror("无法写入", str(error_fy))

    def detail_fy(event_fy):
        item_fy = tree_fy.identify_row(event_fy.y)
        if item_fy:
            messagebox.showinfo("图书详情", "\n".join(tree_fy.item(item_fy, "values")))

    header_fy = tk.Frame(root_fy, bg=INK_fy)
    header_fy.pack(fill="x")
    label_fy(header_fy, "图书价格采集与分析_fy", 25, "white", True).pack(side="left", padx=24, pady=17)
    label_fy(header_fy, "BOOKS TO SCRAPE   /   首页", 14, "#a7ced6").pack(side="left")
    actions_fy = tk.Frame(header_fy, bg=INK_fy)
    actions_fy.pack(side="right", padx=18)
    online_fy = button_fy(actions_fy, "在线采集", fetch_fy)
    offline_fy = button_fy(actions_fy, "离线样本", sample_fy, "#35536e")
    metrics_fy = tk.Frame(root_fy, bg=BG_fy)
    metrics_fy.pack(fill="x", padx=18, pady=16)
    boxes_fy = []
    for title_fy in ["图书数量（本）", "平均价格", "价格中位数", "最高价格"]:
        card_fy = tk.Frame(metrics_fy, bg="white")
        card_fy.pack(side="left", fill="both", expand=True, padx=6)
        label_fy(card_fy, title_fy, 15, "#536b80").pack(anchor="w", padx=18, pady=(10, 0))
        box_fy = label_fy(card_fy, "", 27, GREEN_fy, True)
        box_fy.pack(anchor="w", padx=18, pady=(0, 9))
        boxes_fy.append(box_fy)
    bar_fy = tk.Frame(root_fy, bg=BG_fy)
    bar_fy.pack(fill="x", padx=24, pady=(0, 15))
    label_fy(bar_fy, "书名").pack(side="left")
    search_fy = ttk.Entry(bar_fy, width=19)
    search_fy.pack(side="left", padx=10, ipady=4)
    search_fy.bind("<KeyRelease>", redraw_fy)

    def combo_fy(options_fy):
        field_fy = ttk.Combobox(bar_fy, state="readonly", values=options_fy, width=12)
        field_fy.pack(side="left", padx=6, ipady=4)
        field_fy.bind("<<ComboboxSelected>>", redraw_fy)
        return field_fy

    stars_fy = combo_fy(["全部星级", "二星及以上", "三星及以上", "四星及以上", "仅五星"])
    sort_fy = combo_fy(["网页顺序", "价格从低到高", "价格从高到低"])
    button_fy(bar_fy, "重置", reset_fy, "#39566e")
    export_fy = button_fy(bar_fy, "导出 CSV", write_fy)
    tk.Label(root_fy, textvariable=status_fy, bg=BG_fy, fg="#425c72").pack(side="bottom", anchor="w", padx=24, pady=12)
    body_fy = tk.Frame(root_fy, bg=BG_fy)
    body_fy.pack(fill="both", expand=True, padx=24)
    right_fy = tk.Frame(body_fy, bg="white")
    right_fy.pack(side="right", fill="y", padx=(16, 0))
    label_fy(right_fy, "价格分布", 20, INK_fy, True).pack(anchor="w", padx=18, pady=(16, 0))
    label_fy(right_fy, "价格区间（英镑）                         本数", 14, "#536b80").pack(anchor="w", padx=18)
    canvas_fy = tk.Canvas(right_fy, width=310, height=228, bg="white", highlightthickness=0)
    canvas_fy.pack(padx=16)
    tk.Label(right_fy, textvariable=source_fy, bg="#def4ee", fg=GREEN_fy, padx=12, pady=5).pack(anchor="w", padx=18)
    tree_fy = ttk.Treeview(body_fy, columns=("title", "price", "stars"), show="headings")
    for key_fy, caption_fy, width_fy in [("title", "书名", 350), ("price", "价格", 102), ("stars", "星级", 76)]:
        tree_fy.heading(key_fy, text=caption_fy)
        tree_fy.column(key_fy, width=width_fy, stretch=key_fy=="title", anchor="w" if key_fy=="title" else "center")
    tree_fy.tag_configure("odd", background="#f6fafb")
    scroll_fy = ttk.Scrollbar(body_fy, command=tree_fy.yview)
    scroll_fy.pack(side="right", fill="y")
    tree_fy.configure(yscrollcommand=scroll_fy.set)
    tree_fy.pack(fill="both", expand=True)
    tree_fy.bind("<Double-1>", detail_fy)
    sample_fy()
    root_fy.mainloop()


if __name__ == "__main__":
    main_fy()
