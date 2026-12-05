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

#__SIDE__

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

