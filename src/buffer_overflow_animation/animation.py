from manim import (
    Text, Scene,
    Rectangle, VGroup, LEFT,
    DOWN, RIGHT, UP,
    Write, FadeIn,
    CurvedArrow, BOLD, Transform,
    Indicate, Flash,
    FadeOut, Create,
    RED, RED_A, RED_B, GREEN, GREEN_A, GREEN_B, GREEN_D,
    ORANGE, YELLOW, YELLOW_B, GREY_B, GREY_C, BLUE_D, WHITE,
    Code, config,
)


class BufferOverflowScene(Scene):
    def construct(self):
        self.camera.background_color = "#1e1e2e"  # type: ignore

        UI_FONT = "Segoe UI"
        CODE_FONT = "Cascadia Mono"

        # ============================================================
        # ЧАСТЬ 1: ШТАТНАЯ РАБОТА С БУФЕРОМ
        # ============================================================
        title = Text("Штатная работа с буфером", font=UI_FONT, font_size=28, color=GREEN_B)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        c_code_normal = (
            "void vulnerable(char *input) {\n"
            "    char buf[8];\n"
            "    strcpy(buf, input);\n"
            "    return;\n"
            "}"
        )

        # Левая колонка: x = -3.8
        code_bg = Rectangle(
            width=4.4, height=2.1, color=GREY_B, fill_color="#11111b", fill_opacity=1
        )
        code_mob = Code(
            code_string=c_code_normal,
            language="c",
            formatter_style="one-dark",
            background="rectangle",
            background_config={"fill_opacity": 0, "stroke_opacity": 0},
            paragraph_config={
                "font": CODE_FONT,
                "font_size": 12,
                "line_spacing": 1.2,
                "disable_ligatures": True,
            },
        )
        code_mob.move_to(code_bg.get_center())

        code_group = VGroup(code_bg, code_mob)
        code_group.move_to(LEFT * 3.8 + UP * 0.5)

        text_section = Text(".text (исходник жертвы)", font=CODE_FONT, font_size=13, color=GREY_B, weight=BOLD)
        text_section.next_to(code_bg, UP, buff=0.16).align_to(code_bg, LEFT)

        code_addr_vuln = Text("0x401150", font=CODE_FONT, font_size=11, color=BLUE_D)
        code_addr_vuln.next_to(code_bg, LEFT, buff=0.15).align_to(code_mob.code_lines[0], UP)

        legit_ret_addr = Text(
            "0x401152 ← возврат в main()", font=CODE_FONT, font_size=12, color=GREEN_B
        )
        legit_ret_addr.next_to(code_bg, DOWN, buff=0.16).align_to(code_bg, LEFT)

        self.play(
            FadeIn(code_group),
            FadeIn(code_addr_vuln),
            Write(text_section),
            Write(legit_ret_addr),
        )
        self.wait(0.7)

        # Правая колонка: стек (центр x = 3.2)
        stack_title = Text("Стек (растет вниз ↓)", font=UI_FONT, font_size=18, color=YELLOW_B)
        stack_title.move_to(RIGHT * 3.2 + UP * 2.15)

        cells_data = [
            {"label": "buf[0..3]", "val": "00 00 00 00", "color": GREEN_D, "addr": "0x7ff...e010"},
            {"label": "buf[4..7]", "val": "00 00 00 00", "color": GREEN_D, "addr": "0x7ff...e014"},
            {"label": "Saved RBP", "val": "0x7ff...e040", "color": GREY_C, "addr": "0x7ff...e018"},
            {"label": "Return Addr", "val": "0x401152 (main)", "color": BLUE_D, "addr": "0x7ff...e020"},
        ]

        cell_boxes, cell_texts, stack_group, annotations = [], [], VGroup(), VGroup()
        addr_mobs, label_mobs = [], []

        for item in cells_data:
            rect = Rectangle(
                width=3.2, height=0.68, color=item["color"], fill_opacity=0.2, stroke_width=2
            )
            val = Text(item["val"], font=CODE_FONT, font_size=12, color=WHITE)
            cell_boxes.append(rect)
            cell_texts.append(val)
            stack_group.add(VGroup(rect, val))

        stack_group.arrange(UP, buff=0.1)
        stack_group.move_to(RIGHT * 3.2 + DOWN * 0.25)

        for i, item in enumerate(cells_data):
            rect = cell_boxes[i]
            addr = Text(item["addr"], font=CODE_FONT, font_size=10, color=GREY_B)
            addr.next_to(rect, LEFT, buff=0.15)
            lbl = Text(item["label"], font=UI_FONT, font_size=11, color=item["color"])
            lbl.next_to(rect, RIGHT, buff=0.15)
            addr_mobs.append(addr)
            label_mobs.append(lbl)
            annotations.add(addr, lbl)

        self.play(Write(stack_title), Create(stack_group), FadeIn(annotations))
        self.wait(0.7)

        status_text = Text(
            'Нормальный ввод input = "AAAA" (4 байта)', font=UI_FONT, font_size=15, color=GREEN_B
        )
        status_text.to_edge(DOWN, buff=0.3)
        self.play(Write(status_text))

        new_val_0 = Text("41 41 41 41 ('AAAA')", font=CODE_FONT, font_size=11, color=GREEN_A)
        new_val_0.move_to(cell_texts[0].get_center())
        self.play(
            Transform(cell_texts[0], new_val_0),
            cell_boxes[0].animate.set_fill(GREEN, opacity=0.4),
        )
        self.wait(0.8)

        # Зелёная стрелка в ЧИСТОМ коридоре между правым краем code_bg и левым краем addr_mobs[3]
        ret_start = code_bg.get_right() + RIGHT * 0.1
        ret_end = addr_mobs[3].get_left() + LEFT * 0.1
        arrow_return = CurvedArrow(
            start_point=ret_start,
            end_point=ret_end,
            color=GREEN,
            angle=-0.25,
            stroke_width=3,
            tip_length=0.18,
        )
        arrow_return_label = Text("return → 0x401152", font=CODE_FONT, font_size=11, color=GREEN_B)
        arrow_return_label.next_to(arrow_return, UP, buff=0.1)

        self.play(Create(arrow_return), Write(arrow_return_label))
        self.play(
            Indicate(cell_boxes[3], scale_factor=1.1, color=GREEN),
            Indicate(legit_ret_addr, scale_factor=1.1, color=GREEN),
        )
        self.wait(1.2)

        # Убираем только стрелки и статус — буфер остаётся заполненным перед затемнением
        self.play(
            FadeOut(arrow_return),
            FadeOut(arrow_return_label),
            FadeOut(status_text),
        )

        # ============================================================
        # ЧАСТЬ 2: ОТКУДА БЕРЕТСЯ MALWARE / SHELLCODE
        # ============================================================
        dim_rect = Rectangle(
            width=config.frame_width,
            height=config.frame_height,
            fill_color="#000000",
            fill_opacity=1,
            stroke_width=0,
        )
        self.wait(0.6)
        self.play(FadeIn(dim_rect), run_time=1)
        self.bring_to_front(dim_rect)

        title_part2 = Text(
            "Переполнение буфера: доставка shellcode", font=UI_FONT, font_size=28, color=RED_B
        )
        title_part2.to_edge(UP, buff=0.3)

        # Отдельная карточка полезной нагрузки ПОД блоком кода жертвы
        payload_bg = Rectangle(
            width=4.4, height=1.75, color=RED_B, fill_color="#2a1218", fill_opacity=1
        )
        payload_bg.next_to(code_bg, DOWN, buff=0.55)

        payload_title = Text(
            "Входной буфер злоумышленника (input)",
            font=UI_FONT,
            font_size=12,
            color=RED_B,
            weight=BOLD,
        )
        payload_title.next_to(payload_bg, UP, buff=0.12).align_to(payload_bg, LEFT)

        payload_line_shell = Text(
            "90 90 31 c0 50 68 2f 73  # shellcode (8б)",
            font=CODE_FONT,
            font_size=10,
            color=YELLOW_B,
        )
        payload_line_pad = Text(
            "41 41 41 41 41 41 41 41  # padding   (8б)",
            font=CODE_FONT,
            font_size=10,
            color=ORANGE,
        )
        payload_line_addr = Text(
            "10 e0 ... ff 7f 00 00    # адрес buf (8б)",
            font=CODE_FONT,
            font_size=10,
            color=RED_A,
        )
        payload_lines = VGroup(payload_line_shell, payload_line_pad, payload_line_addr).arrange(
            DOWN, aligned_edge=LEFT, buff=0.11
        )
        payload_lines.move_to(payload_bg.get_center() + UP * 0.08)

        payload_hint = Text(
            "Это НЕ функция из исходника (при NX=off)",
            font=UI_FONT,
            font_size=10,
            color=GREY_B,
        )
        payload_hint.next_to(payload_bg, DOWN, buff=0.1).align_to(payload_bg, LEFT)

        payload_group = VGroup(payload_bg, payload_title, payload_lines, payload_hint)

        # Сбрасываем стек в «новый нулевой кадр» прямо в темноте
        reset_texts = [
            Text("00 00 00 00", font=CODE_FONT, font_size=12, color=WHITE).move_to(cell_boxes[0]),
            Text("00 00 00 00", font=CODE_FONT, font_size=12, color=WHITE).move_to(cell_boxes[1]),
            Text("0x7ff...e040", font=CODE_FONT, font_size=12, color=WHITE).move_to(cell_boxes[2]),
            Text("0x401152 (main)", font=CODE_FONT, font_size=12, color=WHITE).move_to(cell_boxes[3]),
        ]
        self.remove(title, legit_ret_addr)
        for i in range(4):
            cell_texts[i].become(reset_texts[i])
            cell_boxes[i].set_color(cells_data[i]["color"]).set_fill(cells_data[i]["color"], opacity=0.2)

        self.add(title_part2, payload_group)
        self.bring_to_front(dim_rect)

        self.play(FadeOut(dim_rect), run_time=1)

        attack_text = Text(
            "strcpy() копирует input в buf без проверки длины → перезапись Return Addr",
            font=UI_FONT,
            font_size=14,
            color=RED_B,
        )
        attack_text.to_edge(DOWN, buff=0.25)
        self.play(Write(attack_text))

        def fly_chunk_to_cell(
            source_mob,
            cell_idx: int,
            target_str: str,
            color,
            fill_opacity: float,
            arc: float = -0.25,
            run_time: float = 0.75,
            flash: bool = False,
        ):
            flying = Text(target_str, font=CODE_FONT, font_size=11, color=color)
            flying.move_to(source_mob.get_center())
            flying.set_z_index(20)
            self.add(flying)

            target_text = Text(target_str, font=CODE_FONT, font_size=11, color=color)
            target_text.move_to(cell_boxes[cell_idx].get_center())

            self.play(
                Indicate(source_mob, scale_factor=1.06, color=color, run_time=0.2),
                flying.animate.move_to(cell_boxes[cell_idx].get_center()).set_rate_func(
                    lambda t: t
                ),
                path_arc=arc,
                run_time=run_time,
            )

            anims = [
                Transform(cell_texts[cell_idx], target_text),
                cell_boxes[cell_idx].animate.set_color(color).set_fill(color, opacity=fill_opacity),
                FadeOut(flying, run_time=0.12),
            ]
            if flash:
                anims.append(Flash(cell_boxes[cell_idx], color=color, line_length=0.2))
            self.play(*anims, run_time=0.35)

        # Полёт байтов из красного буфера по этажам стека
        fly_chunk_to_cell(payload_line_shell, 0, "90 90 31 c0", YELLOW, 0.35, arc=-0.22)
        fly_chunk_to_cell(payload_line_shell, 1, "50 68 2f 73", YELLOW, 0.35, arc=-0.18)
        fly_chunk_to_cell(payload_line_pad, 2, "41..41 (8б)", ORANGE, 0.40, arc=-0.15)
        fly_chunk_to_cell(payload_line_addr, 3, "0x7ff...e010 (buf)", RED_A, 0.55, arc=-0.12, flash=True)

        # Оранжевая стрелка в чистом коридоре между блоком кода и адресом Return Addr
        arrow1 = CurvedArrow(
            start_point=code_bg.get_right() + RIGHT * 0.1,
            end_point=addr_mobs[3].get_left() + LEFT * 0.1,
            color=ORANGE,
            angle=-0.25,
            stroke_width=3,
            tip_length=0.18,
        )
        arrow1_label = Text("ret", font=CODE_FONT, font_size=12, color=ORANGE, weight=BOLD)
        arrow1_label.next_to(arrow1, UP, buff=0.08)
        self.play(Create(arrow1), Write(arrow1_label))

        # Красная дуга прыжка выведена СПРАВА от подписей ячеек — ничего не перекрывает
        jump_start = label_mobs[3].get_right() + RIGHT * 0.12
        jump_end = label_mobs[0].get_right() + RIGHT * 0.12
        arrow2 = CurvedArrow(
            start_point=jump_start,
            end_point=jump_end,
            color=RED,
            angle=-0.9,
            stroke_width=3,
            tip_length=0.2,
        )
        arrow2_label = Text("RIP →\nshellcode", font=UI_FONT, font_size=11, color=RED_B, weight=BOLD)
        arrow2_label.next_to(arrow2, RIGHT, buff=0.08)

        self.play(
            Create(arrow2),
            Write(arrow2_label),
            Indicate(cell_boxes[0], scale_factor=1.08, color=RED),
        )
        self.wait(2.5)