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
        items = list(reversed(get_wrong_questions() or []))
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

