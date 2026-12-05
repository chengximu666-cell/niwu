# app.py
import flet as ft
from src.interview.selection import get_directions, get_tracks, get_positions, JobSelection
from src.interview.controller import InterviewController
from src.interview.career_controller import CareerExplorerController
from src.interview.evaluator import run_evaluation
from src.interview.report import generate_html_report
from src.wrong_book import save_threshold, get_threshold
import threading
import traceback

COLOR_BG = "#F8FAFC"           
COLOR_NAV = "#FFFFFF"          
COLOR_TEXT_MAIN = "#0F172A"    
COLOR_TEXT_SUB = "#64748B"     
COLOR_BORDER = "#E2E8F0"       
COLOR_ACCENT = "#E6612A"       

CARD_YELLOW = "#F7C242"        
CARD_GREEN = "#1C5A50"         
CARD_BLUE = "#3B82F6"          

STAGES = [
    "自我介绍", "自我认知问题", "STAR经历深挖题", "岗位行业认知题", 
    "专业实操题", "职业规划&稳定性题", "压力思辨题", "候选人反问环节"
]

def main(page: ft.Page):
    page.title = "AI 模拟面试系统"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = COLOR_BG
    page.window_width = 1280
    page.window_height = 850
    page.padding = 0

    direction, track, position = None, None, None
    controller = None
    career_controller = None

    def render_home():
        current_threshold = get_threshold()
        
        def on_threshold_change(e):
            val = int(e.control.value)
            threshold_text.value = f"低于 {val} 分记入错题本"
            save_threshold(val)
            page.update()

        threshold_text = ft.Text(f"低于 {current_threshold} 分记入错题本", size=12, color=COLOR_TEXT_SUB)
        threshold_slider = ft.Slider(min=0, max=100, divisions=10, value=current_threshold, active_color=COLOR_ACCENT, on_change=on_threshold_change)

        def nav_link(label, action):
            txt = ft.Text(label, size=13, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_SUB)
            def hover(e):
                txt.color = COLOR_TEXT_MAIN if e.data == "true" else COLOR_TEXT_SUB
                txt.update()
            return ft.Container(content=txt, on_click=action, on_hover=hover, padding=ft.padding.symmetric(horizontal=6, vertical=6))

        navbar = ft.Container(
            content=ft.Row([
                ft.Image(src="logo.png", height=38, fit=ft.ImageFit.CONTAIN),
                ft.Row([
                    nav_link("全真模拟", lambda e: render_step_1("full")),
                    nav_link("专项训练", lambda e: render_step_1("specialized")),
                    nav_link("职业探索", lambda e: start_career_explore()),
                ], spacing=34),
                ft.Container(content=ft.Row([
                    ft.Text("立即体验", size=12, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_SUB),
                    ft.Icon(ft.icons.ARROW_CIRCLE_RIGHT_OUTLINED, color=COLOR_TEXT_MAIN, size=24)
                ], spacing=10), on_click=lambda e: render_step_1("full"), padding=6)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=ft.padding.symmetric(horizontal=60, vertical=20), bgcolor=COLOR_NAV, border=ft.border.only(bottom=ft.BorderSide(1, COLOR_BORDER)), width=1280, height=80
        )

        left_panel = ft.Container(
            width=380, height=650, padding=ft.padding.only(left=20, top=40),
            content=ft.Column([
                ft.Row([ft.Icon(ft.icons.CIRCLE, color=CARD_YELLOW, size=12), ft.Text("你的专属 AI 面试指南", size=14, color=COLOR_TEXT_SUB)]),
                ft.Container(height=20),
                ft.Text("模拟\n面试", size=80, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                ft.Container(height=20),
                ft.Text("开启你的专属 AI 面试训练\n解锁职场自信与卓越表现", size=16, color=COLOR_TEXT_SUB),
                ft.Container(expand=True), 
                ft.Image(src="1.png", width=280, fit=ft.ImageFit.CONTAIN),
                ft.Container(height=20),
                ft.Container(content=ft.Row([ft.Row([ft.Icon(ft.icons.STAR, color=CARD_YELLOW, size=16), ft.Text("5.0", size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN)], spacing=4), ft.Container(width=15), ft.Row([ft.CircleAvatar(radius=16, bgcolor="#E2E8F0", content=ft.Icon(ft.icons.PERSON, size=16, color=COLOR_TEXT_SUB)), ft.Text("高评分\nAI 反馈", size=10, color=COLOR_TEXT_SUB)])]), padding=ft.padding.only(bottom=30))
            ])
        )

        w_card = 640
        h_card = 150 
        w_img = 160

        def make_horizontal_card(idx, title, desc, color, icon, on_click):
            def on_hover(e): 
                e.control.border = ft.border.all(2, color) if e.data == "true" else ft.border.all(1, COLOR_BORDER)
                e.control.update()
            return ft.Container(
                content=ft.Row([
                    ft.Container(
                        content=ft.Column([
                            ft.Row([ft.Text(idx, size=24, weight=ft.FontWeight.W_900, color=color), ft.Text(title, size=24, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN)], spacing=15, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                            ft.Text(desc, size=13, color=COLOR_TEXT_SUB), 
                            ft.Container(expand=True),
                            ft.Row([ft.Text("进入模式 →", size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN)])
                        ], spacing=5),
                        width=w_card - w_img, padding=ft.padding.symmetric(horizontal=30, vertical=20)
                    ),
                    ft.Container(content=ft.Icon(icon, size=60, color="#FFF"), bgcolor=color, width=w_img, height=h_card, alignment=ft.alignment.center)
                ], spacing=0, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor=COLOR_NAV, width=w_card, height=h_card, border_radius=20, border=ft.border.all(1, COLOR_BORDER), 
                clip_behavior=ft.ClipBehavior.HARD_EDGE, on_click=on_click, ink=True, on_hover=on_hover, 
                shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.colors.with_opacity(0.04, ft.colors.BLACK), offset=ft.Offset(0, 8))
            )

        card_full = make_horizontal_card("01", "全真模拟", "完整8阶段沉浸式面试", CARD_YELLOW, ft.icons.SPEAKER_NOTES_ROUNDED, lambda e: render_step_1("full"))
        card_special = make_horizontal_card("02", "专项训练", "特定薄弱环节单点突破", CARD_GREEN, ft.icons.TRACK_CHANGES, lambda e: render_step_1("specialized"))
        card_explore = make_horizontal_card("03", "职业探索", "不知道适合什么岗位？测测你的匹配度", CARD_BLUE, ft.icons.EXPLORE, lambda e: start_career_explore())

        cards_col = ft.Column([card_full, card_special, card_explore], spacing=20, alignment=ft.MainAxisAlignment.CENTER)

        threshold_container = ft.Container(
            content=ft.Column([threshold_text, threshold_slider], spacing=0), 
            padding=ft.padding.symmetric(horizontal=30, vertical=10), 
            bgcolor=COLOR_NAV, border_radius=16, border=ft.border.all(1, COLOR_BORDER), 
            width=w_card, 
            shadow=ft.BoxShadow(spread_radius=1, blur_radius=10, color=ft.colors.with_opacity(0.03, ft.colors.BLACK), offset=ft.Offset(0, 4))
        )

        right_grid = ft.Column([cards_col, threshold_container], spacing=30, width=w_card, height=650, alignment=ft.MainAxisAlignment.CENTER)

        def side_btn(icon, label, action=None, accent=False):
            return ft.Column([
                ft.IconButton(icon, icon_color="#FFFFFF" if accent else COLOR_TEXT_MAIN, bgcolor=COLOR_ACCENT if accent else "#F1F5F9",
                              icon_size=20, on_click=action, tooltip=label),
                ft.Text(label, size=10, color=COLOR_TEXT_MAIN if accent else COLOR_TEXT_SUB, weight=ft.FontWeight.BOLD if accent else None),
            ], spacing=2, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        sidebar = ft.Container(
            content=ft.Column([
                side_btn(ft.icons.MENU_BOOK_ROUNDED, "错题本", lambda e: render_wrong_book(), accent=True),
                side_btn(ft.icons.INSIGHTS_ROUNDED, "分析报告", lambda e: render_reports(), accent=True),
                ft.Container(width=30, height=1, bgcolor=COLOR_BORDER, margin=ft.margin.symmetric(vertical=6)),
                side_btn(ft.icons.IOS_SHARE, "分享"),
                side_btn(ft.icons.FAVORITE_BORDER, "收藏"),
                ft.Container(expand=True), ft.IconButton(ft.icons.APPS, icon_color="#FFF", bgcolor=COLOR_TEXT_MAIN, icon_size=24)
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            padding=ft.padding.symmetric(vertical=24),
            width=70, height=550, margin=ft.margin.only(top=40, right=20), 
            bgcolor=COLOR_NAV, border_radius=35, 
            shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.colors.with_opacity(0.05, ft.colors.BLACK), offset=ft.Offset(0, 4))
        )

        main_layout = ft.Row([left_panel, right_grid, sidebar], width=1280, height=680, alignment=ft.MainAxisAlignment.CENTER, spacing=60)

        page.controls.clear()
        page.add(ft.Column([navbar, main_layout], spacing=0, width=1280, height=850))
        page.update()

    # ==========================================================
    # 通用组件：页头 / 面包屑 / 步骤条
    # ==========================================================
    def soft_shadow(alpha=0.04, blur=15, dy=8):
        return ft.BoxShadow(spread_radius=1, blur_radius=blur, color=ft.colors.with_opacity(alpha, ft.colors.BLACK), offset=ft.Offset(0, dy))

    def app_header(crumbs, back_action=None, right=None):
        """内页页头（沿用原版样式）：左侧返回、中间标题、右侧可选内容"""
        title = crumbs[-1] if crumbs else ""
        back_btn = ft.IconButton(ft.icons.ARROW_BACK, icon_color=COLOR_TEXT_MAIN, on_click=back_action, tooltip="返回") if back_action else ft.Container(width=48)
        return ft.Container(
            content=ft.Stack([
                ft.Container(content=ft.Text(title, size=22, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN), alignment=ft.alignment.center),
                ft.Container(content=ft.Row([back_btn, right or ft.Container(width=48)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                            vertical_alignment=ft.CrossAxisAlignment.CENTER), alignment=ft.alignment.center),
            ]),
            padding=ft.padding.symmetric(horizontal=60, vertical=14), bgcolor=COLOR_NAV,
            border=ft.border.only(bottom=ft.BorderSide(1, COLOR_BORDER)), height=76,
        )

    def render_top_bar(title, back_action=None):
        # 兼容旧调用
        return app_header([title], back_action=back_action)

    def mode_pill(mode):
        label, bg, fg = {"full": ("全真模拟", CARD_YELLOW, "#000000"),
                         "specialized": ("专项训练", CARD_GREEN, "#FFFFFF"),
                         "career": ("职业探索", CARD_BLUE, "#FFFFFF")}[mode]
        return ft.Container(content=ft.Text(label, size=12, weight=ft.FontWeight.BOLD, color=fg),
                            bgcolor=bg, padding=ft.padding.symmetric(horizontal=12, vertical=5), border_radius=20)

    def step_indicator(current):
        """三级选岗是真实的先后流程，用步骤条表达位置"""
        names = ["选择方向", "选择赛道", "选择职位"]
        items = []
        for i, n in enumerate(names):
            if i < current:
                dot = ft.Container(content=ft.Icon(ft.icons.CHECK_ROUNDED, size=14, color="#FFFFFF"), bgcolor=CARD_GREEN,
                                   width=26, height=26, border_radius=13, alignment=ft.alignment.center)
                color = COLOR_TEXT_SUB
            elif i == current:
                dot = ft.Container(content=ft.Text(str(i + 1), size=12, weight=ft.FontWeight.W_900, color="#000000"), bgcolor=CARD_YELLOW,
                                   width=26, height=26, border_radius=13, alignment=ft.alignment.center)
                color = COLOR_TEXT_MAIN
            else:
                dot = ft.Container(content=ft.Text(str(i + 1), size=12, weight=ft.FontWeight.BOLD, color="#94A3B8"),
                                   border=ft.border.all(1.5, "#CBD5E1"), width=26, height=26, border_radius=13, alignment=ft.alignment.center)
                color = "#94A3B8"
            items.append(ft.Row([dot, ft.Text(n, size=13, weight=ft.FontWeight.BOLD, color=color)], spacing=8))
            if i < len(names) - 1:
                items.append(ft.Container(width=36, height=2, bgcolor=CARD_GREEN if i < current else COLOR_BORDER, border_radius=1))
        return ft.Row(items, spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    # ==========================================================
    # 三级选岗页
    # ==========================================================
    def create_grid_card(title, index_str, color, on_click):
        text_color = "#000000" if color == CARD_YELLOW else "#FFFFFF"
        arrow = ft.Container(content=ft.Icon(ft.icons.ARROW_FORWARD_ROUNDED, color=COLOR_TEXT_SUB, size=16),
                             width=32, height=32, border_radius=16, bgcolor="#F1F5F9", alignment=ft.alignment.center,
                             animate=ft.animation.Animation(200, ft.AnimationCurve.EASE_OUT))

        def on_hover(e):
            hovering = e.data == "true"
            e.control.border = ft.border.all(2, color) if hovering else ft.border.all(1, COLOR_BORDER)
            arrow.bgcolor = color if hovering else "#F1F5F9"
            arrow.content.color = text_color if hovering else COLOR_TEXT_SUB
            e.control.update()

        return ft.Container(
            content=ft.Column([
                ft.Container(content=ft.Text(index_str, size=20, weight=ft.FontWeight.W_900, color=text_color), bgcolor=color,
                             width=48, height=48, border_radius=14, alignment=ft.alignment.center),
                ft.Container(expand=True),
                ft.Row([ft.Text(title, size=20, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN, expand=True), arrow],
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ]),
            bgcolor=COLOR_NAV, width=340, height=170, padding=26, border_radius=22, border=ft.border.all(1, COLOR_BORDER),
            on_click=on_click, ink=True, on_hover=on_hover, shadow=soft_shadow(0.03, 15, 4),
        )

    def render_grid_page(title, items, color, back_action, on_click_action, bg_img, step=0, crumbs=None, subtitle=""):
        cards = [create_grid_card(item, f"{i+1:02d}", color, lambda e, val=item: on_click_action(val)) for i, item in enumerate(items)]
        grid = ft.Row(cards, wrap=True, spacing=24, run_spacing=24, width=340 * 3 + 24 * 2)
        heading = ft.Row([
            ft.Column([
                ft.Text(title, size=40, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                ft.Text(subtitle, size=15, color=COLOR_TEXT_SUB),
            ], spacing=6),
            ft.Image(src=bg_img, height=130, fit=ft.ImageFit.CONTAIN),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.END, width=340 * 3 + 24 * 2)
        body = ft.Column([
            ft.Container(height=8), step_indicator(step), ft.Container(height=4), heading, ft.Container(height=8), grid, ft.Container(height=40),
        ], spacing=16, horizontal_alignment=ft.CrossAxisAlignment.START)
        page.controls.clear()
        page.add(ft.Column([
            app_header(crumbs or [title], back_action=back_action),
            ft.Container(content=ft.Column([ft.Row([body], alignment=ft.MainAxisAlignment.CENTER)], scroll=ft.ScrollMode.AUTO),
                         padding=ft.padding.only(top=24, left=40, right=40), expand=True),
        ], spacing=0, expand=True))
        page.update()

    def mode_name(mode):
        return "全真模拟" if mode == "full" else "专项训练"

    def render_step_1(mode):
        nonlocal direction, track, position
        direction = track = position = None
        def on_click(val):
            nonlocal direction
            direction = val
            prepare_step_2(mode)
        render_grid_page("你想面哪个方向？", get_directions(), CARD_YELLOW, lambda e: render_home(), on_click, "2.png",
                         step=0, crumbs=[mode_name(mode)], subtitle="先选大方向，下一步细化到具体赛道和职位")

    def prepare_step_2(mode):
        nonlocal track, position
        track = position = None
        def on_click(val):
            nonlocal track
            track = val
            prepare_step_3(mode)
        render_grid_page("选择细分赛道", get_tracks(direction), CARD_GREEN, lambda e: render_step_1(mode), on_click, "3.png",
                         step=1, crumbs=[mode_name(mode), direction], subtitle=f"「{direction}」下共有 {len(get_tracks(direction))} 个赛道")

    def prepare_step_3(mode):
        nonlocal position
        position = None
        def on_click(val):
            nonlocal position
            position = val
            if mode == "full": start_interview(position, "full")
            else: spec_settings(position)
        hint = "选定后将直接开始 8 个环节的完整面试" if mode == "full" else "选定后设置训练环节和题量"
        render_grid_page("选择目标职位", get_positions(direction, track), COLOR_ACCENT, lambda e: prepare_step_2(mode), on_click, "4.png",
                         step=2, crumbs=[mode_name(mode), direction, track], subtitle=hint)

    # ==========================================================
    # 专项训练配置页
    # ==========================================================
    def spec_settings(selected_position):
        nonlocal position
        position = selected_position
        state = {"stage": STAGES[0]}
        chips = []

        def paint_chips():
            for c in chips:
                on = c.data == state["stage"]
                c.bgcolor = CARD_GREEN if on else COLOR_NAV
                c.border = ft.border.all(1, CARD_GREEN if on else COLOR_BORDER)
                c.content.color = "#FFFFFF" if on else COLOR_TEXT_MAIN

        def pick(e):
            state["stage"] = e.control.data
            paint_chips()
            page.update()

        for i, s in enumerate(STAGES):
            chips.append(ft.Container(content=ft.Text(s, size=14, weight=ft.FontWeight.BOLD), data=s, on_click=pick, ink=True,
                                      padding=ft.padding.symmetric(horizontal=16, vertical=10), border_radius=12))
        paint_chips()

        count_label = ft.Text("10 题", size=28, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN)
        def on_count(e):
            count_label.value = f"{int(e.control.value)} 题"
            page.update()
        count_slider = ft.Slider(min=1, max=30, divisions=29, value=10, active_color=COLOR_ACCENT, inactive_color="#F1F5F9", on_change=on_count)

        def start_spec(e):
            start_interview(selected_position, "specialized", state["stage"], int(count_slider.value))

        left = ft.Container(
            content=ft.Column([
                mode_pill("specialized"),
                ft.Container(height=12),
                ft.Text(selected_position, size=34, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                ft.Text(f"{direction} · {track}", size=14, color=COLOR_TEXT_SUB),
                ft.Container(expand=True),
                ft.Image(src="2.png", width=300, fit=ft.ImageFit.CONTAIN),
            ]),
            width=380, padding=40, bgcolor=COLOR_BG, border=ft.border.only(right=ft.BorderSide(1, COLOR_BORDER)),
            border_radius=ft.border_radius.only(top_left=24, bottom_left=24),
        )
        right = ft.Container(
            content=ft.Column([
                ft.Text("练哪个环节", size=18, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                ft.Text("只从这个环节的题库里抽题", size=13, color=COLOR_TEXT_SUB),
                ft.Container(height=6),
                ft.Row(chips, wrap=True, spacing=10, run_spacing=10),
                ft.Container(height=24),
                ft.Row([ft.Column([ft.Text("题量", size=18, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                                   ft.Text("题库不足时按实际题数出题", size=13, color=COLOR_TEXT_SUB)], spacing=2), count_label],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                count_slider,
                ft.Container(expand=True),
                ft.ElevatedButton(content=ft.Row([ft.Text("开始专项训练", size=16, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                                                  ft.Icon(ft.icons.ARROW_FORWARD_ROUNDED, color="#FFFFFF", size=18)],
                                                 alignment=ft.MainAxisAlignment.CENTER, spacing=8),
                                  bgcolor=COLOR_ACCENT, height=54, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14), elevation=0),
                                  on_click=start_spec),
            ], spacing=8),
            width=560, padding=40,
        )
        card = ft.Container(content=ft.Row([left, right], spacing=0, vertical_alignment=ft.CrossAxisAlignment.STRETCH), height=520, width=942,
                            bgcolor=COLOR_NAV, border_radius=24, border=ft.border.all(1, COLOR_BORDER), shadow=soft_shadow(0.05, 20, 10))
        page.controls.clear()
        page.add(ft.Column([
            app_header(["专项训练", direction, track, selected_position], back_action=lambda e: prepare_step_3("specialized")),
            ft.Container(content=card, alignment=ft.alignment.center, expand=True),
        ], spacing=0, expand=True))
        page.update()

    # ==========================================================
    # AI 对话页（参考 Perplexity）：左侧导航轨 + 居中对话流 + 右侧进度栏
    # ==========================================================
    import re as _re
    import time as _time
    THREAD_W = 760
    chat_meta = {"mode": "full", "agent": "AI 面试官", "report_url": None, "awaiting_start": False,
                 "input_mode": "text", "listening": False, "attach": None}
    chat_list = ft.ListView(expand=True, spacing=28, padding=ft.padding.only(left=24, right=24, top=36, bottom=16), auto_scroll=True)
    input_box = ft.TextField(hint_text="输入你的回答…", expand=True, border=ft.InputBorder.NONE, color=COLOR_TEXT_MAIN, text_size=15,
                             hint_style=ft.TextStyle(color="#94A3B8"), multiline=True, shift_enter=True, min_lines=2, max_lines=7,
                             content_padding=ft.padding.only(left=6, right=6, top=6, bottom=4), on_submit=lambda e: send_msg(None), disabled=True)
    send_btn = ft.IconButton(icon=ft.icons.ARROW_UPWARD_ROUNDED, icon_color="#FFFFFF", icon_size=20, bgcolor=COLOR_ACCENT, width=40, height=40,
                             style=ft.ButtonStyle(shape=ft.CircleBorder()), on_click=lambda e: send_msg(None), disabled=True, tooltip="发送")
    side_panel = ft.Container(width=300, bgcolor=COLOR_NAV, border=ft.border.only(left=ft.BorderSide(1, COLOR_BORDER)),
                              padding=ft.padding.symmetric(horizontal=24, vertical=28))
    composer = ft.Container(padding=ft.padding.only(left=24, right=24, bottom=22, top=8))

    def centered(ctrl):
        return ft.Row([ft.Container(content=ctrl, width=THREAD_W)], alignment=ft.MainAxisAlignment.CENTER)

    def est_width(text, size=15, cap=560):
        longest = max((sum(size if ord(ch) > 255 else size * 0.56 for ch in line) for line in text.split("\n")), default=0)
        return int(min(cap, max(40, longest * 1.12 + 16)))

    def avatar(icon=ft.icons.AUTO_AWESOME, bg=None, size=30):
        return ft.Container(content=ft.Icon(icon, size=size * 0.5, color="#FFFFFF"), bgcolor=bg or COLOR_ACCENT,
                            width=size, height=size, border_radius=size / 2, alignment=ft.alignment.center)

    def agent_color():
        return CARD_BLUE if chat_meta["mode"] == "career" else COLOR_ACCENT

    def question_card(tag, body):
        """【环节】+ 题干：用浅黄底卡片突出当前要回答的题目"""
        return ft.Container(
            content=ft.Column([
                ft.Row([ft.Icon(ft.icons.HELP_OUTLINE_ROUNDED, size=15, color="#8A5A00"),
                        ft.Text(tag, size=12, weight=ft.FontWeight.BOLD, color="#8A5A00")], spacing=6),
                ft.Text(body.strip(), size=17, weight=ft.FontWeight.W_600, color=COLOR_TEXT_MAIN, selectable=True,
                        style=ft.TextStyle(height=1.6)),
            ], spacing=10, tight=True),
            bgcolor="#FEF6E4", border=ft.border.all(1, "#F8DFA0"), padding=ft.padding.symmetric(horizontal=20, vertical=16), border_radius=16,
        )

    def ai_blocks(text):
        blocks = []
        for seg in [s for s in text.split("\n\n") if s.strip()]:
            m = _re.match(r"^\s*【(.+?)】\s*\n?(.*)$", seg, _re.S)
            if m and m.group(2).strip():
                blocks.append(question_card(m.group(1), m.group(2)))
            else:
                blocks.append(ft.Text(seg.strip(), size=16, color=COLOR_TEXT_MAIN, selectable=True, style=ft.TextStyle(height=1.75)))
        return blocks or [ft.Text("（空消息）", size=15, color=COLOR_TEXT_SUB)]

    def copy_text(text):
        page.set_clipboard(text)
        page.open(ft.SnackBar(ft.Text("已复制"), duration=1200))

    def add_message(text, is_user=False):
        safe_text = text if text.strip() else "（空消息）"
        if is_user:
            bubble = ft.Container(
                content=ft.Text(safe_text, size=15, color=COLOR_TEXT_MAIN, selectable=True, width=est_width(safe_text, cap=520), style=ft.TextStyle(height=1.6)),
                bgcolor="#EEF1F5", padding=ft.padding.symmetric(horizontal=18, vertical=12), border_radius=20)
            chat_list.controls.append(centered(ft.Row([bubble], alignment=ft.MainAxisAlignment.END)))
        else:
            head = ft.Row([avatar(bg=agent_color()), ft.Text(chat_meta["agent"], size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN)],
                          spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            tools = ft.Row([
                ft.IconButton(ft.icons.CONTENT_COPY_ROUNDED, icon_size=16, icon_color="#94A3B8", tooltip="复制", on_click=lambda e, t=safe_text: copy_text(t)),
                ft.IconButton(ft.icons.THUMB_UP_OFF_ALT_ROUNDED, icon_size=16, icon_color="#94A3B8", tooltip="有帮助"),
            ], spacing=0)
            body = ft.Container(content=ft.Column(ai_blocks(safe_text) + [tools], spacing=14, tight=True), padding=ft.padding.only(left=40))
            chat_list.controls.append(centered(ft.Column([head, body], spacing=8, tight=True)))
        page.update()

    def show_typing():
        dots = [ft.Container(width=7, height=7, border_radius=4, bgcolor=agent_color(), opacity=0.25, animate_opacity=250) for _ in range(3)]
        inner = ft.Column([
            ft.Row([avatar(bg=agent_color()), ft.Text(chat_meta["agent"], size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN)], spacing=10),
            ft.Container(content=ft.Row([ft.Row(dots, spacing=5, tight=True), ft.Text("正在思考", size=13, color=COLOR_TEXT_SUB)], spacing=10),
                         padding=ft.padding.only(left=40, top=4)),
        ], spacing=8, tight=True)
        row = centered(inner)
        chat_list.controls.append(row)
        page.update()

        def pulse():
            i = 0
            while row in chat_list.controls:
                for k, d in enumerate(dots):
                    d.opacity = 1.0 if k == i % 3 else 0.25
                try:
                    inner.update()
                except Exception:
                    break
                i += 1
                _time.sleep(0.35)
        threading.Thread(target=pulse, daemon=True).start()
        return row

    def side_title(mode, title, sub):
        return ft.Column([mode_pill(mode), ft.Container(height=6),
                          ft.Text(title, size=24, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                          ft.Text(sub, size=13, color=COLOR_TEXT_SUB)], spacing=4)

    def refresh_interview_side():
        if not controller: return
        qs, idx = controller.questions, controller.q_index
        total = len(qs)
        done = idx >= total
        stages, counts, first_idx = [], {}, {}
        for i, q in enumerate(qs):
            if q.category not in counts:
                stages.append(q.category); counts[q.category] = 0; first_idx[q.category] = i
            counts[q.category] += 1
        rows = []
        for s in stages:
            start, end = first_idx[s], first_idx[s] + counts[s]
            if done or idx >= end:
                dot = ft.Container(content=ft.Icon(ft.icons.CHECK_ROUNDED, size=12, color="#FFFFFF"), bgcolor=CARD_GREEN,
                                   width=20, height=20, border_radius=10, alignment=ft.alignment.center)
                fg, wt, bg = COLOR_TEXT_SUB, ft.FontWeight.W_500, None
            elif start <= idx < end:
                dot = ft.Container(width=20, height=20, border_radius=10, bgcolor=CARD_YELLOW, border=ft.border.all(4, "#FDE9B5"))
                fg, wt, bg = COLOR_TEXT_MAIN, ft.FontWeight.BOLD, "#FEF6E4"
            else:
                dot = ft.Container(width=20, height=20, border_radius=10, border=ft.border.all(1.5, "#CBD5E1"))
                fg, wt, bg = "#94A3B8", ft.FontWeight.W_500, None
            rows.append(ft.Container(content=ft.Row([dot, ft.Text(s, size=14, weight=wt, color=fg, expand=True),
                                                     ft.Text(f"{counts[s]} 题", size=12, color=fg)], spacing=12),
                                     bgcolor=bg, padding=ft.padding.symmetric(horizontal=10, vertical=9), border_radius=10))
        frac = 1.0 if done else idx / max(total, 1)
        progress = ft.Column([
            ft.Row([ft.Text("已完成" if done else f"第 {idx + 1} 题", size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                    ft.Text(f"共 {total} 题", size=13, color=COLOR_TEXT_SUB)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Stack([ft.Container(width=252, height=8, bgcolor="#F1F5F9", border_radius=4),
                      ft.Container(width=max(8, int(252 * frac)), height=8, bgcolor=COLOR_ACCENT, border_radius=4,
                                   animate=ft.animation.Animation(500, ft.AnimationCurve.EASE_OUT))]),
        ], spacing=10)
        sub = f"{direction} · {track}"
        side_panel.content = ft.Column([
            side_title(controller.mode, position, sub),
            ft.Container(height=14), progress, ft.Container(height=14),
            ft.Text("面试环节", size=13, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_SUB),
            ft.Column(rows, spacing=2, scroll=ft.ScrollMode.AUTO, expand=True),
            ft.Container(content=ft.Row([ft.Icon(ft.icons.LIGHTBULB_OUTLINE, size=16, color=CARD_GREEN),
                                         ft.Text("面试官会根据回答追问，每题最多追问 5 轮。", size=12, color=COLOR_TEXT_SUB, expand=True)],
                                        spacing=8, vertical_alignment=ft.CrossAxisAlignment.START),
                         bgcolor="#F1F5F9", padding=12, border_radius=12),
        ], spacing=6, expand=True)

    # ---------- 输入区：文字 / 语音 两种方式 ----------
    voice_bars = [ft.Container(width=4, height=8, border_radius=2, bgcolor=COLOR_ACCENT, animate_size=160) for _ in range(24)]
    voice_label = ft.Text("点击右侧麦克风开始说话", size=13, color=COLOR_TEXT_SUB)
    voice_timer = ft.Text("00:00", size=13, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_SUB)
    mic_big = ft.IconButton(ft.icons.MIC_ROUNDED, icon_size=22, icon_color="#FFFFFF", bgcolor=COLOR_ACCENT, width=44, height=44,
                            style=ft.ButtonStyle(shape=ft.CircleBorder()), tooltip="开始 / 结束录音", on_click=lambda e: toggle_listen())

    def start_listen():
        import random
        chat_meta["listening"] = True
        mic_big.icon = ft.icons.STOP_ROUNDED; mic_big.bgcolor = "#DC2626"
        voice_label.value = "正在聆听…再点一次结束"; voice_label.color = COLOR_TEXT_MAIN
        voice_timer.color = "#DC2626"
        t0 = _time.time()
        def anim():
            while chat_meta["listening"]:
                for b in voice_bars: b.height = random.randint(6, 34)
                sec = int(_time.time() - t0); voice_timer.value = f"{sec // 60:02d}:{sec % 60:02d}"
                try: composer.update()
                except Exception: break
                _time.sleep(0.16)
        threading.Thread(target=anim, daemon=True).start()
        page.update()

    def stop_listen():
        chat_meta["listening"] = False
        for b in voice_bars: b.height = 8
        mic_big.icon = ft.icons.MIC_ROUNDED; mic_big.bgcolor = COLOR_ACCENT
        voice_label.value = "点击右侧麦克风开始说话"; voice_label.color = COLOR_TEXT_SUB
        voice_timer.value = "00:00"; voice_timer.color = COLOR_TEXT_SUB

    def toggle_listen():
        if input_box.disabled: return
        if chat_meta["listening"]:
            stop_listen()
            page.open(ft.SnackBar(ft.Text("语音转文字服务还未接入，这段录音没有被识别。请先切换到「文字」作答。"), duration=3500))
            page.update()
        else:
            start_listen()

    def set_input_mode(m):
        if chat_meta["listening"]: stop_listen()
        chat_meta["input_mode"] = m
        render_composer(enabled=not input_box.disabled)
        page.update()
        if m == "text" and not input_box.disabled: input_box.focus()

    def mode_tab(m, icon, label):
        on = chat_meta["input_mode"] == m
        fg = COLOR_TEXT_MAIN if on else COLOR_TEXT_SUB
        return ft.Container(content=ft.Row([ft.Icon(icon, size=16, color=fg),
                                            ft.Text(label, size=13, weight=ft.FontWeight.BOLD if on else ft.FontWeight.W_500, color=fg)], spacing=6, tight=True),
                            bgcolor=COLOR_NAV if on else None, border=ft.border.all(1, COLOR_BORDER) if on else None, border_radius=10,
                            padding=ft.padding.symmetric(horizontal=12, vertical=6), on_click=lambda e: set_input_mode(m),
                            shadow=soft_shadow(0.05, 6, 2) if on else None)

    def render_composer(enabled=True):
        input_box.visible = True; send_btn.visible = True
        input_box.disabled = not enabled; send_btn.disabled = not enabled
        seg = ft.Container(content=ft.Row([mode_tab("text", ft.icons.KEYBOARD_ALT_OUTLINED, "文字"),
                                           mode_tab("voice", ft.icons.GRAPHIC_EQ_ROUNDED, "语音")], spacing=2, tight=True),
                           bgcolor="#F1F5F9", border_radius=12, padding=3)
        left = [seg]
        if chat_meta.get("attach"):
            left.append(ft.IconButton(ft.icons.ATTACH_FILE_ROUNDED, icon_size=20, icon_color=COLOR_TEXT_SUB, tooltip="上传 .docx 简历",
                                      on_click=chat_meta["attach"]))
        if chat_meta["input_mode"] == "text":
            top = input_box
            right = [ft.Text("Enter 发送 · Shift+Enter 换行", size=11, color="#94A3B8"),
                     ft.IconButton(ft.icons.MIC_NONE_ROUNDED, icon_size=20, icon_color=COLOR_TEXT_SUB, tooltip="语音输入",
                                   on_click=lambda e: set_input_mode("voice")),
                     send_btn]
        else:
            top = ft.Container(content=ft.Column([ft.Row(voice_bars, spacing=3, alignment=ft.MainAxisAlignment.CENTER,
                                                         vertical_alignment=ft.CrossAxisAlignment.CENTER, height=38),
                                                  voice_label], spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                               height=72, alignment=ft.alignment.center)
            right = [voice_timer, mic_big]
        box = ft.Container(
            content=ft.Column([top, ft.Row([ft.Row(left, spacing=6), ft.Row(right, spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER)],
                                           alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER)], spacing=6),
            width=THREAD_W, bgcolor=COLOR_NAV, border=ft.border.all(1, COLOR_BORDER), border_radius=24,
            padding=ft.padding.only(left=14, right=10, top=12, bottom=10), shadow=soft_shadow(0.07, 24, 8))
        composer.content = ft.Row([box], alignment=ft.MainAxisAlignment.CENTER)

    def render_finished(report_url=None, error=None):
        chat_meta["in_session"] = False
        if chat_meta["listening"]: stop_listen()
        input_box.visible = False; send_btn.visible = False
        actions = [ft.OutlinedButton("返回首页", on_click=lambda e: render_home(), height=42,
                                     style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), color=COLOR_TEXT_MAIN,
                                                          side=ft.BorderSide(1, COLOR_BORDER)))]
        if report_url:
            actions.append(ft.ElevatedButton("查看面试报告", icon=ft.icons.INSERT_CHART_OUTLINED, icon_color="#FFFFFF", color="#FFFFFF",
                                             bgcolor=COLOR_ACCENT, height=42, on_click=lambda e: page.launch_url(report_url),
                                             style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), elevation=0)))
        msg = error or ("面试已完成，评估报告已生成。" if report_url else "面试已完成。")
        composer.content = ft.Row([ft.Container(
            content=ft.Row([ft.Row([ft.Icon(ft.icons.ERROR_OUTLINE if error else ft.icons.CHECK_CIRCLE_ROUNDED,
                                            color="#DC2626" if error else CARD_GREEN),
                                    ft.Text(msg, size=15, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN)], spacing=10),
                            ft.Row(actions, spacing=10)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            width=THREAD_W, bgcolor=COLOR_NAV, border=ft.border.all(1, COLOR_BORDER), border_radius=24,
            padding=ft.padding.symmetric(horizontal=22, vertical=14), shadow=soft_shadow(0.07, 24, 8))], alignment=ft.MainAxisAlignment.CENTER)
        page.update()

    # ---------- 左侧导航轨 + 页面骨架 ----------
    def leave_to(action):
        """会话进行中离开需要确认；否则直接跳转"""
        def go():
            chat_meta["in_session"] = False
            if chat_meta["listening"]: stop_listen()
            action()
        if not chat_meta.get("in_session"):
            go(); return
        def close(_): page.close(dlg)
        def leave(_): page.close(dlg); go()
        dlg = ft.AlertDialog(modal=True, title=ft.Text("退出本次对话？", weight=ft.FontWeight.BOLD),
                             content=ft.Text("当前作答不会生成报告。", color=COLOR_TEXT_SUB),
                             actions=[ft.TextButton("继续", on_click=close),
                                      ft.TextButton("退出", on_click=leave, style=ft.ButtonStyle(color="#DC2626"))])
        page.open(dlg)

    def confirm_leave(e):
        leave_to(render_home)

    def nav_rail(active):
        def item(icon, label, key, action):
            on = key == active
            return ft.Container(
                content=ft.Column([
                    ft.Container(content=ft.Icon(icon, size=20, color=COLOR_TEXT_MAIN if on else COLOR_TEXT_SUB), width=42, height=42,
                                 border_radius=12, bgcolor="#F1F5F9" if on else None, alignment=ft.alignment.center),
                    ft.Text(label, size=10, weight=ft.FontWeight.BOLD if on else None, color=COLOR_TEXT_MAIN if on else COLOR_TEXT_SUB),
                ], spacing=3, horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True),
                on_click=lambda e: leave_to(action), tooltip=label)
        return ft.Container(
            width=76, bgcolor=COLOR_NAV, border=ft.border.only(right=ft.BorderSide(1, COLOR_BORDER)), padding=ft.padding.symmetric(vertical=18),
            content=ft.Column([
                ft.Container(content=ft.Image(src="logo_mark.png", width=34, height=34), on_click=lambda e: leave_to(render_home), tooltip="拟晤"),
                ft.Container(height=12),
                item(ft.icons.HOME_OUTLINED, "首页", "home", render_home),
                item(ft.icons.SPEAKER_NOTES_OUTLINED, "全真模拟", "full", lambda: render_step_1("full")),
                item(ft.icons.TRACK_CHANGES, "专项训练", "specialized", lambda: render_step_1("specialized")),
                item(ft.icons.EXPLORE_OUTLINED, "职业探索", "career", start_career_explore),
                ft.Container(expand=True),
                item(ft.icons.MENU_BOOK_OUTLINED, "错题本", "wrong", render_wrong_book),
                item(ft.icons.INSIGHTS_ROUNDED, "分析报告", "reports", render_reports),
            ], spacing=14, horizontal_alignment=ft.CrossAxisAlignment.CENTER))

    def render_chat_ui(title, back_action, active):
        chat_meta["input_mode"] = "text"
        if chat_meta["listening"]: stop_listen()
        render_composer(enabled=False)
        thread = ft.Container(content=ft.Column([chat_list, composer], spacing=0, expand=True), expand=True, bgcolor=COLOR_BG)
        return ft.Row([
            nav_rail(active),
            ft.Column([
                app_header([title], back_action=back_action, right=mode_pill(chat_meta["mode"])),
                ft.Row([thread, side_panel], spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH),
            ], spacing=0, expand=True),
        ], spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH)

    def publish_report(path):
        """把报告复制到 assets/reports，网页端可通过 /reports/xxx.html 打开"""
        if not path: return None
        import shutil
        from pathlib import Path as _P
        dst_dir = _P(__file__).resolve().parent / "assets" / "reports"
        dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, dst_dir / _P(path).name)
        return f"/reports/{_P(path).name}"

    def start_interview(selected_position, mode, stage=None, count=3):
        nonlocal controller, career_controller
        career_controller = None
        try:
            if mode == "specialized":
                controller = InterviewController(JobSelection(direction, track, selected_position), "候选人", mode=mode, target_stage=stage, train_count=count)
            else:
                controller = InterviewController(JobSelection(direction, track, selected_position), "候选人", mode="full")
        except RuntimeError as err:
            controller = None
            page.open(ft.SnackBar(ft.Text(f"{err}"), bgcolor="#DC2626")); return
        if not controller.get_current_question():
            page.open(ft.SnackBar(ft.Text("这个岗位暂时没有题目，换一个职位试试。"), bgcolor="#DC2626")); return
        chat_meta.update(mode=mode, agent="AI 面试官", awaiting_start=True, in_session=True, attach=None, stage=stage)
        chat_list.controls.clear()
        refresh_interview_side()
        page.controls.clear()
        page.add(render_chat_ui(selected_position, confirm_leave, mode))
        page.update()
        typing_row = show_typing()
        def greet():
            _time.sleep(0.8)
            if mode == "specialized":
                hello = f"你好，我是今天的面试官。这次我们专门练习「{stage}」，一共 {len(controller.questions)} 题。\n\n准备好了就回复我一声，我们开始。"
            else:
                hello = f"你好，欢迎来参加{selected_position}岗位的面试，我是今天的面试官。\n\n准备好了就回复我一声，我们开始。"
            if typing_row in chat_list.controls: chat_list.controls.remove(typing_row)
            add_message(hello, is_user=False)
            input_box.disabled = False; send_btn.disabled = False; page.update(); input_box.focus()
        threading.Thread(target=greet, daemon=True).start()

    def ask_first_question():
        """候选人回应问候后，面试官才抛出第一道题"""
        typing_row = show_typing()
        _time.sleep(1.0)
        q = controller.get_current_question()
        tag = f"专项训练 - 第1题 · {chat_meta.get('stage')}" if controller.mode == "specialized" else q.category
        if typing_row in chat_list.controls: chat_list.controls.remove(typing_row)
        add_message(f"好的，那我们开始吧。\n\n【{tag}】\n{q.content}", is_user=False)
        chat_meta["awaiting_start"] = False

    def send_msg(e):
        if not input_box.value or not input_box.value.strip(): return
        if not controller and not career_controller: return
        if input_box.disabled: return
        user_text = input_box.value.strip()
        input_box.value = ""
        add_message(user_text, is_user=True)
        input_box.disabled = True; send_btn.disabled = True
        page.update()

        def process():
            if controller and chat_meta.get("awaiting_start"):
                try:
                    ask_first_question()
                finally:
                    input_box.disabled = False; send_btn.disabled = False; page.update(); input_box.focus()
                return
            typing_row = show_typing()
            try:
                if controller:
                    ai_reply, is_finished = controller.submit_answer(user_text)
                    chat_list.controls.remove(typing_row)
                    add_message(ai_reply, is_user=False)
                    refresh_interview_side()
                    if is_finished:
                        controller.finish()
                        chat_meta["in_session"] = False
                        input_box.visible = False; send_btn.visible = False
                        wait = show_typing()
                        try:
                            run_evaluation()
                            url = publish_report(generate_html_report())
                            if wait in chat_list.controls: chat_list.controls.remove(wait)
                            render_finished(report_url=url)
                        except Exception as eval_e:
                            if wait in chat_list.controls: chat_list.controls.remove(wait)
                            render_finished(error=f"报告生成失败：{eval_e}")
                    else:
                        input_box.disabled = False; send_btn.disabled = False
                elif career_controller:
                    ai_reply, is_finished = career_controller.submit_answer(user_text)
                    chat_list.controls.remove(typing_row)
                    add_message(ai_reply, is_user=False)
                    if is_finished:
                        input_box.visible = False; send_btn.visible = False
                        show_career_result()
                    else:
                        input_box.disabled = False; send_btn.disabled = False
            except Exception as e:
                if typing_row in chat_list.controls: chat_list.controls.remove(typing_row)
                add_message(f"请求失败：{e}。可以重新发送一次。", is_user=False)
                input_box.disabled = False; send_btn.disabled = False
            finally:
                page.update()
                if not input_box.disabled and input_box.visible:
                    input_box.focus()
        threading.Thread(target=process, daemon=True).start()

    def start_career_explore():
        nonlocal career_controller, controller
        from pathlib import Path
        from src.utils.docx_reader import read_docx_text
        controller = None
        career_controller = CareerExplorerController()
        chat_meta["mode"] = "career"; chat_meta["agent"] = "AI 职业导师"
        chat_list.controls.clear()
        upload_dir = Path(__file__).resolve().parent / "uploads"
        upload_status = ft.Text("", size=12, color=COLOR_TEXT_SUB)

        def use_resume(file_path):
            try:
                resume_text = read_docx_text(file_path)
            except Exception as err:
                upload_status.value = f"读取失败：{err}"; upload_status.color = "#DC2626"; page.update(); return
            if not resume_text.strip():
                upload_status.value = "简历里没有读到文字，请检查文件。"; upload_status.color = "#DC2626"; page.update(); return
            career_controller.load_resume(resume_text)
            add_message("简历已读取，正在生成岗位匹配报告。", is_user=False)
            show_career_result()

        def handle_file_pick(e):
            if not e.files: return
            f = e.files[0]
            if not f.name.lower().endswith(".docx"):
                upload_status.value = "只支持 .docx 格式的简历。"; upload_status.color = "#DC2626"; page.update(); return
            upload_status.value = f"正在读取 {f.name}…"; upload_status.color = COLOR_TEXT_SUB; page.update()
            if page.web:
                # 网页端拿不到本地路径，先上传到服务器 uploads/ 再读取
                file_picker.upload([ft.FilePickerUploadFile(f.name, upload_url=page.get_upload_url(f.name, 600))])
            else:
                use_resume(Path(f.path))

        def handle_upload(e):
            if e.error:
                upload_status.value = f"上传失败：{e.error}"; upload_status.color = "#DC2626"; page.update(); return
            if e.progress == 1:
                use_resume(upload_dir / e.file_name)

        file_picker = ft.FilePicker(on_result=handle_file_pick, on_upload=handle_upload)
        page.overlay.append(file_picker)

        dims = [("school", "专业背景与硬技能", "学什么专业、会哪些工具或语言"),
                ("build_circle_outlined", "项目与实操经历", "做过什么、解决过什么问题"),
                ("tune", "职业偏好", "偏技术还是业务，独立还是协作")]
        dim_rows = [ft.Row([ft.Container(content=ft.Icon(getattr(ft.icons, ic.upper()), size=16, color=CARD_BLUE), width=32, height=32,
                                         border_radius=10, bgcolor="#EAF2FF", alignment=ft.alignment.center),
                            ft.Column([ft.Text(t, size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                                       ft.Text(d, size=12, color=COLOR_TEXT_SUB)], spacing=1, expand=True)], spacing=12)
                    for ic, t, d in dims]
        upload_card = ft.Container(
            content=ft.Column([
                ft.Text("已经有简历？", size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                ft.Text("上传后跳过对话，直接生成匹配报告。", size=12, color=COLOR_TEXT_SUB),
                ft.ElevatedButton("上传 .docx 简历", icon=ft.icons.UPLOAD_FILE_ROUNDED, icon_color="#FFFFFF", color="#FFFFFF", bgcolor=CARD_BLUE,
                                  height=40, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10), elevation=0),
                                  on_click=lambda _: file_picker.pick_files(allow_multiple=False, allowed_extensions=["docx"])),
                upload_status,
            ], spacing=8),
            bgcolor="#F1F5F9", padding=16, border_radius=14, width=252)
        side_panel.content = ft.Column([
            side_title("career", "找到适合你的岗位", "聊几轮，导师会给出 3 个最匹配的岗位"),
            ft.Container(height=14),
            ft.Text("导师会了解这三件事", size=13, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_SUB),
            ft.Column(dim_rows, spacing=14),
            ft.Container(expand=True),
            upload_card,
        ], spacing=8, expand=True)

        page.controls.clear()
        chat_meta.update(in_session=True, awaiting_start=False,
                         attach=lambda _: file_picker.pick_files(allow_multiple=False, allowed_extensions=["docx"]))
        page.add(render_chat_ui("职业探索", confirm_leave, "career"))
        page.update()
        add_message(career_controller.get_opening_question(), is_user=False)
        input_box.disabled = False; send_btn.disabled = False
        page.update()
        input_box.focus()

    def show_career_result():
        chat_meta["in_session"] = False
        if chat_meta["listening"]: stop_listen()
        def go_back(e):
            render_home()
            
        page.controls.clear()
        page.add(ft.Column([
            app_header(["职业探索", "生成岗位画像"], back_action=go_back),
            ft.Container(
                content=ft.Column([
                    ft.Image(src="4.png", width=280, fit=ft.ImageFit.CONTAIN),
                    ft.Container(height=8),
                    ft.ProgressBar(width=280, color=CARD_BLUE, bgcolor="#EAF2FF", bar_height=6),
                    ft.Text("正在生成你的岗位画像", size=22, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                    ft.Text("综合你的专业技能、项目经历和职业偏好，大约需要 10–30 秒", size=14, color=COLOR_TEXT_SUB),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12),
                alignment=ft.alignment.center, expand=True),
        ], spacing=0, expand=True))
        page.update()

        try:
            report_data = career_controller.generate_match_report()
        except Exception as e:
            report_data = {"ability_tags": [], "profile_summary": f"生成报告失败: {e}", "matches": []}
        
        if isinstance(report_data, dict):
            matches = report_data.get("matches", [])
            if not isinstance(matches, list): matches = []
            profile_summary = str(report_data.get("profile_summary", "暂无总结"))
            ability_tags = [str(tag) for tag in report_data.get("ability_tags", []) if tag]
        else:
            matches = []
            profile_summary = "无法解析数据。"
            ability_tags = []

        bars = []
        progress_bars = [] 
        colors = [CARD_YELLOW, CARD_GREEN, CARD_BLUE, COLOR_ACCENT, "#8B5CF6", "#EC4899"]

        try:
            for i, item in enumerate(matches):
                if not isinstance(item, dict): continue
                pos = str(item.get("position", "未知"))
                score = int(item.get("score", 0))
                reason = str(item.get("reason", "暂无理由"))
                color = colors[i % len(colors)]
                
                progress_bar = ft.Container(bgcolor=color, border_radius=6, width=0, height=12, animate=ft.animation.Animation(1200, ft.AnimationCurve.EASE_OUT_EXPO))
                progress_bars.append((progress_bar, score))
                bar_track = ft.Container(content=progress_bar, bgcolor="#F1F5F9", border_radius=6, height=12, width=820, margin=ft.margin.only(top=8, bottom=8))
                
                bars.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Row([ft.Text(f"TOP {i+1}", size=14, weight=ft.FontWeight.W_900, color=color), ft.Text(pos, size=20, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN), ft.Container(expand=True), ft.Text(f"{score}%", size=20, weight=ft.FontWeight.BOLD, color=color)], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                            bar_track,
                            ft.Text(reason, size=14, color=COLOR_TEXT_SUB, style=ft.TextStyle(height=1.6))
                        ], spacing=5),
                        bgcolor=COLOR_NAV, padding=24, border_radius=20, border=ft.border.all(1, COLOR_BORDER), shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.colors.with_opacity(0.04, ft.colors.BLACK), offset=ft.Offset(0, 8))
                    )
                )
        except Exception as e:
            print(f"Error building bars: {e}")
            bars = [ft.Text(f"生成图表失败: {e}", color="red")]

        tag_chips = [ft.Container(content=ft.Text(tag, size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN), bgcolor="#E2E8F0", padding=ft.padding.symmetric(horizontal=12, vertical=6), border_radius=20) for tag in ability_tags]
        tag_row = ft.Row(tag_chips, spacing=10, scroll=ft.ScrollMode.AUTO) if tag_chips else ft.Container()
        
        try:
            profile_card = ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text("你的能力画像", size=16, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                        ft.Container(content=tag_row, margin=ft.margin.only(top=6, bottom=6)),
                        ft.Text(profile_summary, size=15, color=COLOR_TEXT_SUB, style=ft.TextStyle(height=1.7)),
                    ], spacing=6, expand=True),
                    ft.Image(src="1.png", width=200, fit=ft.ImageFit.CONTAIN),
                ], spacing=24, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="#FFFFFF", padding=28, border_radius=22, border=ft.border.all(1, COLOR_BORDER), shadow=soft_shadow(0.04, 15, 6))
            body = ft.Column([
                mode_pill("career"),
                ft.Text("测评完成", size=40, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                ft.Text("以下岗位按匹配度从高到低排列", size=15, color=COLOR_TEXT_SUB),
                ft.Container(height=6), profile_card, ft.Container(height=12),
                ft.Text("最适合你的岗位", size=22, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                ft.Column(bars, spacing=16),
                ft.Container(height=12),
                ft.Row([ft.OutlinedButton("返回首页", on_click=go_back, height=44,
                                          style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), color=COLOR_TEXT_MAIN, side=ft.BorderSide(1, COLOR_BORDER))),
                        ft.ElevatedButton("重新测一次", on_click=lambda e: start_career_explore(), height=44, color="#FFFFFF", bgcolor=CARD_BLUE,
                                          style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), elevation=0))], spacing=12),
                ft.Container(height=40),
            ], spacing=10, width=880)
            result_view = ft.Column([
                app_header(["职业探索", "岗位匹配报告"], back_action=go_back),
                ft.Container(content=ft.Column([ft.Row([body], alignment=ft.MainAxisAlignment.CENTER)], scroll=ft.ScrollMode.AUTO),
                             padding=ft.padding.only(top=36, left=40, right=40), expand=True),
            ], spacing=0, expand=True)

            page.controls.clear()
            page.add(result_view)
            page.update()
        except Exception as e:
            page.controls.clear()
            page.add(ft.Column([render_top_bar("渲染失败", back_action=go_back), ft.Text(f"页面渲染异常: {e}", color="red")]))
            page.update()
            return
        
        def animate_bars():
            import time
            time.sleep(0.5)
            for bar, score in progress_bars:
                target_width = int(820 * (score / 100))
                bar.width = target_width
                page.update()
                time.sleep(0.1)
                
        threading.Thread(target=animate_bars).start()

    # ==========================================================
    # 错题本 / 分析报告
    # ==========================================================
    def page_shell(title, body, right=None, active="home"):
        page.controls.clear()
        page.add(ft.Row([
            nav_rail(active),
            ft.Column([
                app_header([title], back_action=lambda e: render_home(), right=right),
                ft.Container(content=ft.Column([ft.Row([ft.Container(content=body, width=980)], alignment=ft.MainAxisAlignment.CENTER)],
                                               scroll=ft.ScrollMode.AUTO, expand=True),
                             padding=ft.padding.only(top=28, left=32, right=32), expand=True, bgcolor=COLOR_BG),
            ], spacing=0, expand=True),
        ], spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH))
        page.update()

    def stat_card(label, value, color, icon):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icon, size=20, color="#000000" if color == CARD_YELLOW else "#FFFFFF"), bgcolor=color,
                             width=44, height=44, border_radius=12, alignment=ft.alignment.center),
                ft.Column([ft.Text(label, size=12, color=COLOR_TEXT_SUB),
                           ft.Text(value, size=22, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN)], spacing=0, tight=True),
            ], spacing=14),
            bgcolor=COLOR_NAV, border=ft.border.all(1, COLOR_BORDER), border_radius=18, padding=18, expand=True, shadow=soft_shadow(0.03, 12, 4))

    def empty_state(img, title, sub, btn_text=None, btn_action=None):
        items = [ft.Image(src=img, width=220, fit=ft.ImageFit.CONTAIN),
                 ft.Text(title, size=20, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                 ft.Text(sub, size=14, color=COLOR_TEXT_SUB)]
        if btn_text:
            items.append(ft.ElevatedButton(btn_text, on_click=btn_action, color="#FFFFFF", bgcolor=COLOR_ACCENT, height=44,
                                           style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), elevation=0)))
        return ft.Container(content=ft.Column(items, spacing=12, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                            padding=60, alignment=ft.alignment.center)

    def score_color(score):
        return "#DC2626" if score < 40 else (COLOR_ACCENT if score < 70 else CARD_GREEN)

    def detail_section(label, text, icon, tint):
        return ft.Column([
            ft.Row([ft.Icon(icon, size=15, color=tint), ft.Text(label, size=13, weight=ft.FontWeight.BOLD, color=tint)], spacing=6),
            ft.Text((text or "（无）").strip(), size=14, color=COLOR_TEXT_MAIN, selectable=True, style=ft.TextStyle(height=1.7)),
        ], spacing=6)

    def render_wrong_book():
        from collections import Counter
        from src.wrong_book import get_wrong_questions
        _th = get_threshold()
        items = [i for i in reversed(get_wrong_questions() or []) if i.get("score", 0) < _th]
        if not items:
            page_shell("错题本", empty_state("3.png", "还没有错题", f"面试中得分低于 {get_threshold()} 分的题目会自动收录到这里。",
                                             "去做一场全真模拟", lambda e: render_step_1("full")), active="wrong")
            return
        cats = Counter(i.get("category", "其他") for i in items)
        avg = sum(i.get("score", 0) for i in items) / len(items)
        state = {"cat": "全部"}
        list_col = ft.Column(spacing=14)
        chip_row = ft.Row(spacing=8, wrap=True)

        def wrong_card(it):
            sc = it.get("score", 0)
            details = ft.Container(visible=False, padding=ft.padding.only(top=6), content=ft.Column([
                ft.Container(content=detail_section("我的作答", it.get("answer"), ft.icons.CHAT_BUBBLE_OUTLINE_ROUNDED, COLOR_TEXT_SUB),
                             bgcolor="#F8FAFC", border_radius=12, padding=16),
                detail_section("问题所在", it.get("flaws"), ft.icons.ERROR_OUTLINE_ROUNDED, "#DC2626"),
                detail_section("改进建议", it.get("suggestions"), ft.icons.LIGHTBULB_OUTLINE, CARD_GREEN),
                ft.Container(content=detail_section("参考答案", it.get("reference_answer"), ft.icons.MENU_BOOK_ROUNDED, "#8A5A00"),
                             bgcolor="#FEF6E4", border_radius=12, padding=16),
            ], spacing=16))
            arrow = ft.Icon(ft.icons.KEYBOARD_ARROW_DOWN_ROUNDED, color=COLOR_TEXT_SUB)
            def toggle(e):
                details.visible = not details.visible
                arrow.name = ft.icons.KEYBOARD_ARROW_UP_ROUNDED if details.visible else ft.icons.KEYBOARD_ARROW_DOWN_ROUNDED
                card.update()
            head = ft.Container(on_click=toggle, content=ft.Row([
                ft.Container(content=ft.Text(str(sc), size=18, weight=ft.FontWeight.W_900, color="#FFFFFF"), bgcolor=score_color(sc),
                             width=52, height=52, border_radius=16, alignment=ft.alignment.center),
                ft.Column([
                    ft.Container(content=ft.Text(it.get("category", "其他"), size=11, weight=ft.FontWeight.BOLD, color="#8A5A00"),
                                 bgcolor="#FEF6E4", padding=ft.padding.symmetric(horizontal=8, vertical=3), border_radius=6),
                    ft.Text(it.get("question", ""), size=16, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                ], spacing=6, expand=True, tight=True),
                arrow,
            ], spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER))
            card = ft.Container(content=ft.Column([head, details], spacing=8), bgcolor=COLOR_NAV, border=ft.border.all(1, COLOR_BORDER),
                                border_radius=18, padding=18, shadow=soft_shadow(0.03, 12, 4))
            return card

        def paint():
            sel = state["cat"]
            chip_row.controls = []
            for c in ["全部"] + [k for k, _ in cats.most_common()]:
                on = c == sel
                n = len(items) if c == "全部" else cats[c]
                chip_row.controls.append(ft.Container(
                    content=ft.Text(f"{c}  {n}", size=13, weight=ft.FontWeight.BOLD, color="#FFFFFF" if on else COLOR_TEXT_SUB),
                    bgcolor=COLOR_TEXT_MAIN if on else COLOR_NAV, border=ft.border.all(1, COLOR_TEXT_MAIN if on else COLOR_BORDER),
                    padding=ft.padding.symmetric(horizontal=14, vertical=8), border_radius=20,
                    on_click=lambda e, c=c: (state.update(cat=c), paint(), page.update())))
            list_col.controls = [wrong_card(i) for i in items if sel == "全部" or i.get("category", "其他") == sel]

        paint()
        top_cat = cats.most_common(1)[0][0]
        body = ft.Column([
            ft.Row([stat_card("收录题数", f"{len(items)} 题", CARD_YELLOW, ft.icons.MENU_BOOK_ROUNDED),
                    stat_card("平均得分", f"{avg:.0f} 分", COLOR_ACCENT, ft.icons.SPEED_ROUNDED),
                    stat_card("最常失分环节", top_cat, CARD_GREEN, ft.icons.TRACK_CHANGES)], spacing=16),
            ft.Text(f"得分低于 {get_threshold()} 分的题目会自动收录，阈值可在首页调整。点击题目查看作答、问题和参考答案。",
                    size=13, color=COLOR_TEXT_SUB),
            chip_row, list_col, ft.Container(height=30),
        ], spacing=18)
        page_shell("错题本", body, right=ft.Text(f"共 {len(items)} 题", size=13, color=COLOR_TEXT_SUB), active="wrong")

    def render_reports():
        import json as _json, datetime as _dt
        from pathlib import Path as _P
        root = _P(__file__).resolve().parent
        files = sorted((root / "files" / "reports").glob("report_*.html"), key=lambda f: f.stat().st_mtime, reverse=True)
        try:
            data = _json.loads((root / "files" / "evaluation_report.json").read_text(encoding="utf-8"))
        except Exception:
            data = None
        if not files and not data:
            page_shell("分析报告", empty_state("4.png", "还没有面试报告", "完成一场面试后，评估报告会出现在这里。",
                                               "去做一场全真模拟", lambda e: render_step_1("full")), active="reports")
            return

        def open_report(f):
            url = publish_report(f)
            if url: page.launch_url(url)

        blocks = []
        if data:
            ov = data.get("overall_evaluation", {}) or {}
            score = ov.get("overall_score", data.get("average_score", 0)) or 0
            def bullets(arr, color):
                return ft.Column([ft.Row([ft.Container(width=6, height=6, border_radius=3, bgcolor=color, margin=ft.margin.only(top=8)),
                                          ft.Text(t, size=14, color=COLOR_TEXT_MAIN, expand=True, style=ft.TextStyle(height=1.6))],
                                         spacing=10, vertical_alignment=ft.CrossAxisAlignment.START) for t in (arr or [])], spacing=8)
            ring = ft.Stack([
                ft.ProgressRing(value=score / 100, width=120, height=120, stroke_width=10, color=score_color(score), bgcolor="#F1F5F9"),
                ft.Container(content=ft.Column([ft.Text(f"{score:.0f}", size=34, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                                                ft.Text("综合得分", size=11, color=COLOR_TEXT_SUB)], spacing=0, tight=True,
                                               horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                             width=120, height=120, alignment=ft.alignment.center),
            ], width=120, height=120)
            head = ft.Row([
                ring,
                ft.Column([
                    ft.Text("最近一次面试", size=12, weight=ft.FontWeight.BOLD, color=COLOR_ACCENT),
                    ft.Text(data.get("position", "未知岗位"), size=24, weight=ft.FontWeight.W_900, color=COLOR_TEXT_MAIN),
                    ft.Text(f"{data.get('evaluation_date', '')} · 共 {len(data.get('details', []))} 题", size=13, color=COLOR_TEXT_SUB),
                    ft.Text(ov.get("overall_summary", ""), size=14, color=COLOR_TEXT_MAIN, style=ft.TextStyle(height=1.7)),
                ], spacing=6, expand=True),
            ], spacing=28, vertical_alignment=ft.CrossAxisAlignment.START)
            flaws = ft.Container(content=ft.Column([ft.Text("主要问题", size=15, weight=ft.FontWeight.BOLD, color="#DC2626"),
                                                    bullets(ov.get("main_flaws"), "#DC2626")], spacing=12),
                                 bgcolor="#FEF2F2", border_radius=16, padding=20, expand=True)
            sugg = ft.Container(content=ft.Column([ft.Text("改进建议", size=15, weight=ft.FontWeight.BOLD, color=CARD_GREEN),
                                                   bullets(ov.get("main_suggestions"), CARD_GREEN)], spacing=12),
                                bgcolor="#ECF5F3", border_radius=16, padding=20, expand=True)
            rows = []
            for i, d in enumerate(data.get("details", [])):
                sc = d.get("score", 0) or 0
                rows.append(ft.Row([
                    ft.Text(f"第{d.get('q_index', i + 1)}题", size=13, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN, width=52),
                    ft.Text(d.get("category", ""), size=13, color=COLOR_TEXT_SUB, width=150),
                    ft.Stack([ft.Container(width=560, height=10, bgcolor="#F1F5F9", border_radius=5),
                              ft.Container(width=max(10, int(560 * sc / 100)), height=10, bgcolor=score_color(sc), border_radius=5)]),
                    ft.Text(f"{sc} 分", size=13, weight=ft.FontWeight.BOLD, color=score_color(sc)),
                ], spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER))
            btns = ft.Row([ft.ElevatedButton("打开完整报告", icon=ft.icons.OPEN_IN_NEW_ROUNDED, icon_color="#FFFFFF", color="#FFFFFF",
                                             bgcolor=COLOR_ACCENT, height=44, on_click=lambda e: open_report(files[0]),
                                             style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), elevation=0))] if files else [])
            blocks.append(ft.Container(
                content=ft.Column([head, ft.Row([flaws, sugg], spacing=16, vertical_alignment=ft.CrossAxisAlignment.START),
                                   ft.Text("逐题得分", size=15, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                                   ft.Column(rows, spacing=12), btns], spacing=20),
                bgcolor=COLOR_NAV, border=ft.border.all(1, COLOR_BORDER), border_radius=24, padding=28, shadow=soft_shadow(0.04, 18, 6)))
        if files:
            hist = []
            for f in files:
                ts = _dt.datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                hist.append(ft.Container(content=ft.Row([
                    ft.Container(content=ft.Icon(ft.icons.DESCRIPTION_OUTLINED, size=18, color=COLOR_TEXT_MAIN), bgcolor="#F1F5F9",
                                 width=38, height=38, border_radius=10, alignment=ft.alignment.center),
                    ft.Column([ft.Text("面试评估报告", size=14, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN),
                               ft.Text(ts, size=12, color=COLOR_TEXT_SUB)], spacing=0, expand=True, tight=True),
                    ft.Text("打开", size=13, weight=ft.FontWeight.BOLD, color=COLOR_ACCENT),
                    ft.Icon(ft.icons.ARROW_FORWARD_ROUNDED, size=16, color=COLOR_ACCENT),
                ], spacing=14), padding=ft.padding.symmetric(horizontal=16, vertical=12), border_radius=14,
                    on_click=lambda e, f=f: open_report(f), ink=True))
            blocks.append(ft.Text("历史报告", size=15, weight=ft.FontWeight.BOLD, color=COLOR_TEXT_MAIN))
            blocks.append(ft.Container(content=ft.Column(hist, spacing=2), bgcolor=COLOR_NAV, border=ft.border.all(1, COLOR_BORDER),
                                       border_radius=18, padding=8))
        blocks.append(ft.Container(height=30))
        page_shell("分析报告", ft.Column(blocks, spacing=18), right=ft.Text(f"共 {len(files)} 份", size=13, color=COLOR_TEXT_SUB), active="reports")

    render_home()

if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets", upload_dir="uploads")